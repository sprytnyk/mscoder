from pathlib import Path

import pytest

from mscoder import repository
from mscoder.__main__ import MSCoder
from mscoder.services.checksum import ChecksumService, SourceChanged
from mscoder.services.copier import Change, CopierService
from mscoder.services.vin import (
    InvalidVinLength,
    UnconfirmedVin,
    VinService,
    looks_like_bmw_vin,
)
from mscoder.translations import en
from mscoder.utils import vin_to_bytes
from mscoder.utils.checksums import (
    FLASH_SIZE,
    ChecksumStatus,
    ImageSizeError,
    check_size,
)
from mscoder.utils.dme import Dme, WrongDme
from tests.helpers import CRC_TABLES, ISN, firmware, pick, with_isn

OLD = "WBADT43452G112233"
NEW = "WBAGN63452D123456"


class MemoryRepository:
    def __init__(self, inputs: dict[Path, bytes]):
        self.inputs = inputs
        self.outputs: list[tuple[Path, bytes]] = []
        self.writable = True

    def read_image(self, path: Path, *, allowed_sizes: tuple[int, ...]) -> bytes:
        try:
            data = self.inputs[path]
        except KeyError as error:
            raise FileNotFoundError(path) from error
        check_size(len(data), allowed_sizes)
        return data

    def save_copy(self, path: Path, data: bytes | bytearray) -> Path:
        if not self.writable:
            raise PermissionError("read only")
        self.outputs.append((path, bytes(data)))
        return path.with_stem(f"{path.stem}_copy")


@pytest.mark.parametrize(
    ("initial_size", "new_size"),
    [(FLASH_SIZE // 2, FLASH_SIZE), (FLASH_SIZE, FLASH_SIZE // 2)],
)
def test_vin_read_rejects_resize_between_two_valid_sizes(
    tmp_path, monkeypatch, initial_size, new_size
):
    path = tmp_path / "image.bin"
    path.write_bytes(bytes(initial_size))
    original_stat = path.stat()
    path.write_bytes(bytes(new_size))
    monkeypatch.setattr(repository, "fstat", lambda fd: original_stat)
    service = VinService(repository.FileRepository())
    with pytest.raises(ImageSizeError):
        service.read_image(path)


def test_vin_edits_are_non_overlapping_and_leave_the_input_alone():
    path = Path("test.bin")
    padding = b"\xff" * (256 * 1024 - 26)
    data = vin_to_bytes(OLD) * 2 + padding
    files = MemoryRepository({path: data})
    service = VinService(files)
    result = service.replace(path, OLD.lower(), NEW)
    assert result.occurrences == 2
    assert result.output.checksums is ChecksumStatus.UNSUPPORTED
    assert files.inputs[path] == data
    assert files.outputs == [(path, vin_to_bytes(NEW) * 2 + padding)]
    assert service.replace(path, NEW, OLD) is None
    assert len(files.outputs) == 1


def test_validation_precedes_reads_and_checks_both_lengths_before_encoding():
    service = VinService(MemoryRepository({}))
    with pytest.raises(InvalidVinLength) as error:
        service.replace(Path("unused.bin"), "!" * 17, "short")
    assert error.value.field == "replace"


@pytest.mark.parametrize("vin", [OLD.lower(), "4USCK53412LG12345", "WBAAA00000A123456"])
def test_usual_bmw_vin_formats(vin):
    assert looks_like_bmw_vin(vin)


@pytest.mark.parametrize(
    "vin",
    ["W" + "0" * 16, "0" * 16 + "1", "WBAIO43452G112233", "WBADT43452G11223A"],
)
def test_unusual_vin_in_either_field_is_refused_by_default(vin):
    path = Path("test.bin")
    for old, new in [(vin, NEW), (OLD, vin)]:
        files = MemoryRepository({path: vin_to_bytes(old).ljust(256 * 1024, b"\xff")})
        with pytest.raises(UnconfirmedVin):
            VinService(files).replace(path, old, new)
        assert not files.outputs


def test_conflicting_families_cannot_be_overridden():
    source = Path("source.bin")
    target = Path("target.bin")
    data = bytearray(firmware("MS43"))
    data[0x48042:0x48048] = b"0110C6"
    files = MemoryRepository({source: firmware("MS43"), target: bytes(data)})
    with pytest.raises(WrongDme):
        CopierService(files).copy(
            source, target, Dme("MS43"), Change.KEEP, confirm=lambda role: True
        )
    assert not files.outputs


def test_unknown_target_is_refused_by_default_and_cannot_take_a_patch():
    source = Path("source.bin")
    target = Path("target.bin")
    files = MemoryRepository(
        {source: firmware("MS43"), target: firmware("MS43", version="999999")}
    )
    service = CopierService(files)
    with pytest.raises(WrongDme):
        service.copy(source, target, Dme("MS43"), Change.KEEP)
    with pytest.raises(WrongDme):
        service.copy(source, target, Dme("MS43"), Change.APPLY, confirm=pytest.fail)
    assert not files.outputs


def test_preview_rejects_different_bytes_of_the_same_length():
    path = Path("test.bin")
    data = bytearray(firmware("MS42"))
    data[CRC_TABLES["MS42"]["boot"].offset] ^= 1
    files = MemoryRepository({path: bytes(data)})
    service = ChecksumService(files)
    preview = service.preview(path)
    assert preview.changed
    assert preview.corrected == firmware("MS42")
    assert [row.name for row in preview.rows()] == [
        "boot",
        "program_crc",
        "calibration_crc",
    ]
    data[1] ^= 1
    files.inputs[path] = bytes(data)
    with pytest.raises(SourceChanged):
        service.save(preview)
    assert not files.outputs


def test_window_uses_one_repository_and_can_retry_a_failed_save(
    make_widget, choose_file
):
    vin = Path("vin.bin")
    source = Path("source.bin")
    target = Path("target.bin")
    broken = Path("broken.bin")
    data = bytearray(firmware("MS43"))
    data[CRC_TABLES["MS43"]["boot"].offset] ^= 1
    padding = b"\xff" * (256 * 1024 - 13)
    files = MemoryRepository(
        {
            vin: vin_to_bytes(OLD) + padding,
            source: firmware("MS43", isn=ISN),
            target: firmware("MS43"),
            broken: bytes(data),
        }
    )
    window = make_widget(lambda: MSCoder(repository=files))
    replacer = window.replacer_tab
    choose_file(vin)
    replacer.btn_select_file.click()
    replacer.original_vin_input.setText(OLD)
    replacer.replace_vin_input.setText(NEW)
    replacer.btn_process.click()
    assert files.outputs == [(vin, vin_to_bytes(NEW) + padding)]

    copier = window.isn_copier_tab
    pick(copier, choose_file, source=source, target=target)
    copier.btn_process.click()
    assert files.outputs[1] == (target, with_isn("MS43", files.inputs[target], ISN))

    checksum = window.checksum_tab
    choose_file(broken)
    checksum.btn_select_file.click()
    files.writable = False
    checksum.btn_process.click()
    assert checksum.status.text() == en.CHECKSUM_TAB["error"].format("read only")
    assert checksum.btn_process.isEnabled()
    assert len(files.outputs) == 2
    files.writable = True
    checksum.btn_process.click()
    assert not checksum.btn_process.isEnabled()
    assert files.outputs[2] == (broken, firmware("MS43"))
    assert len(files.outputs) == 3
