"""Where the app's files are, from source and in a PyInstaller build."""

import sys
from datetime import UTC, datetime
from itertools import count
from pathlib import Path


def _base() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # the build unpacks its files here
    return Path(__file__).resolve().parent.parent


ASSETS = _base() / "assets"


def modified_path(original_path: str | Path) -> Path:
    """Return a path with a UTC timestamp before the filename extension."""
    path = Path(original_path)
    timestamp = datetime.now(tz=UTC).strftime("%Y%m%d_%H%M%S")
    return path.parent / f"{path.stem}_{timestamp}{path.suffix}"


def write_modified_file(original_path: str | Path, data: bytes | bytearray) -> Path:
    """Save a timestamped copy, adding a number if the name is taken."""
    output = modified_path(original_path)
    candidate = output
    suffixes = count(1)
    while True:
        try:
            file = candidate.open("xb")
            break
        except FileExistsError:
            candidate = output.with_stem(f"{output.stem}_{next(suffixes)}")

    try:
        with file:
            file.write(data)
    except OSError:
        candidate.unlink(missing_ok=True)
        raise
    return candidate
