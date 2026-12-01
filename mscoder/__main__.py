"""MS43 MSCoder - Main application window."""

import sys
from functools import partial
from pathlib import Path

from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

if __package__:
    from . import theme
    from .paths import ASSETS
    from .tabs import (
        AboutTab,
        ChecksumTab,
        IsnCopierTab,
        VinConverterTab,
        VinReplacerTab,
    )
    from .translations import get_translations
else:
    # Direct execution, including the PyInstaller entry point.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from mscoder import theme
    from mscoder.paths import ASSETS
    from mscoder.tabs import (
        AboutTab,
        ChecksumTab,
        IsnCopierTab,
        VinConverterTab,
        VinReplacerTab,
    )
    from mscoder.translations import get_translations

APP_ICON = str(ASSETS / "icon.ico")


class MSCoder(QMainWindow):
    """Main window with tabs."""

    def __init__(self):
        super().__init__()
        self.current_lang = "en"
        self._init_ui()
        self._update_ui_language()

    def _init_ui(self) -> None:
        """Initialize UI components."""
        self.setWindowTitle(get_translations(self.current_lang).COMMON["window_title"])
        self.resize(850, 740)  # tall enough for the ISN copier with a long message

        # Create central widget
        central_widget = QWidget()
        central_widget.setObjectName("central")
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(14, 12, 14, 14)
        main_layout.setSpacing(10)

        # Language buttons at the top
        lang_layout = QHBoxLayout()
        self.language_buttons = {}
        for language, flag, name in (
            ("en", "🇬🇧", "English"),
            ("uk", "🇺🇦", "Українська"),
        ):
            button = QPushButton(flag, objectName="languageButton")
            button.setCheckable(True)
            button.setAccessibleName(name)
            button.setToolTip(name)
            button.clicked.connect(
                lambda checked=False, lang=language: self._change_language(lang)
            )
            self.language_buttons[language] = button
            if language == "uk":
                lang_layout.addWidget(QLabel("|", objectName="languageLabel"))
            lang_layout.addWidget(button)
        lang_layout.addStretch()
        main_layout.addLayout(lang_layout)

        # Create tab widget
        self.tabs = QTabWidget()
        self.replacer_tab = VinReplacerTab(self)
        self.converter_tab = VinConverterTab(self)
        self.isn_copier_tab = IsnCopierTab(self)
        self.checksum_tab = ChecksumTab(self)
        self.about_tab = AboutTab(self)

        self.tabs.addTab(self.replacer_tab, "")
        self.tabs.addTab(self.converter_tab, "")
        self.tabs.addTab(self.isn_copier_tab, "")
        self.tabs.addTab(self.checksum_tab, "")
        self.tabs.addTab(self.about_tab, "")

        main_layout.addWidget(self.tabs)
        central_widget.setLayout(main_layout)

        # Add keyboard shortcuts for tabs
        for index in range(self.tabs.count()):
            QShortcut(QKeySequence(f"Alt+{index + 1}"), self).activated.connect(
                partial(self.tabs.setCurrentIndex, index)
            )

    def _change_language(self, language: str) -> None:
        """Switch the application language."""
        self.current_lang = language
        self._update_ui_language()

    def _update_ui_language(self) -> None:
        """Update all UI elements for current language."""
        t = get_translations(self.current_lang).COMMON
        self.setWindowTitle(t["window_title"])
        for language, button in self.language_buttons.items():
            button.setChecked(language == self.current_lang)
        self.tabs.setTabText(0, t["tab_replacer"])
        self.tabs.setTabText(1, t["tab_converter"])
        self.tabs.setTabText(2, t["tab_isn_copier"])
        self.tabs.setTabText(3, t["tab_checksum"])
        self.tabs.setTabText(4, t["tab_about"])

        # Update all tabs
        self.converter_tab.update_language(self.current_lang)
        self.replacer_tab.update_language(self.current_lang)
        self.isn_copier_tab.update_language(self.current_lang)
        self.checksum_tab.update_language(self.current_lang)
        self.about_tab.update_language(self.current_lang)


def main() -> None:
    """Main entry point for the application."""
    app = QApplication(sys.argv)
    app.setApplicationName("MSCoder")
    theme.install(app)
    icon = QIcon(APP_ICON)
    app.setWindowIcon(icon)

    window = MSCoder()
    window.setWindowIcon(icon)
    window.show()
    window.replacer_tab.original_vin_input.setFocus()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
