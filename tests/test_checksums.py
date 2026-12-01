from pathlib import Path

import pytest

from mscoder.tabs.copier import DME_CONFIGS, IsnCopierTab
from mscoder.tabs.replacer import VinReplacerTab
from mscoder.translations import en
from mscoder.utils.checksums import (
    ChecksumError,
    correct_checksums,
    crc16,
    wrong_checksums,
)
from mscoder.utils.vin_codec import vin_to_bytes, vin_to_str
from tests.helpers import (
    CRC_TABLES,
    ISN,
    VERSIONS,
    WORD_SUM_TABLES,
    changed_offsets,
    copy,
    firmware,
    new_files,
    pick,
    save,
    stored_sum_offsets,
    u32,
    with_isn,
)

T = en.ISN_COPIER
C = en.CHECKSUMS
# The stock files store a 13-byte VIN just after the boot checksum.
VIN_ADDRESSES = {"MS42": 0x3C4A, "MS43": 0x3C40}
VIN_LENGTH = 13
NEW_VIN = "WBAGN63452D123456"
CHECKSUM_VERSIONS = [*VERSIONS.items(), ("MS43", "43X001")]


def test_crc16_is_crc16_arc():
    assert crc16(b"123456789", 0) == 0xBB3D  # the published check value
    assert crc16(b"", 0x1234) == 0x1234


def stored_sums(dme: str, data: bytes) -> bytes:
    return bytes(data[offset] for offset in sorted(stored_sum_offsets(dme)))


@pytest.mark.parametrize(("dme", "version"), CHECKSUM_VERSIONS)
def test_sets_every_sum_and_nothing_else(dme, version):
    data = bytearray(firmware(dme, version=version))
    good = bytes(data)
    for offset in stored_sum_offsets(dme):
        data[offset] ^= 0xFF
    assert wrong_checksums(data, version)

    assert correct_checksums(data)
    assert bytes(data) == good
    assert wrong_checksums(data, version) == []


@pytest.mark.parametrize(
    ("dme", "last", "seed", "expected"),
    [("MS42", 0x3C23, 0x2D2D, 0x29FE), ("MS43", 0x308D, 0x1234, 0x2780)],
)
def test_boot_crc_matches_ms4x_flasher(dme, last, seed, expected):
    # MS4X Flasher produced these CRCs for the test boot sectors.
    data = bytearray(firmware(dme))
    data[:0x10000] = b"\xff" * 0x10000
    for offset in (0, 4, 8, 12):
        data[offset : offset + 4] = b"\xfa\0\0\0"
    data[0x3C24:0x3C30] = b"\0\0\x01\0" + u32(0) + u32(last)
    data[0x3FE6:0x3FE8] = seed.to_bytes(2, "little")
    before = bytes(data)

    assert correct_checksums(data)
    assert data[0x3C24:0x3C26] == expected.to_bytes(2, "little")
    assert changed_offsets(before, data) == {0x3C24, 0x3C25}


@pytest.mark.parametrize("dme", ["MS42", "MS43"])
def test_refuses_a_boot_crc_range_in_the_program_region(dme):
    data = bytearray(firmware(dme))
    data[0x3C28:0x3C30] = u32(0x11000) + u32(0x11001)
    with pytest.raises(ChecksumError, match="the boot CRC range must stay below"):
        correct_checksums(data)


@pytest.mark.parametrize("dme", ["MS42", "MS43"])
def test_a_changed_byte_in_a_block_breaks_its_sum(dme):
    data = bytearray(firmware(dme))
    calibration = CRC_TABLES[dme]["calibration"]
    start, _ = calibration.blocks[0]
    data[start + 5] ^= 0xFF
    assert calibration.offset in wrong_checksums(data, VERSIONS[dme])


def test_ms43_32bit_sums_go_before_the_crc_that_covers_them():
    # The calibration CRC covers the sum at 0x72FFC.
    data = bytearray(firmware("MS43"))
    data[0x712C6] ^= 0xFF
    assert wrong_checksums(data, "430069") == [0x72FFC, 0x73FE0]
    assert correct_checksums(data)
    assert wrong_checksums(data, "430069") == []


@pytest.mark.parametrize("version", ["0110C7", "999999"])
def test_leaves_an_unknown_version_alone(version):
    data = bytearray(firmware("MS42", version=version))
    before = bytes(data)
    assert correct_checksums(data) is False
    assert bytes(data) == before


def firmware_with_bad_crc(dme: str, problem: str) -> bytearray:
    data = bytearray(firmware(dme))
    descriptor = CRC_TABLES[dme]["calibration"].offset
    block = descriptor + 4
    if problem == "no blocks":
        data[descriptor + 2] = 0
    elif problem == "outside the file":
        data[block : block + 4] = u32(0x200000)
    elif problem == "system page":
        data[block : block + 4] = u32(0xC000)
    elif problem == "ends early":
        data[block : block + 8] = u32(0x48100) + u32(0x48000)
    elif problem == "covers itself":
        data[block : block + 8] = u32(descriptor - 0x10) + u32(descriptor + 0x10)
    return data


@pytest.mark.parametrize("dme", ["MS42", "MS43"])
@pytest.mark.parametrize(
    "problem",
    ["no blocks", "outside the file", "system page", "ends early", "covers itself"],
)
def test_refuses_tables_that_make_no_sense(dme, problem):
    with pytest.raises(ChecksumError):
        correct_checksums(firmware_with_bad_crc(dme, problem))


@pytest.mark.parametrize("range_at", [0x73FE4, 0x6FDBE])
def test_refuses_checksum_ranges_that_cross_the_system_page(range_at):
    data = bytearray(firmware("MS43"))
    data[range_at : range_at + 8] = u32(0xBFFE) + u32(0x10002)
    with pytest.raises(ChecksumError, match="includes the C167 system page"):
        correct_checksums(data)


def test_ms42_does_not_see_the_flash_twice():
    # MS43 maps the same flash at 0x80000 as well as 0x00000.
    data = bytearray(firmware("MS42"))
    data[0x4FEE4:0x4FEE8] = u32(0x80000 + 0x48000)
    with pytest.raises(ChecksumError):
        correct_checksums(data)
    data = bytearray(firmware("MS43"))
    data[0x73FE4:0x73FE8] = u32(0x80000 + 0x70000)
    assert correct_checksums(data)


def test_refuses_a_file_of_the_wrong_size():
    with pytest.raises(ChecksumError):
        correct_checksums(bytearray(firmware("MS43"))[:-1])


@pytest.mark.parametrize("dme", ["MS42", "MS43"])
@pytest.mark.parametrize("area", ["ISN", "VIN"])
def test_isn_and_vin_areas_are_outside_every_checksum(dme, area):
    config = DME_CONFIGS[dme]
    if area == "ISN":
        start = config["isn_address"]
        end = start + config["immo_padding_size"]
    else:
        start = VIN_ADDRESSES[dme]
        end = start + VIN_LENGTH
    ranges = [
        (first, last + 1)
        for table in CRC_TABLES[dme].values()
        for first, last in table.blocks
    ]
    ranges.extend(
        span for table in WORD_SUM_TABLES.get(dme, ()) for span in table.ranges
    )
    assert all(end <= first or stop <= start for first, stop in ranges)


@pytest.fixture
def tab(make_widget) -> IsnCopierTab:
    return make_widget(IsnCopierTab)


def run_copier(tab, choose_file, directory: Path, dme, source, target, box=None):
    """Copy the ISN from source to target, with the bypass or revert box ticked."""
    tab.dme_selector.setCurrentText(dme)
    pick(
        tab,
        choose_file,
        source=save(directory, "source.bin", source),
        target=save(directory, "target.bin", target),
    )
    if box:
        getattr(tab, f"immobiliser_{box}_checkbox").setChecked(True)
    return copy(tab, directory)


@pytest.mark.parametrize("dme", ["MS42", "MS43"])
@pytest.mark.parametrize("box", ["bypass", "revert"])
def test_copier_says_it_corrected_the_sums(tab, choose_file, tmp_path, dme, box):
    target = firmware(dme, patched=box == "revert")
    [out] = run_copier(
        tab, choose_file, tmp_path, dme, firmware(dme, isn=ISN), target, box
    )
    data = out.read_bytes()
    assert wrong_checksums(data, VERSIONS[dme]) == []
    assert stored_sums(dme, data) != stored_sums(dme, target)
    assert tab.status.text().endswith(C["corrected"])


def test_copier_asks_for_ms4x_flasher_on_0110c7(tab, choose_file, tmp_path):
    target = firmware("MS42", version="0110C7")
    [out] = run_copier(
        tab, choose_file, tmp_path, "MS42", firmware("MS42", isn=ISN), target, "bypass"
    )
    assert tab.status.text().endswith(C["manual"])
    assert stored_sums("MS42", out.read_bytes()) == stored_sums("MS42", target)


@pytest.mark.parametrize(("dme", "version"), CHECKSUM_VERSIONS)
def test_plain_isn_copy_corrects_an_old_sum(tab, choose_file, tmp_path, dme, version):
    # Start with a target that already has a bad program CRC.
    target = bytearray(firmware(dme, version=version))
    target[0x10000] ^= 0xFF
    [out] = run_copier(
        tab, choose_file, tmp_path, dme, firmware(dme, isn=ISN), bytes(target)
    )
    data = out.read_bytes()
    assert wrong_checksums(data, version) == []
    # The copy may change the ISN area and the stored checksums.
    config = DME_CONFIGS[dme]
    isn_area = range(
        config["isn_address"], config["isn_address"] + config["immo_padding_size"]
    )
    assert changed_offsets(bytes(target), data) <= set(isn_area) | stored_sum_offsets(
        dme
    )
    assert tab.status.text().endswith(C["input_program_mismatch"])


def test_plain_isn_copy_leaves_an_unknown_version_alone(tab, choose_file, tmp_path):
    target = firmware("MS42", version="0110C7")
    [out] = run_copier(
        tab, choose_file, tmp_path, "MS42", firmware("MS42", isn=ISN), target
    )
    assert out.read_bytes() == with_isn("MS42", target, ISN)
    assert tab.status.text() == T["success"].format(ISN.hex().upper(), out.name)


@pytest.mark.parametrize("dme", ["MS42", "MS43"])
def test_copier_saves_nothing_when_the_tables_make_no_sense(
    tab, choose_file, tmp_path, dme
):
    target = bytes(firmware_with_bad_crc(dme, "outside the file"))
    assert (
        run_copier(
            tab, choose_file, tmp_path, dme, firmware(dme, isn=ISN), target, "bypass"
        )
        == []
    )
    assert tab.status.text().startswith("Error: MSCoder couldn't correct")


def run_replacer(tab, choose_file, directory: Path, data: bytes, at: int) -> list[Path]:
    """Change the VIN stored at this address to NEW_VIN."""
    path = save(directory, "dme.bin", data)
    choose_file(path)
    tab.btn_select_file.click()
    tab.original_vin_input.setText(vin_to_str(data[at : at + VIN_LENGTH]))
    tab.replace_vin_input.setText(NEW_VIN)
    before = set(directory.iterdir())
    tab.btn_process.click()
    return new_files(directory, before)


@pytest.mark.parametrize("dme", ["MS42", "MS43"])
def test_vin_change_saves_nothing_when_the_tables_make_no_sense(
    make_widget, choose_file, tmp_path, dme
):
    data = firmware_with_bad_crc(dme, "outside the file")
    at = VIN_ADDRESSES[dme]
    data[at : at + VIN_LENGTH] = vin_to_bytes("WBADT43452G112233")
    tab = make_widget(VinReplacerTab)
    assert run_replacer(tab, choose_file, tmp_path, bytes(data), at) == []
    assert tab.status.text().startswith("Error: MSCoder couldn't correct")


@pytest.mark.parametrize("seed_address", [0x7FFFF, 0xFFFFF, 0xBFFF])
def test_vin_change_saves_nothing_when_the_seed_crosses_a_boundary(
    make_widget, choose_file, tmp_path, seed_address
):
    data = bytearray(firmware("MS43"))
    data[0x6ED42:0x6ED46] = u32(seed_address)
    at = VIN_ADDRESSES["MS43"]
    data[at : at + VIN_LENGTH] = vin_to_bytes("WBADT43452G112233")
    tab = make_widget(VinReplacerTab)

    assert run_replacer(tab, choose_file, tmp_path, bytes(data), at) == []
    assert tab.status.text().startswith("Error: MSCoder couldn't correct")


@pytest.mark.parametrize(("dme", "version"), CHECKSUM_VERSIONS)
@pytest.mark.parametrize(
    ("region", "message"),
    [
        ("calibration", "corrected"),
        ("program", "input_program_mismatch"),
        ("boot", "corrected"),
    ],
)
def test_vin_change_corrects_an_old_sum(
    make_widget, choose_file, tmp_path, dme, version, region, message
):
    at = VIN_ADDRESSES[dme]
    expected = bytearray(firmware(dme, version=version))
    expected[at : at + VIN_LENGTH] = vin_to_bytes(NEW_VIN)
    original = bytearray(expected)
    original[at : at + VIN_LENGTH] = vin_to_bytes("WBADT43452G112233")
    checksum_at = CRC_TABLES[dme][region].offset
    original[checksum_at] ^= 0xFF

    tab = make_widget(VinReplacerTab)
    [out] = run_replacer(tab, choose_file, tmp_path, bytes(original), at)
    assert out.read_bytes() == bytes(expected)
    success = en.REPLACER["success"].format(1, out.name)
    assert tab.status.text() == f"{success} {C[message]}"
