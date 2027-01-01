"""About tab - application information and credits."""

from typing import Literal

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from .. import __version__
from ..releases import check_for_update
from ..services.updates import Newer, Result
from ..translations import get_translations
from ..widgets import tab_layout


class LinkLabel(QLabel):
    def __init__(self, font):
        super().__init__(font=font, openExternalLinks=True)
        self.setTextFormat(Qt.TextFormat.RichText)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.PaletteChange and self.text():
            text = self.text()
            self.clear()
            self.setText(text)


class Spinner(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(18, 18)
        self.angle = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._advance)

    def showEvent(self, event):
        self.timer.start(32)
        super().showEvent(event)

    def hideEvent(self, event):
        self.timer.stop()
        super().hideEvent(event)

    def _advance(self):
        self.angle = (self.angle - 12) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(self.palette().link(), 2)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(self.rect().adjusted(2, 2, -2, -2), self.angle * 16, 250 * 16)


class AboutTab(QWidget):
    """About and usage information tab."""

    def __init__(self, parent=None):
        super().__init__(parent)
        body_font = self.font()
        if body_font.pointSizeF() > 0:
            body_font.setPointSizeF(body_font.pointSizeF() + 1)
        else:
            body_font.setPixelSize(body_font.pixelSize() + 1)

        self.title = QLabel(objectName="title")
        self.author = LinkLabel(body_font)
        self.version = QLabel(objectName="version", font=body_font)
        self.guide = LinkLabel(body_font)
        self.result: Result | Literal["checking"] | None = None
        self.spinner = Spinner()
        self.status = LinkLabel(body_font)
        row = QHBoxLayout()
        row.addWidget(self.spinner)
        row.addWidget(self.status, 1)

        layout = tab_layout()
        layout.addWidget(self.title)
        layout.addWidget(self.author)
        layout.addWidget(self.version)
        layout.addWidget(self.guide)
        layout.addLayout(row)
        layout.addStretch()
        self.setLayout(layout)
        self.update_language("en")

    def update_language(self, lang: str) -> None:
        """Update UI text for the specified language."""
        self.t = get_translations(lang).ABOUT
        self.title.setText(self.t["title"])
        self.author.setText(self.t["author"])
        self.version.setText(self.t["version"].format(version=__version__))
        self.guide.setText(self.t["guide"])
        self._render_status()

    def check_for_updates(self) -> None:
        if self.result in (None, "failed"):
            self.result = "checking"
            self._render_status()
            check_for_update(self, self._finished)

    def _finished(self, result: Result) -> None:
        self.result = result
        self._render_status()

    def _render_status(self) -> None:
        self.spinner.setVisible(self.result == "checking")
        if isinstance(self.result, Newer):
            text = self.t["update_newer"].format(
                version=self.result.version, url=self.result.url
            )
        elif self.result == "up_to_date":
            text = self.t["update_none"]
        elif self.result is None:
            text = ""
        else:
            text = self.t[f"update_{self.result}"]
        self.status.setText(text)
