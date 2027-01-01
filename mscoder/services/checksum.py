from dataclasses import dataclass
from pathlib import Path

from ..repository import FirmwareRepository
from ..utils.checksums import (
    FLASH_SIZE,
    LAYOUTS,
    ImageSizeError,
    correct_checksums,
    find_version,
    read_uint,
)


@dataclass(frozen=True)
class ChecksumRow:
    name: str
    original: int
    calculated: int


@dataclass(frozen=True)
class Preview:
    path: Path
    version: str
    original: bytes
    corrected: bytes

    @property
    def changed(self) -> bool:
        return self.original != self.corrected

    def rows(self) -> list[ChecksumRow]:
        layout = LAYOUTS[self.version]

        def row(name: str, offset: int) -> ChecksumRow:
            return ChecksumRow(
                name,
                read_uint(self.original, offset, 2),
                read_uint(self.corrected, offset, 2),
            )

        rows = [row("boot", layout.boot_crc.offset)]
        sections = (
            ("program", layout.program_crc),
            ("calibration", layout.calibration_crc),
        )
        for index, (name, crc) in enumerate(sections):
            if layout.word_sums:
                offset = layout.word_sums[index].offset
                rows.append(row(f"{name}_low", offset))
                rows.append(row(f"{name}_high", offset + 2))
            rows.append(row(f"{name}_crc", crc.offset))
        return rows


class SourceChanged(Exception):
    pass


@dataclass(frozen=True)
class ChecksumService:
    files: FirmwareRepository

    def preview(self, path: Path) -> Preview | None:
        original = self.files.read_image(path, allowed_sizes=(FLASH_SIZE,))
        version = find_version(original)
        if version is None:
            return None
        corrected = bytearray(original)
        correct_checksums(corrected)
        return Preview(path, version, original, bytes(corrected))

    def save(self, preview: Preview) -> Path:
        try:
            current = self.files.read_image(preview.path, allowed_sizes=(FLASH_SIZE,))
        except ImageSizeError as error:
            raise SourceChanged from error
        if current != preview.original:
            raise SourceChanged
        return self.files.save_copy(preview.path, preview.corrected)
