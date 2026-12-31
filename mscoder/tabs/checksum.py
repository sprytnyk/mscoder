from PySide6.QtGui import QFont, QTextCharFormat
from PySide6.QtWidgets import QLabel, QLineEdit, QPlainTextEdit, QPushButton, QWidget

from ..controllers import ChecksumController
from ..services.checksum import ChecksumService, Preview
from ..translations import get_translations
from ..widgets import FileButton, StatusLabel, file_row, tab_layout


class ChecksumTab(QWidget):
    def __init__(self, parent=None, *, service: ChecksumService | None = None):
        super().__init__(parent)
        self.controller = ChecksumController(self, service or ChecksumService())
        self.title = QLabel(objectName="title")
        self.info = QLabel(objectName="info", wordWrap=True)
        self.file_label = QLabel(objectName="fieldLabel")
        self.file_path_input = QLineEdit(readOnly=True)
        self.btn_select_file = FileButton()
        self.btn_process = QPushButton(objectName="primary", enabled=False)
        self.report = QPlainTextEdit(readOnly=True)
        self.status = StatusLabel()

        layout = tab_layout()
        layout.addWidget(self.title)
        layout.addWidget(self.info)
        layout.addWidget(self.file_label)
        layout.addLayout(file_row(self.file_path_input, self.btn_select_file))
        layout.addWidget(self.report)
        layout.addWidget(self.btn_process)
        layout.addWidget(self.status)
        self.setLayout(layout)
        self.update_language("en")

        self.btn_select_file.selected.connect(self.controller.select)
        self.btn_process.clicked.connect(self.controller.save)

    def update_language(self, lang: str) -> None:
        self.t = get_translations(lang).CHECKSUM_TAB
        self.title.setText(self.t["title"])
        self.info.setText(self.t["description"])
        self.file_label.setText(self.t["file"])
        self.btn_select_file.configure(
            self.t["select"], self.t["select_title"], self.t["all_files"]
        )
        self.btn_process.setText(self.t["correct"])
        self.controller.refresh()

    def show_report(self, preview: Preview) -> None:
        self.report.clear()
        cursor = self.report.textCursor()
        normal = QTextCharFormat()
        bold = QTextCharFormat()
        bold.setFontWeight(QFont.Weight.Bold)
        cursor.insertText(self.t["report"].format(preview.version), normal)
        for row in preview.rows():
            style = bold if row.original != row.calculated else normal
            for kind, value in (
                ("original", row.original),
                ("calculated", row.calculated),
            ):
                cursor.insertText(
                    f"\n{self.t[kind]} {self.t[row.name]}: {value:04X}", style
                )
