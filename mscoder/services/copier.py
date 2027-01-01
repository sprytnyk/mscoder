from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path

from ..repository import FirmwareRepository
from ..utils.checksums import FLASH_SIZE
from ..utils.dme import Dme, ImageRole, WrongDme, matching_families
from . import SavedEdit, save_edit


class Change(Enum):
    KEEP = auto()
    APPLY = auto()
    REVERT = auto()


class TargetReadError(OSError):
    pass


class UnsupportedChange(ValueError):
    pass


type ConfirmFamily = Callable[[ImageRole], bool]


@dataclass(frozen=True)
class CopyResult:
    value: bytes
    output: SavedEdit


@dataclass(frozen=True)
class CopierService:
    files: FirmwareRepository

    def _read(
        self,
        path: Path,
        dme: Dme,
        role: ImageRole,
        confirm: ConfirmFamily | None = None,
    ) -> bytes:
        try:
            data = self.files.read_image(path, allowed_sizes=(FLASH_SIZE,))
        except OSError as error:
            if role == "target":
                raise TargetReadError(path) from error
            raise

        families = matching_families(data)
        for family in families:
            if family != dme.name:
                raise WrongDme(role, family, dme.name)
        if not families and (confirm is None or not confirm(role)):
            raise WrongDme(role, None, dme.name)
        return data

    def source_isn(self, path: Path, dme: Dme) -> bytes:
        return dme.read_isn(self._read(path, dme, "source"))

    def inspect_target(self, path: Path, dme: Dme) -> tuple[str, list[int]]:
        return dme.inspect(self._read(path, dme, "target"))

    def copy(
        self,
        source: Path,
        target: Path,
        dme: Dme,
        change: Change,
        *,
        confirm: ConfirmFamily | None = None,
    ) -> CopyResult:
        value = dme.read_isn(self._read(source, dme, "source", confirm))
        confirm_target = confirm if change is Change.KEEP else None
        original = self._read(target, dme, "target", confirm_target)

        edited = bytearray(original)
        dme.write_isn(edited, value)
        if change is not Change.KEEP:
            revert = change is Change.REVERT
            if not dme.apply_immobiliser_patches(edited, revert=revert):
                raise UnsupportedChange

        output = save_edit(self.files, target, original, edited)
        return CopyResult(value, output)
