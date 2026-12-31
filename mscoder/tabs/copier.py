from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QWidget,
)

from ..controllers import CopierController
from ..services.copier import CopierService
from ..translations import get_translations
from ..utils.dme import DME_CONFIGS, ImageRole
from ..widgets import FileButton, StatusLabel, confirm, file_row, tab_layout


class IsnCopierTab(QWidget):
    def __init__(self, parent=None, *, service: CopierService | None = None):
        super().__init__(parent)
        self.controller = CopierController(self, service or CopierService())
        self._finishes_bypass = False
        self.description = QLabel(objectName="title")
        self.info = QLabel(objectName="info", wordWrap=True)
        self.dme_type_label = QLabel(objectName="fieldLabel")
        self.dme_selector = QComboBox()
        self.dme_selector.addItems(list(DME_CONFIGS))
        self.dme_selector.setCurrentText("MS43")
        self.source_label = QLabel(objectName="fieldLabel")
        self.source_file_input = QLineEdit(readOnly=True)
        self.btn_select_source = FileButton()
        self.isn_label = QLabel(objectName="fieldLabel")
        self.isn_value_display = QLineEdit(readOnly=True, objectName="mono")
        self.target_label = QLabel(objectName="fieldLabel")
        self.target_file_input = QLineEdit(readOnly=True)
        self.btn_select_target = FileButton()
        self.immobiliser_bypass_checkbox = QCheckBox()
        self.immobiliser_revert_checkbox = QCheckBox()
        self.reset_options()
        self.btn_process = QPushButton(objectName="primary")
        self.status = StatusLabel()

        layout = tab_layout()
        layout.addWidget(self.description)
        layout.addWidget(self.info)
        layout.addWidget(self.dme_type_label)
        layout.addWidget(self.dme_selector)
        layout.addWidget(self.source_label)
        layout.addLayout(file_row(self.source_file_input, self.btn_select_source))
        layout.addWidget(self.isn_label)
        layout.addWidget(self.isn_value_display)
        layout.addWidget(self.target_label)
        layout.addLayout(file_row(self.target_file_input, self.btn_select_target))
        layout.addWidget(self.immobiliser_bypass_checkbox)
        layout.addWidget(self.immobiliser_revert_checkbox)
        layout.addWidget(self.btn_process)
        layout.addWidget(self.status)
        layout.addStretch()
        self.setLayout(layout)
        self.update_language("en")

        self.dme_selector.currentIndexChanged.connect(self.controller.change_dme)
        self.btn_select_source.selected.connect(self.controller.select_source)
        self.btn_select_target.selected.connect(self.controller.select_target)
        self.btn_process.clicked.connect(self.controller.copy)

    def update_language(self, lang: str) -> None:
        translations = get_translations(lang)
        self.t = translations.ISN_COPIER
        self.checksum_text = translations.CHECKSUMS
        self.description.setText(self.t["title"])
        self.info.setText(self.t["description"])
        self.dme_type_label.setText(self.t.get("dme_type", "DME Type:"))
        self.source_label.setText(self.t["source_file"])
        self.target_label.setText(self.t["target_file"])
        self.isn_label.setText(self.t["value_label"])
        self.btn_select_source.configure(
            self.t["btn_select"], self.t["select_source_title"], self.t["all_files"]
        )
        self.btn_select_target.configure(
            self.t["btn_select"], self.t["select_target_title"], self.t["all_files"]
        )
        self.btn_process.setText(self.t["btn_process"])
        self._set_bypass_label()
        self.immobiliser_revert_checkbox.setText(self.t["immobiliser_revert"])

    def confirm_family(self, role: ImageRole) -> bool:
        message = self.t[f"confirm_{role}"].format(self.dme_selector.currentText())
        return confirm(self, self.t["title"], message)

    def _set_bypass_label(self) -> None:
        key = "immobiliser_finish" if self._finishes_bypass else "immobiliser_bypass"
        self.immobiliser_bypass_checkbox.setText(self.t[key])

    def reset_options(self) -> None:
        for box in (self.immobiliser_bypass_checkbox, self.immobiliser_revert_checkbox):
            box.setChecked(False)
            box.hide()

    def show_options(self, state: str) -> None:
        if state == "patched":
            self.immobiliser_revert_checkbox.show()
        elif state in ("original", "partial"):
            self._finishes_bypass = state == "partial"
            self._set_bypass_label()
            self.immobiliser_bypass_checkbox.show()
