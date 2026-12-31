"""Widgets shared by the tabs."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# how messages start in each language, so the status line can colour them
_KINDS = {
    "error": ("Error", "Помилка"),
    "warning": ("Warning", "Попередження"),
    "success": ("Success", "Успішно", "OK"),
}


def kind_of(text: str) -> str:
    for kind, starts in _KINDS.items():
        if text.startswith(starts):
            return kind
    return "info"


class StatusLabel(QLabel):
    """The line under a tab's buttons. Red for errors, green for success, hidden when empty."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("status")
        self.setWordWrap(True)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.hide()

    def setText(self, text: str) -> None:
        super().setText(text)
        self.setProperty("kind", kind_of(text))
        self.setVisible(bool(text))
        # the stylesheet picks the colour by "kind", so it has to look again
        self.style().unpolish(self)
        self.style().polish(self)


def tab_layout() -> QVBoxLayout:
    """The same margins and gaps on every tab."""
    layout = QVBoxLayout()
    layout.setContentsMargins(24, 22, 24, 22)
    layout.setSpacing(8)
    return layout


def confirm(parent: QWidget, title: str, message: str) -> bool:
    buttons = QMessageBox.StandardButton
    box = QMessageBox(parent)
    box.setOption(QMessageBox.Option.DontUseNativeDialog)
    box.setWindowTitle(title)
    box.setIcon(QMessageBox.Icon.Warning)
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText(message)
    box.setStandardButtons(buttons.Yes | buttons.No)
    for button in box.buttons():
        button.setIcon(QIcon())
    box.setDefaultButton(buttons.No)
    box.setEscapeButton(buttons.No)
    answer = box.exec()
    box.deleteLater()
    return answer == buttons.Yes


class FileButton(QPushButton):
    selected = Signal(str)

    def __init__(self):
        super().__init__()
        self.clicked.connect(self._choose)

    def configure(self, label: str, title: str, file_filter: str) -> None:
        self.setText(label)
        self.title = title
        self.file_filter = file_filter

    def _choose(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self.parentWidget(), self.title, "", self.file_filter
        )
        if path:
            self.selected.emit(path)


def file_row(path: QLineEdit, button: FileButton) -> QHBoxLayout:
    row = QHBoxLayout()
    row.addWidget(path)
    row.addWidget(button)
    return row
