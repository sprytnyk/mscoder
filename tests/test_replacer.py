from pathlib import Path

import pytest
from PySide6.QtWidgets import QMessageBox

from mscoder.tabs.replacer import VinReplacerTab
from mscoder.translations import en
from mscoder.utils import vin_to_bytes
from tests.helpers import assert_peak_below, changed_offsets, firmware, new_files, save

OLD_VIN = "WBADT43452G112233"
NEW_VIN = "WBAGN63452D123456"
FIRST, SECOND = 0x1000, 0x3F000  # where the made-up file holds the VIN


@pytest.fixture
def tab(window) -> VinReplacerTab:
    return window.replacer_tab


@pytest.fixture
def dump(tmp_path: Path) -> Path:
    data = bytearray((i * 13 + 5) % 251 for i in range(256 * 1024))
    for at in (FIRST, SECOND):
        data[at : at + 13] = vin_to_bytes(OLD_VIN)
    path = tmp_path / "ms41.bin"
    path.write_bytes(bytes(data))
    return path


def run(tab: VinReplacerTab, choose_file, path: Path, old: str, new: str) -> None:
    choose_file(path)
    tab.btn_select_file.click()
    tab.original_vin_input.setText(old)
    tab.replace_vin_input.setText(new)
    tab.btn_process.click()


def test_replaces_every_copy_of_the_vin(tab, choose_file, dump: Path, tmp_path: Path):
    original = dump.read_bytes()
    before = set(tmp_path.iterdir())
    run(tab, choose_file, dump, OLD_VIN, NEW_VIN)

    [out] = new_files(tmp_path, before)
    assert out.name.startswith("ms41_") and out.suffix == ".bin"
    data = out.read_bytes()
    for at in (FIRST, SECOND):
        assert data[at : at + 13] == vin_to_bytes(NEW_VIN)
    allowed = set(range(FIRST, FIRST + 13)) | set(range(SECOND, SECOND + 13))
    assert changed_offsets(original, data) <= allowed
    assert dump.read_bytes() == original
    assert tab.status.text() == en.REPLACER["success"].format(2, out.name)


def test_writes_nothing_when_the_vin_is_not_there(tab, choose_file, dump, tmp_path):
    before = set(tmp_path.iterdir())
    run(tab, choose_file, dump, "WBAEV33452KR12345", NEW_VIN)
    assert new_files(tmp_path, before) == []
    assert tab.status.text() == en.REPLACER["no_matches"]


@pytest.mark.parametrize(
    ("dme", "version", "at"),
    [
        ("MS42", "0110C6", 0x3C4A),
        ("MS42", "0110C7", 0x3C4A),
        ("MS43", "430056", 0x3C40),
        ("MS43", "430066", 0x3C40),
        ("MS43", "430069", 0x3C40),
        ("MS43", "43X001", 0x3C40),
    ],
)
def test_replaces_every_matching_vin(tab, choose_file, tmp_path, dme, version, at):
    data = bytearray(firmware(dme, version=version))
    matches = (at, at + 46, at + 13 * 46, 0x8000)
    for start in matches:
        data[start : start + 13] = vin_to_bytes(OLD_VIN)
    other = at + 2 * 46
    data[other : other + 13] = vin_to_bytes("WBAEV33452KR12345")
    path = save(tmp_path, "full.bin", data)
    run(tab, choose_file, path, OLD_VIN, NEW_VIN)
    [out] = new_files(tmp_path, {path})
    assert path.read_bytes() == data
    for start in matches:
        data[start : start + 13] = vin_to_bytes(NEW_VIN)
    assert out.read_bytes() == data
    assert tab.status.text().startswith(en.REPLACER["success"].format(4, out.name))


def test_can_replace_only_the_latest_vin(tab, choose_file, tmp_path):
    data = bytearray(firmware("MS43", version="430066"))
    data[0x3C40:0x3C4D] = vin_to_bytes("WBAEV33452KR12345")
    data[0x3C6E:0x3C7B] = vin_to_bytes(OLD_VIN)
    path = save(tmp_path, "full.bin", data)
    run(tab, choose_file, path, OLD_VIN, NEW_VIN)
    [out] = new_files(tmp_path, {path})
    data[0x3C6E:0x3C7B] = vin_to_bytes(NEW_VIN)
    assert out.read_bytes() == data
    assert tab.status.text() == en.REPLACER["success"].format(1, out.name)


@pytest.mark.parametrize("size", [24576, 65536, 262144 - 1, 524288 - 1, 524288 + 1])
def test_no_vin_edit_on_partial_image(tab, choose_file, tmp_path, size):
    path = save(tmp_path, "partial.bin", vin_to_bytes(OLD_VIN).ljust(size, b"\xff"))
    run(tab, choose_file, path, OLD_VIN, NEW_VIN)
    assert list(tmp_path.iterdir()) == [path]
    assert tab.status.text() == en.REPLACER["error_image_size"].format(size)


def test_oversized_vin_file_is_rejected_without_loading_it(tab, choose_file, tmp_path):
    path = tmp_path / "oversized.bin"
    size = 8 * 1024 * 1024
    with path.open("wb") as file:
        file.truncate(size)
    with assert_peak_below(1024 * 1024):
        run(tab, choose_file, path, OLD_VIN, NEW_VIN)
    assert tab.status.text() == en.REPLACER["error_image_size"].format(size)
    assert list(tmp_path.iterdir()) == [path]


def test_unreadable_vin_file_is_reported_on_selection(tab, choose_file, tmp_path):
    choose_file(tmp_path / "missing.bin")
    tab.btn_select_file.click()
    assert tab.status.property("kind") == "error"
    assert "missing.bin" in tab.status.text()
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("size", [256 * 1024, 512 * 1024])
def test_zero_filled_regions_are_not_vin_fields(tab, choose_file, tmp_path, size):
    path = save(tmp_path, "full.bin", bytes(size))
    run(tab, choose_file, path, "0" * 17, NEW_VIN)
    assert list(tmp_path.iterdir()) == [path]
    assert tab.status.text() == en.REPLACER["error_blank_vin"]


def test_letter_f_does_not_match_erased_bytes(tab, choose_file, tmp_path, monkeypatch):
    monkeypatch.setattr(tab, "confirm_vin", lambda fields, count: count == 1)
    padding = b"\xff" * (512 * 1024 - 13)
    path = save(tmp_path, "full.bin", padding + vin_to_bytes("F" * 17))
    run(tab, choose_file, path, "F" * 17, NEW_VIN)
    [out] = new_files(tmp_path, {path})
    assert out.read_bytes() == padding + vin_to_bytes(NEW_VIN)


@pytest.mark.parametrize("lang", ["en", "uk"])
@pytest.mark.parametrize(
    ("old", "new", "fields"),
    [
        ("W" + "0" * 16, NEW_VIN, "original"),
        (OLD_VIN, "W" + "0" * 16, "replacement"),
        ("W" + "0" * 16, "0" * 16 + "1", "both"),
    ],
)
def test_unusual_vins_need_one_confirmation_per_edit(
    tab, choose_file, tmp_path, monkeypatch, lang, old, new, fields
):
    tab.update_language(lang)
    original = (vin_to_bytes(old) * 2 + vin_to_bytes(new)).ljust(256 * 1024, b"\xff")
    path = save(tmp_path, "full.bin", original)
    buttons = QMessageBox.StandardButton
    replies = iter([buttons.No, buttons.Yes, buttons.No])
    prompts = []

    def answer(box):
        default = box.standardButton(box.defaultButton())
        prompts.append((box.text(), box.standardButtons(), default))
        return next(replies)

    monkeypatch.setattr(QMessageBox, "exec", answer)
    run(tab, choose_file, path, old, new)
    assert list(tmp_path.iterdir()) == [path]
    assert tab.status.text() == tab.t["cancelled"]
    tab.btn_process.click()
    [out] = new_files(tmp_path, {path})
    assert out.read_bytes() == vin_to_bytes(new) * 2 + original[26:]
    tab.btn_process.click()
    assert tab.status.text() == tab.t["cancelled"]
    assert new_files(tmp_path, {path, out}) == []
    assert path.read_bytes() == original
    message = tab.t[f"confirm_vin_{fields}"].format(2)
    expected = (message, buttons.Yes | buttons.No, buttons.No)
    assert prompts == [expected] * 3


def test_no_warning_when_unusual_vin_is_absent(tab, choose_file, dump, monkeypatch):
    monkeypatch.setattr(tab, "confirm_vin", pytest.fail)
    run(tab, choose_file, dump, "W" + "0" * 16, NEW_VIN)
    assert tab.status.text() == en.REPLACER["no_matches"]


def test_full_file_search_needs_no_version_marker(tab, choose_file, tmp_path):
    data = bytearray(firmware("MS42", version="999999"))
    data[-13:] = vin_to_bytes(OLD_VIN)
    path = save(tmp_path, "unknown.bin", data)
    run(tab, choose_file, path, OLD_VIN, NEW_VIN)
    [out] = new_files(tmp_path, {path})
    data[-13:] = vin_to_bytes(NEW_VIN)
    assert out.read_bytes() == data


@pytest.mark.parametrize(
    ("old", "new", "error"),
    [
        (OLD_VIN[:-1], NEW_VIN, "error_original_length"),
        (OLD_VIN, NEW_VIN + "7", "error_replace_length"),
        (OLD_VIN, "0" * 17, "error_blank_vin"),
        ("", NEW_VIN, "error_required"),
    ],
)
def test_writes_nothing_for_a_bad_vin(
    tab, choose_file, dump, tmp_path, old, new, error
):
    before = set(tmp_path.iterdir())
    run(tab, choose_file, dump, old, new)
    assert new_files(tmp_path, before) == []
    assert tab.status.text() == en.REPLACER[error]
