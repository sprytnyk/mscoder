from dataclasses import dataclass
from re import fullmatch
from typing import Literal, TypedDict


class Patch(TypedDict):
    address: int
    original: bytes
    patched: bytes


class DmeConfig(TypedDict):
    isn_address: int
    immo_padding_size: int
    min_firmware_size: int
    version_check_offset: int
    version_family_pattern: bytes
    version_check_values: tuple[str, ...]
    immobiliser_patches: list[Patch]


ISN_LENGTH = 6
VERSION_LENGTH = 6
PADDING_BYTE = b"\xff"

DME_CONFIGS: dict[str, DmeConfig] = {
    "MS42": {
        "isn_address": 0x3EDE,
        "immo_padding_size": 66,
        "min_firmware_size": 0x481A5,
        "version_check_offset": 0x48042,
        "version_family_pattern": rb"0110[0-9A-F]{2}",
        "version_check_values": ("0110C6", "0110C7"),
        "immobiliser_patches": [
            {
                "address": 0x283BA,
                "original": bytes.fromhex("8890 8860 8A0E 02F0 EA00"),
                "patched": bytes.fromhex("DA07 C859 FE0E 2E0F DB00"),
            },
            {
                "address": 0x481A4,
                "original": b"\x02",
                "patched": b"\x00",
            },
            {
                "address": 0x29E8A,
                "original": bytes.fromhex("C2FE E901"),
                "patched": bytes.fromhex("C2FE A401"),
            },
        ],
    },
    "MS43": {
        "isn_address": 0x3ED4,
        "immo_padding_size": 76,
        "min_firmware_size": 0x70A6F,
        "version_check_offset": 0x70042,
        "version_family_pattern": rb"(?:4300[0-9]{2}|43X[0-9]{3})",
        "version_check_values": ("430069",),
        "immobiliser_patches": [
            {
                "address": 0x2E2F0,
                "original": bytes.fromhex("C2FE B90A"),
                "patched": bytes.fromhex("C2FE 6E0A"),
            },
            {
                "address": 0x600D8,
                "original": bytes.fromhex("DA0A 6CDD"),
                "patched": bytes.fromhex("DA0D F83B"),
            },
            {
                "address": 0x53BF8,
                "original": bytes.fromhex("0000 FFFF FFFF FFFF"),
                "patched": bytes.fromhex("DA0A E4FC 0E1A DB00"),
            },
            {
                "address": 0x70A6E,
                "original": b"\x02",
                "patched": b"\x00",
            },
        ],
    },
}


type ImageRole = Literal["source", "target"]


def matching_families(data: bytes) -> list[str]:
    matches = []
    for name, config in DME_CONFIGS.items():
        offset = config["version_check_offset"]
        version = data[offset : offset + VERSION_LENGTH]
        if fullmatch(config["version_family_pattern"], version):
            matches.append(name)
    return matches


class WrongDme(ValueError):
    def __init__(self, role: ImageRole, detected: str | None, selected: str):
        self.role = role
        self.detected = detected
        self.selected = selected
        super().__init__(detected, selected)


@dataclass(frozen=True)
class Dme:
    name: str

    @property
    def config(self) -> DmeConfig:
        return DME_CONFIGS[self.name]

    def read_isn(self, data: bytes) -> bytes:
        start = self.config["isn_address"]
        return data[start : start + ISN_LENGTH]

    def write_isn(self, data: bytearray, value: bytes) -> None:
        start = self.config["isn_address"]
        size = self.config["immo_padding_size"]
        data[start : start + size] = value.ljust(size, PADDING_BYTE)

    def inspect(self, data: bytes) -> tuple[str, list[int]]:
        if not self._bypass_is_made_for(data):
            return "unsupported", []
        return self._patch_state(data)

    def _bypass_is_made_for(self, data: bytes | bytearray) -> bool:
        """Check the file size and firmware version before applying the bypass."""
        config = self.config
        if len(data) < config["min_firmware_size"]:
            return False
        offset = config["version_check_offset"]
        raw = data[offset : offset + VERSION_LENGTH]
        version = raw.decode("ascii", errors="ignore")
        return version in config["version_check_values"]

    def _patch_state(self, data: bytes | bytearray) -> tuple[str, list[int]]:
        """Compare each patch site with the original and patched bytes.

        A mix of original and patched sites counts as "partial". If any site
        matches neither, return "unknown" and the addresses of those sites.
        """
        states = set()
        unknown = []
        for patch in self.config["immobiliser_patches"]:
            address = patch["address"]
            area = data[address : address + len(patch["patched"])]
            if area == patch["original"]:
                states.add("original")
            elif area == patch["patched"]:
                states.add("patched")
            else:
                unknown.append(address)
        if unknown:
            return "unknown", unknown
        if len(states) == 1:
            return states.pop(), []
        return "partial", []

    def _bypass_fits(self, data: bytes | bytearray, revert: bool) -> bool:
        """Allow a partial bypass to be completed. Only a full bypass can be undone."""
        if not self._bypass_is_made_for(data):
            return False
        state, _ = self._patch_state(data)
        return state == "patched" if revert else state in ("original", "partial")

    def apply_immobiliser_patches(
        self, target_data: bytearray, *, revert: bool
    ) -> bool:
        """Apply or undo the immobiliser bypass.

        Recheck the file in case it changed after selection. If the check
        fails, return False and leave the bytes unchanged.
        """
        if not self._bypass_fits(target_data, revert=revert):
            return False

        patch_type = "original" if revert else "patched"
        for patch in self.config["immobiliser_patches"]:
            address = patch["address"]
            data = patch[patch_type]
            target_data[address : address + len(data)] = data
        return True
