"""Check and correct checksums in supported firmware images."""

from os import fstat
from pathlib import Path

from PySide6.QtGui import QFont, QTextCharFormat
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QWidget,
)

from ..paths import write_modified_file
from ..translations import get_translations
from ..utils.checksums import (
    FLASH_SIZE,
    LAYOUTS,
    ChecksumError,
    check_size,
    correct_checksums,
    find_version,
    read_uint,
)
from ..widgets import StatusLabel, tab_layout


class ChecksumTab(QWidget):
    """Preview checksum corrections before saving a separate file."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.original = None
        self.corrected = None
        self.version = None
        self.path = None
        self.status_key = None
        self.status_args = ()
        self._init_ui()
        self.update_language("en")

    def _init_ui(self):
        self.title = QLabel(objectName="title")
        self.info = QLabel(objectName="info", wordWrap=True)
        self.file_label = QLabel(objectName="fieldLabel")
        self.file_path_input = QLineEdit(readOnly=True)
        self.btn_select_file = QPushButton()
        self.btn_process = QPushButton(objectName="primary", enabled=False)
        self.report = QPlainTextEdit(readOnly=True)
        self.status = StatusLabel()
        self.btn_select_file.clicked.connect(self._select_file)
        self.btn_process.clicked.connect(self._save)
        row = QHBoxLayout()
        row.addWidget(self.file_path_input)
        row.addWidget(self.btn_select_file)
        layout = tab_layout()
        layout.addWidget(self.title)
        layout.addWidget(self.info)
        layout.addWidget(self.file_label)
        layout.addLayout(row)
        layout.addWidget(self.report)
        layout.addWidget(self.btn_process)
        layout.addWidget(self.status)
        self.setLayout(layout)

    def update_language(self, lang):
        self.t = get_translations(lang).CHECKSUM_TAB
        self.title.setText(self.t["title"])
        self.info.setText(self.t["description"])
        self.file_label.setText(self.t["file"])
        self.btn_select_file.setText(self.t["select"])
        self.btn_process.setText(self.t["correct"])
        if self.original is not None:
            self._show_report()
        if self.status_key:
            self._status(self.status_key, *self.status_args)

    def _status(self, key, *args):
        self.status_key, self.status_args = key, args
        self.status.setText(self.t[key].format(*args))

    def _select_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, self.t["select_title"], "", self.t["all_files"]
        )
        if not path:
            return
        self.path = Path(path)
        self.file_path_input.setText(path)
        self.original = self.corrected = self.version = None
        self.btn_process.setEnabled(False)
        self.report.clear()
        try:
            with self.path.open("rb") as file:
                check_size(fstat(file.fileno()).st_size)
                original = file.read(FLASH_SIZE + 1)
            check_size(len(original))
            version = find_version(original)
            if version is None:
                self._status("unsupported")
                return
            corrected = bytearray(original)
            correct_checksums(corrected)
        except (OSError, ChecksumError) as error:
            self._status("error", str(error))
            return
        self.original, self.corrected, self.version = (
            original,
            bytes(corrected),
            version,
        )
        self._show_report()
        changed = original != self.corrected
        self.btn_process.setEnabled(changed)
        self._status("changes" if changed else "valid")

    def _show_report(self):
        layout = LAYOUTS[self.version]
        rows = [("boot", layout.boot_crc.offset)]
        if layout.word_sums:
            for prefix, checksum in zip(
                ("program", "calibration"), layout.word_sums, strict=True
            ):
                rows.extend(
                    [
                        (f"{prefix}_low", checksum.offset),
                        (f"{prefix}_high", checksum.offset + 2),
                    ]
                )
                if prefix == "program":
                    rows.append(("program_crc", layout.program_crc.offset))
        else:
            rows.append(("program_crc", layout.program_crc.offset))
        rows.append(("calibration_crc", layout.calibration_crc.offset))
        self.report.clear()
        cursor = self.report.textCursor()
        normal = QTextCharFormat()
        bold = QTextCharFormat()
        bold.setFontWeight(QFont.Weight.Bold)
        cursor.insertText(self.t["report"].format(self.version), normal)
        for name, offset in rows:
            original = read_uint(self.original, offset, 2)
            corrected = read_uint(self.corrected, offset, 2)
            for kind, value in (
                ("original", original),
                ("calculated", corrected),
            ):
                cursor.insertText(
                    f"\n{self.t[kind]} {self.t[name]}: {value:04X}",
                    bold if original != corrected else normal,
                )

    def _save(self):
        try:
            with self.path.open("rb") as file:
                unchanged = file.read(FLASH_SIZE + 1) == self.original
            if not unchanged:
                self.btn_process.setEnabled(False)
                self._status("changed")
                return
            output = write_modified_file(self.path, self.corrected)
        except OSError as error:
            self._status("error", str(error))
            return
        self.btn_process.setEnabled(False)
        self._status("saved", output.name)
