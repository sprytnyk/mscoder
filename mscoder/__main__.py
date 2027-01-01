import sys
from functools import partial
from pathlib import Path

from PySide6.QtCore import QSettings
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

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mscoder import theme
from mscoder.paths import APP_NAME, ASSETS, ORGANIZATION, settings_path
from mscoder.repository import FileRepository, FirmwareRepository
from mscoder.services.checksum import ChecksumService
from mscoder.services.copier import CopierService
from mscoder.services.vin import VinService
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
    def __init__(
        self,
        *,
        repository: FirmwareRepository | None = None,
        settings: QSettings | None = None,
    ):
        super().__init__()
        if repository is None:
            repository = FileRepository()
        self.resize(850, 740)
        QShortcut(QKeySequence("Ctrl+Q"), self).activated.connect(self.close)
        if sys.platform == "darwin":
            QShortcut(QKeySequence("Meta+Q"), self).activated.connect(self.close)

        central_widget = QWidget()
        central_widget.setObjectName("central")
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(14, 12, 14, 14)
        main_layout.setSpacing(10)

        header = QHBoxLayout()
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
                header.addWidget(QLabel("|", objectName="languageLabel"))
            header.addWidget(button)
        header.addStretch()
        self.theme_selector = theme.ThemeSelector(settings)
        header.addWidget(self.theme_selector)
        main_layout.addLayout(header)

        self.tabs = QTabWidget()
        self.replacer_tab = VinReplacerTab(self, service=VinService(repository))
        self.converter_tab = VinConverterTab(self)
        self.isn_copier_tab = IsnCopierTab(self, service=CopierService(repository))
        self.checksum_tab = ChecksumTab(self, service=ChecksumService(repository))
        self.about_tab = AboutTab(self)
        self._pages = (
            ("tab_replacer", self.replacer_tab),
            ("tab_converter", self.converter_tab),
            ("tab_isn_copier", self.isn_copier_tab),
            ("tab_checksum", self.checksum_tab),
            ("tab_about", self.about_tab),
        )
        for index, (_, tab) in enumerate(self._pages):
            self.tabs.addTab(tab, "")
            QShortcut(QKeySequence(f"Alt+{index + 1}"), self).activated.connect(
                partial(self.tabs.setCurrentIndex, index)
            )
        main_layout.addWidget(self.tabs)
        self.tabs.currentChanged.connect(self._tab_changed)
        self._change_language("en")

    def _tab_changed(self, index: int) -> None:
        if self.tabs.widget(index) is self.about_tab:
            self.about_tab.check_for_updates()

    def _change_language(self, language: str) -> None:
        self.current_lang = language
        common = get_translations(language).COMMON
        self.theme_selector.translate_items(common)
        self.setWindowTitle(common["window_title"])
        for code, button in self.language_buttons.items():
            button.setChecked(code == language)
        for index, (key, tab) in enumerate(self._pages):
            self.tabs.setTabText(index, common[key])
            tab.update_language(language)


def open_settings() -> QSettings:
    return QSettings(str(settings_path()), QSettings.Format.IniFormat)


def main() -> None:
    """Main entry point for the application."""
    app = QApplication(sys.argv)
    app.setOrganizationName(ORGANIZATION)
    app.setOrganizationDomain(ORGANIZATION)
    app.setApplicationName(APP_NAME)
    theme.install(app)
    icon = QIcon(APP_ICON)
    app.setWindowIcon(icon)

    window = MSCoder(settings=open_settings())
    app.aboutToQuit.connect(window.deleteLater)
    window.setWindowIcon(icon)
    window.show()
    window.replacer_tab.original_vin_input.setFocus()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
