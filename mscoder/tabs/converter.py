from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QWidget

from ..controllers import ConverterController
from ..translations import get_translations
from ..widgets import StatusLabel, tab_layout


class VinConverterTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = ConverterController(self)
        self.description = QLabel(objectName="title")
        self.info = QLabel(objectName="info", wordWrap=True)
        self.supported_label = QLabel(objectName="supported")
        self.vin_label = QLabel(objectName="fieldLabel")
        self.vin_input = QLineEdit(
            objectName="mono", placeholderText="WBADT43452G112233"
        )
        self.hex_label = QLabel(objectName="fieldLabel")
        self.hex_input = QLineEdit(
            objectName="mono", placeholderText="202CA35D1031050900410820C3"
        )
        self.btn_to_hex = QPushButton(objectName="primary")
        self.btn_to_str = QPushButton(objectName="primary")
        self.status = StatusLabel()

        layout = tab_layout()
        layout.addWidget(self.description)
        layout.addWidget(self.info)
        layout.addWidget(self.supported_label)
        layout.addWidget(self.vin_label)
        layout.addWidget(self.vin_input)
        layout.addWidget(self.hex_label)
        layout.addWidget(self.hex_input)

        buttons = QHBoxLayout()
        buttons.addWidget(self.btn_to_hex)
        buttons.addWidget(self.btn_to_str)
        layout.addLayout(buttons)
        layout.addWidget(self.status)
        layout.addStretch()

        self.setLayout(layout)
        self.update_language("en")

        self.btn_to_hex.clicked.connect(self.controller.to_hex)
        self.btn_to_str.clicked.connect(self.controller.to_vin)

    def update_language(self, lang: str) -> None:
        self.t = get_translations(lang).CONVERTER
        self.description.setText(self.t["title"])
        self.info.setText(self.t["description"])
        self.supported_label.setText(f"<b>{self.t['supported']}</b>")
        self.vin_label.setText(self.t["vin_string"])
        self.hex_label.setText(self.t["hex_bytes"])
        self.btn_to_hex.setText(self.t["btn_to_hex"])
        self.btn_to_str.setText(self.t["btn_to_str"])
