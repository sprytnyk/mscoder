import sys

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QFileDialog

from mscoder.__main__ import MSCoder
from mscoder.tabs.checksum import ChecksumTab
from mscoder.tabs.converter import VinConverterTab
from mscoder.tabs.copier import IsnCopierTab
from mscoder.translations import en, uk
from tests.helpers import ISN, copy, firmware, pick, save, with_isn


def test_quit_shortcut_works_while_editing_a_vin(make_widget, app):
    modifiers = [Qt.KeyboardModifier.ControlModifier]
    if sys.platform == "darwin":
        modifiers.append(Qt.KeyboardModifier.MetaModifier)
    for modifier in modifiers:
        window = make_widget(MSCoder)
        window.show()
        window.activateWindow()
        field = window.replacer_tab.replace_vin_input
        field.setFocus()
        app.processEvents()
        assert field.hasFocus()
        QTest.keyClick(field, Qt.Key.Key_Q, modifier)
        assert not window.isVisible()


def test_shortcuts_follow_tab_order_after_language_switch(make_widget, app):
    window = make_widget(MSCoder)
    window.show()
    window.activateWindow()
    app.processEvents()
    assert window.isn_copier_tab.dme_type_label.text() == "DME Type:"
    window.language_buttons["uk"].click()
    assert window.isn_copier_tab.dme_type_label.text() == "DME Type:"
    tabs = (
        ("tab_replacer", window.replacer_tab),
        ("tab_converter", window.converter_tab),
        ("tab_isn_copier", window.isn_copier_tab),
        ("tab_checksum", window.checksum_tab),
        ("tab_about", window.about_tab),
    )
    for index in (1, 2, 3, 4, 0):
        key, tab = tabs[index]
        QTest.keyClick(
            window, Qt.Key(Qt.Key.Key_1 + index), Qt.KeyboardModifier.AltModifier
        )
        assert window.tabs.currentWidget() is tab
        assert window.tabs.tabText(index) == uk.COMMON[key]


def test_bad_hex_keeps_the_previous_vin(make_widget):
    tab = make_widget(VinConverterTab)
    tab.update_language("uk")
    tab.hex_input.setText("  0X20 2CA35D1031050900410820c3 ")
    tab.btn_to_str.click()
    assert tab.vin_input.text() == "WBADT43452G112233"
    tab.hex_input.setText("FF" * 13)
    tab.btn_to_str.click()
    assert tab.status.text() == uk.CONVERTER["error_hex_not_vin"]
    assert tab.vin_input.text() == "WBADT43452G112233"


def test_cancel_keeps_preview_and_failed_selection_discards_it(
    make_widget, tmp_path, choose_file, monkeypatch
):
    tab = make_widget(ChecksumTab)
    data = bytearray(firmware("MS43"))
    data[0] ^= 1
    path = save(tmp_path, "preview.bin", data)
    choose_file(path)
    tab.btn_select_file.click()
    report = tab.report.toPlainText()
    assert report
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: ("", ""))
    tab.btn_select_file.click()
    assert tab.report.toPlainText() == report
    assert tab.btn_process.isEnabled()
    choose_file(tmp_path / "missing.bin")
    tab.btn_select_file.click()
    tab.update_language("uk")
    assert not tab.report.toPlainText()
    assert not tab.btn_process.isEnabled()
    assert tab.status.text().startswith("Помилка")
    assert list(tmp_path.iterdir()) == [path]


def test_copy_uses_latest_source_even_when_size_is_unchanged(
    make_widget, tmp_path, choose_file
):
    tab = make_widget(IsnCopierTab)
    source = save(tmp_path, "source.bin", firmware("MS43"))
    target = save(tmp_path, "target.bin", firmware("MS43"))
    pick(tab, choose_file, source=source, target=target)
    source.write_bytes(firmware("MS43", isn=ISN))
    [output] = copy(tab, tmp_path)
    assert tab.isn_value_display.text() == ISN.hex().upper()
    assert output.read_bytes() == with_isn("MS43", target.read_bytes(), ISN)
    assert tab.status.text().startswith(
        en.ISN_COPIER["success"].format(ISN.hex().upper(), output.name)
    )


def test_missing_target_reports_read_failure_without_writing(
    make_widget, tmp_path, choose_file
):
    tab = make_widget(IsnCopierTab)
    source = save(tmp_path, "source.bin", firmware("MS43"))
    pick(tab, choose_file, source=source, target=tmp_path / "missing.bin")
    assert tab.status.text() == en.ISN_COPIER["target_selected"]
    tab.btn_process.click()
    assert tab.status.text() == "Error reading target file"
    assert list(tmp_path.iterdir()) == [source]
