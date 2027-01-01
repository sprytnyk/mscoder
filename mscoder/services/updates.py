import json
import re
from dataclasses import dataclass
from typing import Literal

REPOSITORY = "sprytnyk/mscoder"
VERSION = r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"


@dataclass(frozen=True)
class Newer:
    version: str

    @property
    def url(self) -> str:
        return f"https://github.com/{REPOSITORY}/releases/tag/v{self.version}"


type Result = Newer | Literal["up_to_date", "failed"]


def _version_key(version: str) -> tuple[int, ...] | None:
    if not isinstance(version, str):
        return None
    match = re.fullmatch(VERSION, version)
    if match is None:
        return None
    try:
        return tuple(map(int, match.groups()))
    except ValueError:
        return None


def read_latest(body: bytes, current: str) -> Result:
    try:
        tag = json.loads(body)["tag_name"]
    except ValueError, KeyError, TypeError, RecursionError:
        return "failed"
    if not isinstance(tag, str) or not tag.startswith("v"):
        return "failed"

    version = tag[1:]
    latest = _version_key(version)
    installed = _version_key(current)
    if latest is None or installed is None:
        return "failed"
    return Newer(version) if latest > installed else "up_to_date"
