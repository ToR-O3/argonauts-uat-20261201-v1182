"""Input acquisition boundary; no command-line exit decisions."""
import os
import stat
from typing import Protocol


class InputError(Exception):
    """Environment error raised while acquiring input text."""


class TextSource(Protocol):
    def read_text(self) -> str: ...


class FileSource:
    def __init__(self, path: str) -> None:
        self._path = path

    def read_text(self) -> str:
        try:
            with open(self._path, "r", encoding="utf-8") as source:
                return source.read()
        except (OSError, UnicodeDecodeError) as error:
            raise InputError(f"{self._path}: {error}") from error


class ExclusionFileSource:
    def __init__(self, path: str) -> None:
        self._path = path

    def read_text(self) -> str:
        """Read a regular UTF-8 file, preserving newlines and removing one BOM."""
        try:
            if not stat.S_ISREG(os.stat(self._path).st_mode):
                raise OSError("not a regular file")
            # A path may change after stat: avoid FIFO waits and recheck the fd
            # before reading. Follow symlinks, as regular-file links are allowed.
            flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
            descriptor = os.open(self._path, flags)
            try:
                if not stat.S_ISREG(os.fstat(descriptor).st_mode):
                    raise OSError("not a regular file")
                with open(descriptor, "r", encoding="utf-8", newline="",
                          closefd=False) as source:
                    return source.read().removeprefix("\ufeff")
            finally:
                os.close(descriptor)
        except (OSError, UnicodeDecodeError) as error:
            raise InputError(f"{self._path}: {error}") from error
