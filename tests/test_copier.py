import pytest
from PySide6.QtWidgets import QMessageBox

from mscoder.tabs.copier import DME_CONFIGS, IsnCopierTab
from mscoder.translations import en
from mscoder.utils.checksums import wrong_checksums
from tests.helpers import (
    FIRMWARE_SIZE,
    ISN,
    VERSIONS,
    changed_offsets,
    copy,
    firmware,
    pick,
    save,
    stored_sum_offsets,
    with_isn,
)

DMES = ["MS42", "MS43"]
T = en.ISN_COPIER


@pytest.fixture
def tab(window) -> IsnCopierTab:
    return window.isn_copier_tab


@pytest.mark.parametrize("dme", DMES)
def test_reads_the_isn_from_the_source(tab, choose_file, tmp_path, dme):
    tab.dme_selector.setCurrentText(dme)
    pick(tab, choose_file, source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)))
    assert tab.isn_value_display.text() == "A1B2C3D4E5F6"
    assert tab.status.text() == T["source_selected"]


@pytest.mark.parametrize("dme", DMES)
def test_copies_the_isn_and_changes_nothing_else(tab, choose_file, tmp_path, dme):
    tab.dme_selector.setCurrentText(dme)
    source = save(tmp_path, "source.bin", firmware(dme, isn=ISN))
    target = save(tmp_path, "target.bin", firmware(dme))
    pick(tab, choose_file, source=source, target=target)

    [out] = copy(tab, tmp_path)
    assert out.name.startswith("target_") and out.suffix == ".bin"
    assert out.read_bytes() == with_isn(dme, firmware(dme), ISN)
    assert source.read_bytes() == firmware(dme, isn=ISN)
    assert target.read_bytes() == firmware(dme)
    success = T["success"].format("A1B2C3D4E5F6", out.name)
    assert tab.status.text() == f"{success} {en.CHECKSUMS['corrected']}"


@pytest.mark.parametrize("dme", DMES)
def test_leaves_an_existing_bypass_alone(tab, choose_file, tmp_path, dme):
    tab.dme_selector.setCurrentText(dme)
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=save(tmp_path, "target.bin", firmware(dme, patched=True)),
    )
    [out] = copy(tab, tmp_path)
    assert out.read_bytes() == with_isn(dme, firmware(dme, patched=True), ISN)


@pytest.mark.parametrize("dme", DMES)
def test_offers_the_bypass_for_a_supported_file(tab, choose_file, tmp_path, dme):
    tab.dme_selector.setCurrentText(dme)
    pick(tab, choose_file, target=save(tmp_path, "target.bin", firmware(dme)))
    assert tab.immobiliser_bypass_checkbox.isVisibleTo(tab)
    assert not tab.immobiliser_revert_checkbox.isVisibleTo(tab)


@pytest.mark.parametrize("dme", DMES)
def test_offers_to_revert_a_patched_file(tab, choose_file, tmp_path, dme):
    tab.dme_selector.setCurrentText(dme)
    pick(
        tab,
        choose_file,
        target=save(tmp_path, "target.bin", firmware(dme, patched=True)),
    )
    assert not tab.immobiliser_bypass_checkbox.isVisibleTo(tab)
    assert tab.immobiliser_revert_checkbox.isVisibleTo(tab)


@pytest.mark.parametrize("dme", DMES)
@pytest.mark.parametrize("problem", ["wrong version", "too small"])
def test_offers_no_bypass_for_an_unsupported_file(
    tab, choose_file, tmp_path, dme, problem
):
    tab.dme_selector.setCurrentText(dme)
    if problem == "wrong version":
        data = firmware(dme, version="999999")
    else:
        data = firmware(dme, size=DME_CONFIGS[dme]["min_firmware_size"] - 1)
    pick(tab, choose_file, target=save(tmp_path, "target.bin", data))
    assert not tab.immobiliser_bypass_checkbox.isVisibleTo(tab)
    assert not tab.immobiliser_revert_checkbox.isVisibleTo(tab)


@pytest.mark.parametrize("dme", DMES)
def test_bypass_writes_exactly_the_patches(tab, choose_file, tmp_path, dme):
    tab.dme_selector.setCurrentText(dme)
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=save(tmp_path, "target.bin", firmware(dme)),
    )
    tab.immobiliser_bypass_checkbox.setChecked(True)

    [out] = copy(tab, tmp_path)
    assert out.read_bytes() == with_isn(dme, firmware(dme, patched=True), ISN)
    assert not tab.immobiliser_bypass_checkbox.isChecked()


@pytest.mark.parametrize("dme", DMES)
def test_revert_puts_back_the_original_bytes(tab, choose_file, tmp_path, dme):
    tab.dme_selector.setCurrentText(dme)
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=save(tmp_path, "target.bin", firmware(dme, patched=True)),
    )
    tab.immobiliser_revert_checkbox.setChecked(True)

    [out] = copy(tab, tmp_path)
    assert out.read_bytes() == with_isn(dme, firmware(dme), ISN)


def test_needs_both_files(tab, choose_file, tmp_path):
    pick(
        tab, choose_file, source=save(tmp_path, "source.bin", firmware("MS43", isn=ISN))
    )
    assert copy(tab, tmp_path) == []
    assert tab.status.text() == T["error_required"]


@pytest.mark.parametrize("slot", ["source", "target"])
@pytest.mark.parametrize("size", [0x10000, FIRMWARE_SIZE + 1])
def test_rejects_files_that_are_not_full_images(tab, choose_file, tmp_path, slot, size):
    tab.dme_selector.setCurrentText("MS43")
    full_image = firmware("MS43", isn=ISN)
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", full_image),
        target=save(tmp_path, "target.bin", full_image),
    )
    wrong_size = full_image[-size:] if size < FIRMWARE_SIZE else full_image + b"\0"
    bad_file = save(tmp_path, "wrong-size.bin", wrong_size)
    pick(tab, choose_file, **{slot: bad_file})
    error = T["error_image_size"].format(size)

    assert tab.status.text() == error
    assert tab.status.property("kind") == "error"
    if slot == "source":
        assert tab.isn_value_display.text() == ""
    assert copy(tab, tmp_path) == []
    assert tab.status.text() == error


def test_selecting_a_valid_target_keeps_the_source_error(tab, choose_file, tmp_path):
    tab.dme_selector.setCurrentText("MS43")
    source = save(tmp_path, "source.bin", firmware("MS42"))
    target = save(tmp_path, "target.bin", firmware("MS43"))
    pick(tab, choose_file, source=source)
    error = T["error_source_dme"].format("MS42", "MS43")
    assert tab.status.text() == error

    pick(tab, choose_file, target=target)

    assert tab.status.text() == error
    assert tab.isn_value_display.text() == ""


def test_refuses_source_truncated_after_selection(tab, choose_file, tmp_path):
    tab.dme_selector.setCurrentText("MS43")
    full_image = firmware("MS43", isn=ISN)
    source = save(tmp_path, "source.bin", full_image)
    pick(
        tab, choose_file, source=source, target=save(tmp_path, "target.bin", full_image)
    )
    source.write_bytes(full_image[-0x10000:])

    assert copy(tab, tmp_path) == []
    assert tab.status.text() == T["error_image_size"].format(0x10000)
    assert tab.isn_value_display.text() == ""


@pytest.mark.parametrize("slot", ["source", "target"])
def test_unknown_family_needs_confirmation_each_time(
    tab, choose_file, tmp_path, monkeypatch, slot
):
    files = {
        "source": save(tmp_path, "source.bin", firmware("MS43", isn=ISN)),
        "target": save(tmp_path, "target.bin", firmware("MS43")),
    }
    pick(tab, choose_file, **files)
    files[slot].write_bytes(firmware("MS43", version="999999", isn=ISN))
    buttons = QMessageBox.StandardButton
    replies = iter([buttons.No, buttons.Yes, buttons.No])
    prompts = []

    def answer(box):
        prompts.append((box.text(), box.standardButton(box.defaultButton())))
        return next(replies)

    monkeypatch.setattr(QMessageBox, "exec", answer)
    assert copy(tab, tmp_path) == []
    assert tab.isn_value_display.text() == ""
    [out] = copy(tab, tmp_path)
    assert out.read_bytes() == with_isn("MS43", files["target"].read_bytes(), ISN)
    assert tab.isn_value_display.text() == ISN.hex().upper()
    assert copy(tab, tmp_path) == []
    assert prompts == [(T[f"confirm_{slot}"].format("MS43"), buttons.No)] * 3


# A typo here would write the wrong bytes into a DME, and the tests above build their
# files from the same table, so pin it. Only change both together, and on purpose.
PINNED = {
    "MS42": (
        0x3EDE,
        66,
        0x481A5,
        0x48042,
        ("0110C6", "0110C7"),
        [
            (0x283BA, "8890 8860 8A0E 02F0 EA00", "DA07 C859 FE0E 2E0F DB00"),
            (0x481A4, "02", "00"),
            (0x29E8A, "C2FE E901", "C2FE A401"),
        ],
    ),
    "MS43": (
        0x3ED4,
        76,
        0x70A6F,
        0x70042,
        ("430069",),
        [
            (0x2E2F0, "C2FE B90A", "C2FE 6E0A"),
            (0x600D8, "DA0A 6CDD", "DA0D F83B"),
            (0x53BF8, "0000 FFFF FFFF FFFF", "DA0A E4FC 0E1A DB00"),
            (0x70A6E, "02", "00"),
        ],
    ),
}


@pytest.mark.parametrize("dme", DMES)
def test_dme_tables_are_unchanged(dme):
    config = DME_CONFIGS[dme]
    isn, padding, min_size, offset, version, patches = PINNED[dme]
    assert config["isn_address"] == isn
    assert config["immo_padding_size"] == padding
    assert config["min_firmware_size"] == min_size
    assert config["version_check_offset"] == offset
    assert config["version_check_values"] == version
    assert [
        (p["address"], p["original"].hex().upper(), p["patched"].hex().upper())
        for p in config["immobiliser_patches"]
    ] == [(a, o.replace(" ", ""), n.replace(" ", "")) for a, o, n in patches]


@pytest.mark.parametrize("dme", DMES)
def test_patches_fit_the_file_and_do_not_overlap(dme):
    config = DME_CONFIGS[dme]
    areas = [(config["isn_address"], config["immo_padding_size"])]
    areas.append((config["version_check_offset"], 6))
    for patch in config["immobiliser_patches"]:
        assert len(patch["original"]) == len(patch["patched"])
        assert patch["address"] + len(patch["patched"]) <= config["min_firmware_size"]
        areas.append((patch["address"], len(patch["patched"])))
    areas.sort()
    for (start, size), (next_start, _) in zip(areas, areas[1:], strict=False):
        assert start + size <= next_start


@pytest.mark.parametrize("dme", DMES)
def test_a_hidden_bypass_box_is_not_applied(tab, choose_file, tmp_path, dme):
    # tick the bypass for a supported file, then switch to one that isn't supported
    tab.dme_selector.setCurrentText(dme)
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=save(tmp_path, "supported.bin", firmware(dme)),
    )
    tab.immobiliser_bypass_checkbox.setChecked(True)
    other = firmware(dme, version="0110C5" if dme == "MS42" else "430056")
    pick(tab, choose_file, target=save(tmp_path, "other.bin", other))
    assert not tab.immobiliser_bypass_checkbox.isVisibleTo(tab)

    [out] = copy(tab, tmp_path)
    assert sorted(changed_offsets(with_isn(dme, other, ISN), out.read_bytes())) == []


def test_switching_the_dme_type_checks_the_files_again(tab, choose_file, tmp_path):
    # MS43 files with the bypass ticked, then the type is switched to MS42
    tab.dme_selector.setCurrentText("MS43")
    source_data = firmware("MS43", isn=ISN)
    target_data = firmware("MS43")
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", source_data),
        target=save(tmp_path, "target.bin", target_data),
    )
    tab.immobiliser_bypass_checkbox.setChecked(True)
    tab.dme_selector.setCurrentText("MS42")

    assert not tab.immobiliser_bypass_checkbox.isVisibleTo(tab)
    assert not tab.immobiliser_bypass_checkbox.isChecked()
    assert tab.isn_value_display.text() == ""
    assert tab.status.text() == T["error_target_dme"].format("MS43", "MS42")
    assert copy(tab, tmp_path) == []
    assert tab.status.text() == T["error_source_dme"].format("MS43", "MS42")

    tab.dme_selector.setCurrentText("MS43")
    assert tab.isn_value_display.text() == ISN.hex().upper()
    [out] = copy(tab, tmp_path)
    assert out.read_bytes() == with_isn("MS43", target_data, ISN)


@pytest.mark.parametrize(
    ("slot", "selected", "detected", "version"),
    [
        ("source", "MS42", "MS43", "430056"),
        ("target", "MS42", "MS43", "43X001"),
        ("source", "MS43", "MS42", "0110C7"),
        ("target", "MS43", "MS42", "0110C6"),
    ],
)
def test_rejects_an_image_from_the_other_dme(
    tab, choose_file, tmp_path, slot, selected, detected, version
):
    tab.dme_selector.setCurrentText(selected)
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(selected, isn=ISN)),
        target=save(tmp_path, "target.bin", firmware(selected)),
    )
    wrong_file = save(tmp_path, "other.bin", firmware(detected, version=version))
    pick(tab, choose_file, **{slot: wrong_file})

    error = T[f"error_{slot}_dme"].format(detected, selected)
    assert tab.status.text() == error
    assert copy(tab, tmp_path) == []
    assert tab.status.text() == error


@pytest.mark.parametrize("slot", ["source", "target"])
def test_rechecks_dme_type_after_a_file_is_replaced(tab, choose_file, tmp_path, slot):
    tab.dme_selector.setCurrentText("MS43")
    files = {
        "source": save(tmp_path, "source.bin", firmware("MS43", isn=ISN)),
        "target": save(tmp_path, "target.bin", firmware("MS43")),
    }
    pick(tab, choose_file, **files)
    files[slot].write_bytes(firmware("MS42"))

    assert copy(tab, tmp_path) == []
    assert tab.status.text() == T[f"error_{slot}_dme"].format("MS42", "MS43")


@pytest.mark.parametrize("dme", DMES)
@pytest.mark.parametrize("problem", ["too small", "wrong version"])
def test_bypass_is_checked_again_when_copying(tab, choose_file, tmp_path, dme, problem):
    # the target changes on disk between choosing it and copying
    tab.dme_selector.setCurrentText(dme)
    target = save(tmp_path, "target.bin", firmware(dme))
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=target,
    )
    tab.immobiliser_bypass_checkbox.setChecked(True)
    if problem == "too small":
        target.write_bytes(firmware(dme, size=0x10000))
        error = T["error_image_size"].format(0x10000)
    else:
        version = "0110C5" if dme == "MS42" else "430056"
        target.write_bytes(firmware(dme, version=version))
        error = T["error_bypass_unsupported"]

    assert copy(tab, tmp_path) == []
    assert tab.status.text() == error


def partly_patched(dme: str, done: set[int], **kwargs) -> bytes:
    """A file with only the patches at these indexes applied."""
    data = bytearray(firmware(dme, **kwargs))
    for i, patch in enumerate(DME_CONFIGS[dme]["immobiliser_patches"]):
        if i in done:
            data[patch["address"] : patch["address"] + len(patch["patched"])] = patch[
                "patched"
            ]
    return bytes(data)


def with_foreign_bytes(dme: str, index: int, data: bytes) -> bytes:
    """A file where something other than the bypass sits in one patch area."""
    patch = DME_CONFIGS[dme]["immobiliser_patches"][index]
    out = bytearray(data)
    size = len(patch["patched"])
    out[patch["address"] : patch["address"] + size] = bytes([0x5A] * size)
    return bytes(out)


def patch_indexes(dme: str) -> list[int]:
    return list(range(len(DME_CONFIGS[dme]["immobiliser_patches"])))


HALF_DONE = [
    (dme, i)
    for dme in DMES
    for i in range(len(DME_CONFIGS[dme]["immobiliser_patches"]))
]


@pytest.mark.parametrize(("dme", "missing"), HALF_DONE)
def test_finishes_a_half_done_bypass(tab, choose_file, tmp_path, dme, missing):
    # for example, the MS43 bypass from TunerPro without its separate DTC fix
    tab.dme_selector.setCurrentText(dme)
    done = set(patch_indexes(dme)) - {missing}
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=save(tmp_path, "target.bin", partly_patched(dme, done)),
    )
    assert tab.immobiliser_bypass_checkbox.isVisibleTo(tab)
    assert tab.immobiliser_bypass_checkbox.text() == T["immobiliser_finish"]
    assert not tab.immobiliser_revert_checkbox.isVisibleTo(tab)

    tab.immobiliser_bypass_checkbox.setChecked(True)
    [out] = copy(tab, tmp_path)
    assert out.read_bytes() == with_isn(dme, firmware(dme, patched=True), ISN)


@pytest.mark.parametrize("dme", DMES)
def test_a_clean_file_after_a_half_done_one_gets_the_plain_label(
    tab, choose_file, tmp_path, dme
):
    tab.dme_selector.setCurrentText(dme)
    pick(tab, choose_file, target=save(tmp_path, "half.bin", partly_patched(dme, {0})))
    pick(tab, choose_file, target=save(tmp_path, "clean.bin", firmware(dme)))
    assert tab.immobiliser_bypass_checkbox.text() == T["immobiliser_bypass"]


@pytest.mark.parametrize(("dme", "index"), HALF_DONE)
@pytest.mark.parametrize("patched", [False, True])
def test_offers_nothing_over_unexpected_bytes(
    tab, choose_file, tmp_path, dme, index, patched
):
    # another patch may already use the space where the bypass goes, so leave it alone
    tab.dme_selector.setCurrentText(dme)
    target_data = with_foreign_bytes(dme, index, firmware(dme, patched=patched))
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=save(tmp_path, "target.bin", target_data),
    )
    assert not tab.immobiliser_bypass_checkbox.isVisibleTo(tab)
    assert not tab.immobiliser_revert_checkbox.isVisibleTo(tab)
    address = DME_CONFIGS[dme]["immobiliser_patches"][index]["address"]
    assert tab.status.text().startswith("Warning:")
    assert tab.status.property("kind") == "warning"
    assert f"0x{address:05X}" in tab.status.text()

    # Copy the ISN and update the checksums for the bytes already in the file.
    [out] = copy(tab, tmp_path)
    data = out.read_bytes()
    expected = with_isn(dme, target_data, ISN)
    assert changed_offsets(expected, data) <= stored_sum_offsets(dme)
    assert wrong_checksums(data, VERSIONS[dme]) == []


@pytest.mark.parametrize("dme", DMES)
@pytest.mark.parametrize("revert", [False, True])
def test_bypass_refuses_unexpected_bytes_that_appear_before_copying(
    tab, choose_file, tmp_path, dme, revert
):
    tab.dme_selector.setCurrentText(dme)
    target = save(tmp_path, "target.bin", firmware(dme, patched=revert))
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=target,
    )
    box = tab.immobiliser_revert_checkbox if revert else tab.immobiliser_bypass_checkbox
    box.setChecked(True)
    target.write_bytes(with_foreign_bytes(dme, 0, firmware(dme, patched=revert)))

    assert copy(tab, tmp_path) == []
    assert tab.status.text() == T["error_bypass_unsupported"]


@pytest.mark.parametrize("dme", DMES)
def test_revert_refuses_a_file_that_became_half_done(tab, choose_file, tmp_path, dme):
    tab.dme_selector.setCurrentText(dme)
    target = save(tmp_path, "target.bin", firmware(dme, patched=True))
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware(dme, isn=ISN)),
        target=target,
    )
    tab.immobiliser_revert_checkbox.setChecked(True)
    target.write_bytes(partly_patched(dme, {0}))

    assert copy(tab, tmp_path) == []
    assert tab.status.text() == T["error_bypass_unsupported"]


@pytest.mark.parametrize("version", ["0110C6", "0110C7"])
def test_ms42_bypass_takes_both_versions_from_the_patchlist(
    tab, choose_file, tmp_path, version
):
    tab.dme_selector.setCurrentText("MS42")
    target_data = firmware("MS42", version=version)
    pick(
        tab,
        choose_file,
        source=save(tmp_path, "source.bin", firmware("MS42", isn=ISN)),
        target=save(tmp_path, "target.bin", target_data),
    )
    assert tab.immobiliser_bypass_checkbox.isVisibleTo(tab)
    tab.immobiliser_bypass_checkbox.setChecked(True)

    [out] = copy(tab, tmp_path)
    patched = firmware("MS42", version=version, patched=True)
    assert out.read_bytes() == with_isn("MS42", patched, ISN)


def test_switching_the_dme_type_shows_the_warning(tab, choose_file, tmp_path):
    tab.dme_selector.setCurrentText("MS42")
    pick(
        tab,
        choose_file,
        target=save(
            tmp_path, "target.bin", with_foreign_bytes("MS43", 1, firmware("MS43"))
        ),
    )
    tab.dme_selector.setCurrentText("MS43")
    assert "0x600D8" in tab.status.text()
