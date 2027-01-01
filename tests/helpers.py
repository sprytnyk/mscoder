import tracemalloc
from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from mscoder.tabs.copier import DME_CONFIGS, IsnCopierTab
from mscoder.utils.checksums import correct_checksums

FIRMWARE_SIZE = 512 * 1024
ISN = bytes.fromhex("A1B2C3D4E5F6")
# Default firmware versions for the test images.
VERSIONS = {"MS42": "0110C6", "MS43": "430069"}


class CrcTable(NamedTuple):
    offset: int
    blocks: tuple[tuple[int, int], ...]
    seed_pointer_offset: int = 0
    seed_address: int | None = None


class WordSumTable(NamedTuple):
    offset: int
    ranges_offset: int
    ranges: tuple[tuple[int, int], ...]


# Addresses from the stock files. CRC blocks include their last byte.
CRC_TABLES = {
    "MS42": {
        "boot": CrcTable(offset=0x3C24, blocks=((0, 0x3C23),)),
        "calibration": CrcTable(offset=0x4FEE0, blocks=((0x48000, 0x4F843),)),
        "program": CrcTable(
            offset=0x50306, blocks=((0x10000, 0x3FFFF), (0x50342, 0x5FFFF))
        ),
    },
    "MS43": {
        "boot": CrcTable(offset=0x3C24, blocks=((0, 0x308D),)),
        "calibration": CrcTable(
            offset=0x73FE0,
            blocks=((0x70000, 0x72FFF), (0x74000, 0x7EE17)),
            seed_pointer_offset=0x6ED5A,
            seed_address=0x70000,
        ),
        "program": CrcTable(
            offset=0x6FDE0,
            blocks=((0x10000, 0x6EFFF),),
            seed_pointer_offset=0x6ED42,
            seed_address=0x6FFB2,
        ),
    },
}
WORD_SUM_TABLES = {
    "MS43": (
        WordSumTable(
            offset=0x6FDAE,
            ranges_offset=0x6FDBE,
            ranges=((0x50000, 0x53BF8), (0x6E876, 0x6E878)),
        ),
        WordSumTable(
            offset=0x72FFC,
            ranges_offset=0x6FDCE,
            ranges=((0x712C6, 0x71316), (0x7EB94, 0x7EE16)),
        ),
    ),
}


def stored_sum_offsets(dme: str) -> set[int]:
    """Return the offsets of the checksum bytes in a test image."""
    return {
        offset
        for table in CRC_TABLES[dme].values()
        for offset in range(table.offset, table.offset + 2)
    } | {
        offset
        for table in WORD_SUM_TABLES.get(dme, ())
        for offset in range(table.offset, table.offset + 4)
    }


def u32(value: int) -> bytes:
    return value.to_bytes(4, "little")


def add_checksum_tables(dme: str, data: bytearray) -> None:
    for table in CRC_TABLES[dme].values():
        if table.seed_address is not None:
            offset = table.seed_pointer_offset
            data[offset : offset + 4] = u32(table.seed_address)
        offset = table.offset + 2
        data[offset : offset + 2] = bytes([len(table.blocks), 0])
        for index, (start, end) in enumerate(table.blocks):
            offset = table.offset + 4 + 8 * index
            data[offset : offset + 8] = u32(start) + u32(end)
    for table in WORD_SUM_TABLES.get(dme, ()):
        offset = table.ranges_offset
        data[offset : offset + 16] = b"".join(
            u32(start) + u32(end) for start, end in table.ranges
        )


@lru_cache(maxsize=32)
def firmware(
    dme: str,
    *,
    isn: bytes = bytes(6),
    version: str | None = None,
    patched: bool = False,
    size: int = FIRMWARE_SIZE,
) -> bytes:
    """Build a test image with an ISN, a version string and bypass patch bytes.

    Write valid checksums for the firmware versions MSCoder supports.
    """
    config = DME_CONFIGS[dme]
    data = bytearray((i * 7 + 3) % 251 for i in range(FIRMWARE_SIZE))
    data[config["isn_address"] : config["isn_address"] + 6] = isn
    offset = config["version_check_offset"]
    data[offset : offset + 6] = (version or config["version_check_values"][0]).encode()
    for patch in config["immobiliser_patches"]:
        new = patch["patched" if patched else "original"]
        data[patch["address"] : patch["address"] + len(new)] = new
    add_checksum_tables(dme, data)
    correct_checksums(data)
    return bytes(data[:size])


def with_isn(dme: str, data: bytes, isn: bytes) -> bytes:
    """What a target looks like after the copy: the ISN, then 0xFF padding."""
    config = DME_CONFIGS[dme]
    start, size = config["isn_address"], config["immo_padding_size"]
    out = bytearray(data)
    out[start : start + size] = isn + b"\xff" * (size - len(isn))
    return bytes(out)


@contextmanager
def assert_peak_below(limit: int) -> Iterator[None]:
    tracemalloc.start()
    try:
        yield
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < limit, f"Peak allocation was {peak} bytes, expected under {limit}"


def changed_offsets(old: bytes, new: bytes) -> set[int]:
    assert len(old) == len(new)
    return {i for i, (a, b) in enumerate(zip(old, new, strict=True)) if a != b}


def new_files(directory: Path, before: set[Path]) -> list[Path]:
    return sorted(set(directory.iterdir()) - before)


def save(directory: Path, name: str, data: bytes) -> Path:
    path = directory / name
    path.write_bytes(data)
    return path


def pick(
    tab: IsnCopierTab,
    choose_file,
    *,
    source: Path | None = None,
    target: Path | None = None,
) -> None:
    if source:
        choose_file(source)
        tab.btn_select_source.click()
    if target:
        choose_file(target)
        tab.btn_select_target.click()


def copy(tab: IsnCopierTab, directory: Path) -> list[Path]:
    before = set(directory.iterdir())
    tab.btn_process.click()
    return new_files(directory, before)
