"""About tab - application information and credits."""

from PySide6.QtWidgets import QLabel, QWidget

from .. import __version__
from ..translations import get_translations
from ..widgets import tab_layout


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
        self.author = QLabel(font=body_font, openExternalLinks=True)
        self.version = QLabel(objectName="version", font=body_font)
        self.guide = QLabel(font=body_font, openExternalLinks=True)

        layout = tab_layout()
        layout.addWidget(self.title)
        layout.addWidget(self.author)
        layout.addWidget(self.version)
        layout.addWidget(self.guide)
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
