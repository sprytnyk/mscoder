"""Checksum correction for MS42 0110C6, MS43 430069 and MS43X001 firmware."""

from dataclasses import dataclass
from enum import StrEnum
from struct import iter_unpack, unpack_from
from typing import ClassVar

type Buffer = bytes | bytearray

FLASH_SIZE = 0x80000
SYSTEM_PAGE = range(0xC000, 0x10000)  # C167 on-chip RAM and registers


class ChecksumError(ValueError):
    """Invalid checksum data or a mismatch after correction."""


class ImageSizeError(ChecksumError):
    def __init__(self, size: int, allowed_sizes: tuple[int, ...]):
        self.size = size
        expected = " or ".join(map(str, allowed_sizes))
        super().__init__(f"the file has {size} bytes and must have {expected}")


def build_crc16_table() -> tuple[int, ...]:
    table = []
    for byte in range(256):
        crc = byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
        table.append(crc)
    return tuple(table)


CRC16_TABLE = build_crc16_table()


def crc16(data: Buffer, crc: int) -> int:
    """Return the CRC-16/ARC of the data, starting from the given seed."""
    for byte in data:
        crc = (crc >> 8) ^ CRC16_TABLE[(crc ^ byte) & 0xFF]
    return crc


def read_uint(data: Buffer, offset: int, size: int) -> int:
    return int.from_bytes(data[offset : offset + size], "little")


@dataclass(frozen=True)
class FlashAddressSpace:
    """Translate DME addresses to offsets in a full flash image."""

    address_limit: int = FLASH_SIZE

    def file_offset(self, address: int) -> int:
        if not 0 <= address < self.address_limit or address in SYSTEM_PAGE:
            raise ChecksumError(f"address 0x{address:X} is outside the file")
        return address % FLASH_SIZE

    def file_range(self, start: int, end: int, *, inclusive: bool) -> tuple[int, int]:
        """Return the file offsets as a half-open range."""
        # Each end of an MS43 range can use either flash mapping.
        first = self.file_offset(start)
        last = self.file_offset(end)
        if last < first:
            raise ChecksumError(f"range 0x{start:X} to 0x{end:X} ends before it starts")
        stop = last + 1 if inclusive else last
        if (
            min(start, end) < FLASH_SIZE
            and first < SYSTEM_PAGE.stop
            and SYSTEM_PAGE.start < stop
        ):
            raise ChecksumError(
                f"range 0x{start:X} to 0x{end:X} includes the C167 system page"
            )
        return first, stop


@dataclass(frozen=True)
class Crc16:
    """A stored CRC followed by a block count, a spare byte and address ranges.

    Each range includes its end address.
    """

    offset: int
    seed_offset: int
    seed_is_pointer: bool = False
    boot: bool = False
    size: ClassVar[int] = 2

    def blocks(self, data: Buffer, flash: FlashAddressSpace) -> list[tuple[int, int]]:
        count = data[self.offset + self.size]
        if count == 0:
            raise ChecksumError(f"checksum at 0x{self.offset:05X} covers no blocks")
        if self.boot and count != 1:
            raise ChecksumError("the boot CRC table must have one block")

        blocks = []
        for index in range(count):
            first, last = unpack_from("<II", data, self.offset + 4 + index * 8)
            if self.boot and not first <= last < self.offset:
                raise ChecksumError(
                    f"the boot CRC range must stay below 0x{self.offset:X}"
                )
            start, stop = flash.file_range(first, last, inclusive=True)
            if start < self.offset + self.size and self.offset < stop:
                raise ChecksumError(f"checksum at 0x{self.offset:05X} covers itself")
            blocks.append((start, stop))
        return blocks

    def calculate(self, data: Buffer, flash: FlashAddressSpace) -> int:
        blocks = self.blocks(data, flash)
        seed_offset = self.seed_offset
        if self.seed_is_pointer:
            address = read_uint(data, seed_offset, 4)
            seed_offset, _ = flash.file_range(address, address + 1, inclusive=True)
        crc = read_uint(data, seed_offset, self.size)
        for start, stop in blocks:
            crc = crc16(data[start:stop], crc)
        return crc


@dataclass(frozen=True)
class WordSum32:
    """Add the 16-bit words in two ranges to a 32-bit seed.

    Each range excludes its end address.
    """

    offset: int
    seed_offset: int
    ranges_offset: int
    size: ClassVar[int] = 4

    def calculate(self, data: Buffer, flash: FlashAddressSpace) -> int:
        total = read_uint(data, self.seed_offset, self.size)
        for index in range(2):
            first, last = unpack_from("<II", data, self.ranges_offset + index * 8)
            start, stop = flash.file_range(first, last, inclusive=False)
            if (stop - start) % 2:
                raise ChecksumError(
                    f"range {index} of the 32-bit sum at 0x{self.offset:05X} "
                    "has an odd byte count"
                )
            if start < self.offset + self.size and self.offset < stop:
                raise ChecksumError(f"32-bit sum at 0x{self.offset:05X} covers itself")
            total += sum(word for (word,) in iter_unpack("<H", data[start:stop]))
        return total & 0xFFFFFFFF


BOOT_CRC = Crc16(offset=0x3C24, seed_offset=0x3FE6, boot=True)
type Checksum = Crc16 | WordSum32


@dataclass(frozen=True)
class Layout:
    """Checksum locations and address mapping for a firmware version."""

    version_offset: int
    calibration_crc: Crc16
    program_crc: Crc16
    boot_crc: Crc16 = BOOT_CRC
    word_sums: tuple[WordSum32, ...] = ()
    flash: FlashAddressSpace = FlashAddressSpace()

    @property
    def checksums(self) -> tuple[Checksum, ...]:
        # The MS43 calibration CRC covers the second word sum.
        return (*self.word_sums, self.boot_crc, self.calibration_crc, self.program_crc)


MS43_LAYOUT = Layout(
    version_offset=0x70042,
    calibration_crc=Crc16(offset=0x73FE0, seed_offset=0x6ED5A, seed_is_pointer=True),
    program_crc=Crc16(offset=0x6FDE0, seed_offset=0x6ED42, seed_is_pointer=True),
    word_sums=(
        WordSum32(offset=0x6FDAE, seed_offset=0x6FDB2, ranges_offset=0x6FDBE),
        WordSum32(offset=0x72FFC, seed_offset=0x6FDB8, ranges_offset=0x6FDCE),
    ),
    flash=FlashAddressSpace(address_limit=2 * FLASH_SIZE),
)
LAYOUTS = {
    "0110C6": Layout(
        version_offset=0x48042,
        calibration_crc=Crc16(offset=0x4FEE0, seed_offset=0x4800C),
        program_crc=Crc16(offset=0x50306, seed_offset=0x50032),
    ),
    "430069": MS43_LAYOUT,
    "43X001": MS43_LAYOUT,
}


def check_size(size: int, allowed_sizes: tuple[int, ...] = (FLASH_SIZE,)) -> None:
    if size not in allowed_sizes:
        raise ImageSizeError(size, allowed_sizes)


def find_version(data: Buffer) -> str | None:
    """Return the software version if MSCoder knows its checksum layout."""
    for version, layout in LAYOUTS.items():
        start = layout.version_offset
        if data[start : start + len(version)] == version.encode("ascii"):
            return version
    return None


def checksum_mismatch(
    data: Buffer, checksum: Checksum, flash: FlashAddressSpace
) -> bool:
    stored = read_uint(data, checksum.offset, checksum.size)
    return stored != checksum.calculate(data, flash)


def wrong_checksums(data: Buffer, version: str) -> list[int]:
    """Return the offset of each checksum that differs from its calculated value."""
    layout = LAYOUTS[version]
    check_size(len(data))
    return [
        checksum.offset
        for checksum in layout.checksums
        if checksum_mismatch(data, checksum, layout.flash)
    ]


def program_checksum_mismatch(data: Buffer) -> bool:
    """Return True if a supported image has an incorrect program CRC."""
    version = find_version(data)
    if version is None:
        return False
    check_size(len(data))
    layout = LAYOUTS[version]
    return checksum_mismatch(data, layout.program_crc, layout.flash)


def correct_checksums(data: bytearray) -> bool:
    """Fix checksums in place. Return False for unsupported firmware.

    Raise ChecksumError for invalid tables or if any checksum still differs.
    The caller must discard the edited image on error.
    """
    version = find_version(data)
    if version is None:
        return False
    layout = LAYOUTS[version]
    check_size(len(data))
    for checksum in layout.checksums:
        value = checksum.calculate(data, layout.flash)
        offset, size = checksum.offset, checksum.size
        data[offset : offset + size] = value.to_bytes(size, "little")

    wrong = wrong_checksums(data, version)
    if wrong:
        addresses = ", ".join(f"0x{address:05X}" for address in wrong)
        raise ChecksumError(f"checksums still differ at {addresses} after correction")
    return True


class ChecksumStatus(StrEnum):
    UNSUPPORTED = "unsupported"
    CORRECTED = "corrected"
    INPUT_PROGRAM_MISMATCH = "input_program_mismatch"


def correct_edited_checksums(original: bytes, edited: bytearray) -> ChecksumStatus:
    """Correct the edited image and report whether the input program CRC differed."""
    input_mismatch = program_checksum_mismatch(original)
    if not correct_checksums(edited):
        return ChecksumStatus.UNSUPPORTED
    if input_mismatch:
        return ChecksumStatus.INPUT_PROGRAM_MISMATCH
    return ChecksumStatus.CORRECTED
