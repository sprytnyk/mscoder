"""About tab - application information and credits."""

from PySide6.QtWidgets import QLabel, QWidget

from .. import __version__
from ..translations import get_translations
from ..widgets import tab_layout


class AboutTab(QWidget):
    """About and usage information tab."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.lang = "en"
        self._init_ui()
        self.update_language("en")

    def _init_ui(self) -> None:
        """Initialize UI components."""
        self.layout = tab_layout()

        # Title
        self.title = QLabel()
        self.title.setObjectName("title")
        self.layout.addWidget(self.title)

        # Version and author
        body_font = self.font()
        if body_font.pointSizeF() > 0:
            body_font.setPointSizeF(body_font.pointSizeF() + 1)
        else:
            body_font.setPixelSize(body_font.pixelSize() + 1)

        self.author = QLabel()
        self.author.setFont(body_font)
        self.author.setOpenExternalLinks(True)
        self.layout.addWidget(self.author)

        self.version = QLabel()
        self.version.setObjectName("version")
        self.version.setFont(body_font)
        self.layout.addWidget(self.version)

        self.guide = QLabel()
        self.guide.setFont(body_font)
        self.guide.setOpenExternalLinks(True)
        self.layout.addWidget(self.guide)

        # Add stretch to push content to top
        self.layout.addStretch()

        self.setLayout(self.layout)

    def update_language(self, lang: str) -> None:
        """Update UI text for the specified language."""
        self.lang = lang
        self.t = get_translations(lang).ABOUT
        self.title.setText(self.t["title"])
        self.author.setText(self.t["author"])
        self.version.setText(self.t["version"].format(version=__version__))
        self.guide.setText(self.t["guide"])
