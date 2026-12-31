from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from re import fullmatch
from typing import Literal

from ..repository import FileRepository, FirmwareRepository
from ..utils import vin_to_bytes, vin_to_str
from ..utils.checksums import FLASH_SIZE
from . import SavedEdit, save_edit

VIN_LENGTH = 17
HEX_LENGTH = 26
MS41_SIZE = 256 * 1024
_BLANK_VIN = "0" * VIN_LENGTH

type VinFields = Literal["original", "replacement", "both"]


class InvalidVinLength(ValueError):
    def __init__(self, field: str):
        self.field = field
        super().__init__(field)


class InvalidVinImageSize(ValueError):
    def __init__(self, size: int):
        self.size = size
        super().__init__(size)


class BlankVin(ValueError):
    pass


class UnconfirmedVin(ValueError):
    pass


def check_vin_length(vin: str, field: str) -> None:
    if len(vin) != VIN_LENGTH:
        raise InvalidVinLength(field)


def looks_like_bmw_vin(vin: str) -> bool:
    vin = vin.upper()
    if any(letter in vin for letter in "IOQ"):
        return False
    return fullmatch(r"[1-9A-Z][A-Z]{4}[0-9]{2}[A-Z0-9]{5}[0-9]{5}", vin) is not None


def unusual_vin_fields(old: str, new: str) -> VinFields | None:
    unusual_original = not looks_like_bmw_vin(old)
    unusual_replacement = not looks_like_bmw_vin(new)
    if unusual_original and unusual_replacement:
        return "both"
    if unusual_original:
        return "original"
    if unusual_replacement:
        return "replacement"
    return None


def encode_hex(vin: str) -> str:
    vin = vin.strip()
    check_vin_length(vin, "vin")
    return vin_to_bytes(vin).hex().upper()


class InvalidHexLength(ValueError):
    pass


class InvalidHexFormat(ValueError):
    pass


def decode_hex(text: str) -> str:
    digits = text.strip().replace(" ", "")
    if digits.lower().startswith("0x"):
        digits = digits[2:]
    if len(digits) != HEX_LENGTH:
        raise InvalidHexLength
    try:
        raw = bytes(int(digits[i : i + 2], 16) for i in range(0, HEX_LENGTH, 2))
    except ValueError as error:
        raise InvalidHexFormat from error
    return vin_to_str(raw)


@dataclass(frozen=True)
class Replacement:
    occurrences: int
    output: SavedEdit


@dataclass(frozen=True)
class VinService:
    files: FirmwareRepository = field(default_factory=FileRepository)

    def replace(
        self,
        path: Path,
        old: str,
        new: str,
        *,
        confirm: Callable[[VinFields, int], bool] | None = None,
    ) -> Replacement | None:
        check_vin_length(old, "original")
        check_vin_length(new, "replace")
        pattern = vin_to_bytes(old)
        replacement = vin_to_bytes(new)
        if _BLANK_VIN in (old, new):
            raise BlankVin

        original = self.files.read(path)
        if len(original) not in (MS41_SIZE, FLASH_SIZE):
            raise InvalidVinImageSize(len(original))
        count = original.count(pattern)
        if not count:
            return None

        fields = unusual_vin_fields(old, new)
        if fields and (confirm is None or not confirm(fields, count)):
            raise UnconfirmedVin

        edited = bytearray(original.replace(pattern, replacement))
        output = save_edit(self.files, path, original, edited)
        return Replacement(count, output)
