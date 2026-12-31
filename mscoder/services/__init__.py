from dataclasses import dataclass
from pathlib import Path

from ..repository import FirmwareRepository
from ..utils.checksums import ChecksumStatus, correct_edited_checksums


@dataclass(frozen=True)
class SavedEdit:
    path: Path
    checksums: ChecksumStatus


def save_edit(
    files: FirmwareRepository, path: Path, original: bytes, edited: bytearray
) -> SavedEdit:
    status = correct_edited_checksums(original, edited)
    return SavedEdit(files.save_copy(path, edited), status)
