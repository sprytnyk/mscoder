import tracemalloc

import pytest
from PySide6.QtGui import QFont

from mscoder import paths
from mscoder.tabs.checksum import ChecksumTab
from mscoder.tabs.copier import IsnCopierTab
from mscoder.tabs.replacer import VinReplacerTab
from mscoder.translations import en, uk
from mscoder.utils.checksums import FLASH_SIZE, wrong_checksums
from mscoder.utils.vin_codec import vin_to_bytes
from tests.helpers import ISN, firmware, pick, with_isn


def select(tab, choose_file, path):
    choose_file(path)
    tab.btn_select_file.click()


def test_preview_and_save_corrections(make_widget, choose_file, tmp_path):
    original = bytearray(firmware("MS43"))
    original[0x6FDAE] ^= 0xFF
    original[0x10000] ^= 0xFF
    path = tmp_path / "input.bin"
    path.write_bytes(original)
    tab = make_widget(ChecksumTab)
    select(tab, choose_file, path)

    assert tab.btn_process.isEnabled()
    report = tab.report.toPlainText()
    assert "Original Program Monitor Checksum Part 1:" in report
    assert "Corrected Calibration CRC16 Checksum:" in report
    document = tab.report.document()
    for text in ("Original Program Monitor", "Corrected Program Monitor"):
        assert document.find(text).charFormat().fontWeight() == QFont.Weight.Bold
    assert (
        document.find("Original Bootloader").charFormat().fontWeight()
        != QFont.Weight.Bold
    )
    assert list(tmp_path.iterdir()) == [path]
    tab.btn_process.click()
    [output] = [p for p in tmp_path.iterdir() if p != path]
    assert wrong_checksums(output.read_bytes(), "430069") == []
    assert path.read_bytes() == original
    assert not tab.btn_process.isEnabled()


def test_valid_unsupported_and_bad_files(make_widget, choose_file, tmp_path):
    tab = make_widget(ChecksumTab)
    path = tmp_path / "input.bin"
    path.write_bytes(firmware("MS42"))
    select(tab, choose_file, path)
    assert not tab.btn_process.isEnabled()
    assert tab.status.text() == en.CHECKSUM_TAB["valid"]
    assert "Program Monitor" not in tab.report.toPlainText()

    path.write_bytes(firmware("MS42", version="0110C7"))
    select(tab, choose_file, path)
    assert tab.status.text() == en.CHECKSUM_TAB["unsupported"]
    assert not tab.report.toPlainText()

    path.write_bytes(b"short")
    select(tab, choose_file, path)
    assert tab.status.text().startswith("Error:")
    assert not tab.btn_process.isEnabled()


def test_file_changed_after_preview_is_not_saved(make_widget, choose_file, tmp_path):
    data = bytearray(firmware("MS43"))
    data[0x10000] ^= 0xFF
    path = tmp_path / "input.bin"
    path.write_bytes(data)
    tab = make_widget(ChecksumTab)
    select(tab, choose_file, path)
    path.write_bytes(b"changed")
    tab.btn_process.click()
    assert tab.status.text() == en.CHECKSUM_TAB["changed"]
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("after_preview", [False, True], ids=["select", "save"])
def test_oversized_input_does_not_get_loaded(
    make_widget, choose_file, tmp_path, after_preview
):
    tab = make_widget(ChecksumTab)
    path = tmp_path / "input.bin"
    if after_preview:
        data = bytearray(firmware("MS43"))
        data[0x10000] ^= 0xFF
        path.write_bytes(data)
        select(tab, choose_file, path)
        assert tab.btn_process.isEnabled()

    oversized = 16 * FLASH_SIZE
    with path.open("ab") as file:
        file.truncate(oversized)

    tracemalloc.start()
    try:
        if after_preview:
            tab.btn_process.click()
        else:
            select(tab, choose_file, path)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    assert peak < 2 * FLASH_SIZE
    assert not tab.btn_process.isEnabled()
    assert list(tmp_path.iterdir()) == [path]
    if after_preview:
        assert tab.status.text() == en.CHECKSUM_TAB["changed"]
    else:
        assert str(oversized) in tab.status.text()


def test_same_second_saves_keep_every_tabs_output(
    make_widget, choose_file, tmp_path, monkeypatch
):
    path = tmp_path / "input.bin"
    first = tmp_path / "input_20261201_120000.bin"
    monkeypatch.setattr(paths, "modified_path", lambda _: first)
    old_vin = "WBADT43452G112233"
    new_vin = "WBAGN63452D123456"
    vin = slice(0x3C40, 0x3C40 + 13)
    data = bytearray(firmware("MS43"))
    data[vin] = vin_to_bytes(old_vin)
    data[0x3C24] ^= 0xFF
    path.write_bytes(data)

    checksum = make_widget(ChecksumTab)
    select(checksum, choose_file, path)
    checksum.btn_process.click()
    corrected = first.read_bytes()
    assert not wrong_checksums(corrected, "430069")

    replacer = make_widget(VinReplacerTab)
    select(replacer, choose_file, path)
    replacer.original_vin_input.setText(old_vin)
    replacer.replace_vin_input.setText(new_vin)
    replacer.btn_process.click()
    replaced = first.with_stem(f"{first.stem}_1").read_bytes()
    assert replaced[vin] == vin_to_bytes(new_vin)

    source = tmp_path / "source.bin"
    source.write_bytes(firmware("MS43", isn=ISN))
    copier = make_widget(IsnCopierTab)
    pick(copier, choose_file, source=source, target=path)
    copier.btn_process.click()
    assert first.with_stem(f"{first.stem}_2").read_bytes() == with_isn(
        "MS43", corrected, ISN
    )
    assert first.read_bytes() == corrected
    assert first.with_stem(f"{first.stem}_1").read_bytes() == replaced
    assert path.read_bytes() == data


def test_language_switch_updates_report_and_status(make_widget, choose_file, tmp_path):
    path = tmp_path / "input.bin"
    path.write_bytes(firmware("MS43"))
    tab = make_widget(ChecksumTab)
    select(tab, choose_file, path)
    tab.update_language("uk")
    assert tab.status.text() == uk.CHECKSUM_TAB["valid"]
    assert uk.CHECKSUM_TAB["program_low"] in tab.report.toPlainText()
