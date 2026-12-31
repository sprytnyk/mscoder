from os import fstat
from pathlib import Path
from typing import Protocol

from .paths import write_modified_file
from .utils.checksums import FLASH_SIZE, check_size


class FirmwareRepository(Protocol):
    def read(self, path: Path) -> bytes: ...
    def read_image(self, path: Path) -> bytes: ...
    def save_copy(self, path: Path, data: bytes | bytearray) -> Path: ...


class FileRepository:
    def read(self, path: Path) -> bytes:
        return path.read_bytes()

    def read_image(self, path: Path) -> bytes:
        with path.open("rb") as file:
            check_size(fstat(file.fileno()).st_size)
            data = file.read(FLASH_SIZE + 1)
        check_size(len(data))
        return data

    def save_copy(self, path: Path, data: bytes | bytearray) -> Path:
        return write_modified_file(path, data)
