from PySide6.QtWidgets import QLabel, QLineEdit, QPushButton, QWidget

from ..controllers import ReplacerController
from ..services.vin import VinFields, VinService
from ..translations import get_translations
from ..widgets import FileButton, StatusLabel, confirm, file_row, tab_layout


class VinReplacerTab(QWidget):
    def __init__(self, parent=None, *, service: VinService | None = None):
        super().__init__(parent)
        self.controller = ReplacerController(self, service or VinService())
        self.description = QLabel(objectName="title")
        self.info = QLabel(objectName="info", wordWrap=True)
        self.supported_label = QLabel(objectName="supported")
        self.original_label = QLabel(objectName="fieldLabel")
        self.original_vin_input = QLineEdit(
            objectName="mono", placeholderText="WBADT43452G112233"
        )
        self.replace_label = QLabel(objectName="fieldLabel")
        self.replace_vin_input = QLineEdit(
            objectName="mono", placeholderText="WBAGN63452D123456"
        )
        self.file_label = QLabel(objectName="fieldLabel")
        self.file_path_input = QLineEdit(readOnly=True)
        self.btn_select_file = FileButton()
        self.btn_process = QPushButton(objectName="primary")
        self.status = StatusLabel()

        layout = tab_layout()
        layout.addWidget(self.description)
        layout.addWidget(self.info)
        layout.addWidget(self.supported_label)
        layout.addWidget(self.original_label)
        layout.addWidget(self.original_vin_input)
        layout.addWidget(self.replace_label)
        layout.addWidget(self.replace_vin_input)
        layout.addWidget(self.file_label)
        layout.addLayout(file_row(self.file_path_input, self.btn_select_file))
        layout.addWidget(self.btn_process)
        layout.addWidget(self.status)
        layout.addStretch()

        self.setLayout(layout)
        self.update_language("en")

        self.btn_select_file.selected.connect(self._select_file)
        self.btn_process.clicked.connect(self.controller.replace)

    def update_language(self, lang: str) -> None:
        translations = get_translations(lang)
        self.t = translations.REPLACER
        self.checksum_text = translations.CHECKSUMS
        self.description.setText(self.t["title"])
        self.info.setText(self.t["description"])
        self.supported_label.setText(f"<b>{self.t['supported']}</b>")
        self.original_label.setText(self.t["original_vin"])
        self.replace_label.setText(self.t["replace_vin"])
        self.file_label.setText(self.t["binary_file"])
        self.btn_select_file.configure(
            self.t["btn_select"], self.t["select_file_title"], self.t["all_files"]
        )
        self.btn_process.setText(self.t["btn_process"])

    def confirm_vin(self, fields: VinFields, occurrences: int) -> bool:
        message = self.t[f"confirm_vin_{fields}"].format(occurrences)
        return confirm(self, self.t["title"], message)

    def _select_file(self, path: str) -> None:
        self.file_path_input.setText(path)
        self.status.setText(self.t["file_selected"])
