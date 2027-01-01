from os import fstat
from pathlib import Path
from typing import Protocol

from .paths import write_modified_file
from .utils.checksums import check_size


class FirmwareRepository(Protocol):
    def read_image(self, path: Path, *, allowed_sizes: tuple[int, ...]) -> bytes: ...
    def save_copy(self, path: Path, data: bytes | bytearray) -> Path: ...


class FileRepository:
    def read_image(self, path: Path, *, allowed_sizes: tuple[int, ...]) -> bytes:
        with path.open("rb") as file:
            size = fstat(file.fileno()).st_size
            check_size(size, allowed_sizes)
            data = file.read(size + 1)
        check_size(len(data), (size,))
        return data

    def save_copy(self, path: Path, data: bytes | bytearray) -> Path:
        return write_modified_file(path, data)
