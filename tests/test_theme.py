from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMessageBox, QStyledItemDelegate

from mscoder import theme
from mscoder.__main__ import MSCoder
from mscoder.widgets import StatusLabel, confirm


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("Error: VIN must be 17 characters", "error"),
        ("Помилка: VIN повинен бути 17 символів", "error"),
        ("Error reading file: denied", "error"),
        ("Success: ISN value copied", "success"),
        ("Успішно: значення ISN скопійовано", "success"),
        ("OK", "success"),
        ("Warning: Decoded VIN is 16 chars", "warning"),
        ("Попередження: Декодований VIN", "warning"),
        ("Target file selected", "info"),
    ],
)
def test_the_status_line_is_coloured_by_what_it_says(make_widget, text, kind):
    label = make_widget(StatusLabel)
    label.setText(text)
    assert label.text() == text
    assert label.property("kind") == kind


def test_an_empty_status_line_is_hidden(make_widget):
    label = make_widget(StatusLabel)
    label.setText("OK")
    assert not label.isHidden()
    label.setText("")
    assert label.isHidden()


def test_every_tab_uses_the_status_line(make_widget):
    window = make_widget(MSCoder)
    for tab in (window.replacer_tab, window.converter_tab, window.isn_copier_tab):
        assert isinstance(tab.status, StatusLabel)


def test_confirmation_uses_text_buttons_and_defaults_to_no(make_widget, monkeypatch):
    buttons = QMessageBox.StandardButton

    def inspect(box):
        assert box.testOption(QMessageBox.Option.DontUseNativeDialog)
        assert box.icon() == QMessageBox.Icon.Warning
        assert box.standardButtons() == buttons.Yes | buttons.No
        assert all(button.icon().isNull() for button in box.buttons())
        assert box.defaultButton() == box.escapeButton() == box.button(buttons.No)
        return buttons.No

    monkeypatch.setattr(QMessageBox, "exec", inspect)
    assert not confirm(make_widget(MSCoder), "MSCoder", "Replace all matches?")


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
        assert t.muted in Path(url).read_text() or t.on_focus in Path(url).read_text()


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


def test_language_buttons_switch_the_application_language(make_widget):
    window = make_widget(MSCoder)
    assert window.language_buttons["en"].isChecked()
    window.language_buttons["uk"].click()
    assert window.current_lang == "uk"
    assert window.language_buttons["uk"].isChecked()
    assert not window.language_buttons["en"].isChecked()
    window.language_buttons["en"].click()
    assert window.current_lang == "en"
