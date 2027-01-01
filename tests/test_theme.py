from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox, QStyledItemDelegate

from mscoder import paths, theme
from mscoder.__main__ import MSCoder, open_settings
from mscoder.widgets import StatusLabel, confirm


@pytest.mark.parametrize("kind", ["info", "error", "warning", "success"])
@pytest.mark.parametrize("text", ["OK", "Помилка", "Target file selected"])
def test_status_colour_is_independent_of_the_text(make_widget, text, kind):
    label = make_widget(StatusLabel)
    label.setText(text, kind)
    assert label.text() == text
    assert label.property("kind") == kind


def test_an_empty_status_line_is_hidden(make_widget):
    label = make_widget(StatusLabel)
    label.setText("OK", "success")
    assert not label.isHidden()
    label.setText("")
    assert label.isHidden()
    assert label.property("kind") == "info"


def test_every_tab_uses_the_status_line(window):
    for tab in (window.replacer_tab, window.converter_tab, window.isn_copier_tab):
        assert isinstance(tab.status, StatusLabel)


def test_confirmation_uses_text_buttons_and_defaults_to_no(window, monkeypatch):
    buttons = QMessageBox.StandardButton

    def inspect(box):
        assert box.testOption(QMessageBox.Option.DontUseNativeDialog)
        assert box.icon() == QMessageBox.Icon.Warning
        assert box.standardButtons() == buttons.Yes | buttons.No
        assert all(button.icon().isNull() for button in box.buttons())
        assert box.defaultButton() == box.escapeButton() == box.button(buttons.No)
        return buttons.No

    monkeypatch.setattr(QMessageBox, "exec", inspect)
    assert not confirm(window, "MSCoder", "Replace all matches?")


@pytest.mark.parametrize(
    ("scheme", "expected"),
    [
        (Qt.ColorScheme.Dark, theme.DARK),
        (Qt.ColorScheme.Light, theme.LIGHT),
        (Qt.ColorScheme.Unknown, theme.LIGHT),
    ],
)
def test_follows_the_system_light_or_dark_setting(scheme, expected):
    assert theme.for_scheme(scheme) is expected


@pytest.mark.parametrize("t", [theme.DARK, theme.LIGHT])
def test_the_stylesheet_points_at_icons_that_exist(app, t):
    sheet = theme.stylesheet(t)
    urls = [part.split('")')[0] for part in sheet.split('url("')[1:]]
    assert len(urls) == 3  # the dropdown's two carets and the check mark
    for url in urls:
        assert Path(url).is_file()
        icon = Path(url).read_text()
        assert t.muted in icon or t.on_focus in icon


def test_dropdown_rows_get_padding_and_rounded_corners(app, make_widget):
    # Qt's default dropdown rows ignore the stylesheet's ::item padding
    theme.install(app)
    window = make_widget(MSCoder)
    window.show()
    assert (
        type(window.isn_copier_tab.dme_selector.itemDelegate()) is QStyledItemDelegate
    )
    for t in (theme.DARK, theme.LIGHT):
        assert "QComboBox QAbstractItemView::item {" in theme.stylesheet(t)


def test_language_buttons_switch_the_application_language(window):
    assert window.language_buttons["en"].isChecked()
    window.language_buttons["uk"].click()
    assert window.current_lang == "uk"
    assert window.language_buttons["uk"].isChecked()
    assert not window.language_buttons["en"].isChecked()
    window.language_buttons["en"].click()
    assert window.current_lang == "en"


def test_theme_changes_preserve_input_and_follow_system_only_when_selected(window, app):
    selector = window.theme_selector
    hints = app.styleHints()
    field = window.converter_tab.vin_input
    window.tabs.setCurrentWidget(window.converter_tab)
    field.setText("WBADT43452G112233")
    assert selector.currentData() == "system"
    hints.colorSchemeChanged.emit(Qt.ColorScheme.Dark)
    assert app.styleSheet() == theme.stylesheet(theme.DARK)
    selector.setCurrentText("Light")
    hints.colorSchemeChanged.emit(Qt.ColorScheme.Dark)
    assert app.styleSheet() == theme.stylesheet(theme.LIGHT)
    selector.setCurrentText("Dark")
    hints.colorSchemeChanged.emit(Qt.ColorScheme.Light)
    assert app.palette().window().color().name() == theme.DARK.window
    window.language_buttons["uk"].click()
    assert selector.currentText() == "Темна"
    assert selector.accessibleName() == "Тема"
    assert window.tabs.currentWidget() is window.converter_tab
    assert field.text() == "WBADT43452G112233"
    selector.setCurrentText("Системна")
    assert app.styleSheet() == theme.stylesheet(theme.for_scheme(hints.colorScheme()))
    hints.colorSchemeChanged.emit(Qt.ColorScheme.Light)
    assert app.styleSheet() == theme.stylesheet(theme.LIGHT)


@pytest.mark.parametrize(
    ("platform", "base"),
    [
        ("linux", ".config"),
        ("darwin", "Library/Application Support"),
        ("win32", "AppData/Roaming"),
    ],
)
def test_settings_path_defaults(monkeypatch, tmp_path, platform, base):
    monkeypatch.setattr(paths, "sys", SimpleNamespace(platform=platform))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.delenv("APPDATA", raising=False)
    monkeypatch.setenv("XDG_CONFIG_HOME", "relative")
    expected = tmp_path / base / "sprytnyk.dev/MSCoder/settings.ini"
    assert paths.settings_path() == expected


def test_windows_settings_follow_roaming_appdata(monkeypatch, tmp_path):
    monkeypatch.setattr(paths, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    assert paths.settings_path() == tmp_path / "sprytnyk.dev/MSCoder/settings.ini"


def test_theme_persists_in_settings_ini(make_widget, tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    path = tmp_path / "sprytnyk.dev/MSCoder/settings.ini"
    old = tmp_path / "sprytnyk/MSCoder.conf"
    old.parent.mkdir()
    old.write_text("[General]\ntheme=light\n")

    def launch():
        return MSCoder(settings=open_settings())

    first = make_widget(launch)
    assert first.theme_selector.currentText() == "System"
    assert not path.exists()
    first.language_buttons["uk"].click()
    first.theme_selector.setCurrentText("Темна")
    assert "theme=dark" in path.read_text().splitlines()
    first.close()
    second = make_widget(launch)
    assert second.theme_selector.currentText() == "Dark"
    second.theme_selector.setCurrentText("System")
    assert make_widget(launch).theme_selector.currentText() == "System"
    assert "theme=system" in path.read_text().splitlines()
    assert old.read_text() == "[General]\ntheme=light\n"
