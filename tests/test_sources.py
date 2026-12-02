"""Real filesystem input contracts."""
import importlib.util
import os
from pathlib import Path
import socket
import stat
import subprocess
import sys
from types import SimpleNamespace

import pytest


def test_file_source_reads_utf8_without_modification(tmp_path):
    assert importlib.util.find_spec("wordfreq.sources") is not None, "input boundary module is required"
    from wordfreq.sources import FileSource, TextSource

    path = tmp_path / "input.txt"
    data = "Hello 日本語\nStraße\n".encode("utf-8")
    path.write_bytes(data)
    source: TextSource = FileSource(str(path))
    assert callable(source.read_text)
    assert source.read_text() == data.decode("utf-8")
    assert path.read_bytes() == data
    assert sorted(p.name for p in tmp_path.iterdir()) == ["input.txt"]


def test_file_source_normalizes_missing_file(tmp_path):
    from wordfreq.sources import FileSource

    path = tmp_path / "missing.txt"
    with pytest.raises(Exception) as caught:
        FileSource(str(path)).read_text()
    assert type(caught.value).__name__ == "InputError"
    assert str(path) in str(caught.value)
    assert isinstance(caught.value.__cause__, FileNotFoundError)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("data", [b"\xef", b"\xef\xbb"])
def test_exclusion_rejects_incomplete_bom(tmp_path, data):
    from wordfreq.sources import ExclusionFileSource, InputError

    path = tmp_path / "exclude.txt"
    path.write_bytes(data)
    with pytest.raises(InputError) as caught:
        ExclusionFileSource(str(path)).read_text()
    assert isinstance(caught.value.__cause__, UnicodeDecodeError)
    assert str(path) in str(caught.value)
    assert path.read_bytes() == data


def test_file_source_normalizes_invalid_utf8(tmp_path):
    from wordfreq.sources import FileSource, InputError

    path = tmp_path / "invalid.txt"
    data = b"\xff\xfe"
    path.write_bytes(data)
    with pytest.raises(InputError) as caught:
        FileSource(str(path)).read_text()
    assert isinstance(caught.value.__cause__, UnicodeDecodeError)
    assert str(path) in str(caught.value)
    assert path.read_bytes() == data


def test_file_source_normalizes_unopenable_path(tmp_path):
    from wordfreq.sources import FileSource, InputError

    with pytest.raises(InputError) as caught:
        FileSource(str(tmp_path)).read_text()
    assert isinstance(caught.value.__cause__, OSError)
    assert str(tmp_path) in str(caught.value)


def test_file_source_reads_empty_file(tmp_path):
    from wordfreq.sources import FileSource

    path = tmp_path / "empty.txt"
    path.write_bytes(b"")
    assert FileSource(str(path)).read_text() == ""
    assert path.read_bytes() == b""


@pytest.mark.parametrize("data,expected", [
    (b"", ""),
    (b"Apple\npear\n", "Apple\npear\n"),
    (b"\xef\xbb\xbfApple\n", "Apple\n"),
    (b"\xef\xbb\xbf\xef\xbb\xbfApple\n", "\ufeffApple\n"),
    (b"pear\n\xef\xbb\xbfApple\n", "pear\n\ufeffApple\n"),
    (b"Apple\r\npear\r\n", "Apple\r\npear\r\n"),
    (b"apple\rpear", "apple\rpear"),
    ("apple\u2028pear".encode(), "apple\u2028pear"),
    ("apple\u0085pear".encode(), "apple\u0085pear"),
    ("\ufeff日本語\r\nStraße\rpear\u2028x\u0085y".encode(),
     "日本語\r\nStraße\rpear\u2028x\u0085y"),
])
def test_exclusion_source_bytes(tmp_path, data, expected):
    from wordfreq.sources import ExclusionFileSource

    path = tmp_path / "exclude.txt"
    path.write_bytes(data)
    assert ExclusionFileSource(str(path)).read_text() == expected
    assert path.read_bytes() == data


def test_file_source_keeps_legacy_bom_and_universal_newlines(tmp_path):
    from wordfreq.sources import FileSource

    path = tmp_path / "input.txt"
    data = b"\xef\xbb\xbfapple\r\npear\rplum\n"
    path.write_bytes(data)
    assert FileSource(str(path)).read_text() == "\ufeffapple\npear\nplum\n"
    assert path.read_bytes() == data


@pytest.mark.parametrize("kind", [
    "regular", "symlink", "broken", "directory", "fifo", "device", "socket",
    "mock-char", "mock-block", "mock-fifo", "mock-socket",
    "race-fifo", "race-device", "race-directory",
    "close-success", "close-decode", "close-fstat", "close-wrap", "close-read",
])
def test_exclusion_source_special_and_race(tmp_path, monkeypatch, kind):
    from wordfreq import sources

    path = tmp_path / "exclude.txt"
    data = b"\xef\xbb\xbfapple\r\n"
    path.write_bytes(data)
    if kind in ("regular", "symlink"):
        target = path
        if kind == "symlink":
            target = tmp_path / "link"
            target.symlink_to(path)
        assert sources.ExclusionFileSource(str(target)).read_text() == "apple\r\n"
        assert path.read_bytes() == data
        return

    if kind.startswith("race-"):
        if not hasattr(os, "O_NONBLOCK") or not hasattr(os, "mkfifo"):
            pytest.skip("race probe requires POSIX nonblocking open and FIFO")
        if kind == "race-device" and not (Path("/dev/zero").exists()
                                               and stat.S_ISCHR(os.stat("/dev/zero").st_mode)):
            pytest.skip("/dev/zero character device unavailable; mock-char remains covered")
        # Replace only AFTER the production stat has returned a regular file.
        # The child proves bounded open, read prohibition and fd closure separately.
        code = '''
import os, sys
from wordfreq import sources
path, kind = sys.argv[1:]
real_open, real_close = os.open, os.close
opened, closed, reads = [], [], []
def replacing_open(name, flags):
    assert name == path
    assert flags & os.O_NONBLOCK
    assert flags & os.O_ACCMODE == os.O_RDONLY
    os.unlink(path)
    if kind == "race-fifo": os.mkfifo(path)
    elif kind == "race-device": os.symlink("/dev/zero", path)
    else: os.mkdir(path)
    fd = real_open(name, flags)
    opened.append(fd)
    return fd
def close(fd):
    closed.append(fd)
    return real_close(fd)
def forbidden_read(*args, **kwargs):
    reads.append(True)
    raise AssertionError("nonregular descriptor must not reach text open/read")
sources.os.open = replacing_open
sources.os.close = close
sources.open = forbidden_read
try:
    sources.ExclusionFileSource(path).read_text()
except sources.InputError as error:
    assert "not a regular file" in str(error)
else: raise AssertionError("replacement accepted")
assert reads == []
assert len(opened) == 1 and closed == opened
try: os.fstat(opened[0])
except OSError: pass
else: raise AssertionError("descriptor leaked")
'''
        process = subprocess.Popen([sys.executable, "-c", code, str(path), kind],
                                   cwd=Path(__file__).resolve().parents[1],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            stdout, stderr = process.communicate(timeout=3)
            assert (process.returncode, stdout, stderr) == (0, b"", b"")
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=3)
            if path.is_dir():
                path.rmdir()
            else:
                path.unlink(missing_ok=True)
        return

    if kind.startswith("close-"):
        opened, closed, reads = [], [], []
        real_open, real_close = os.open, os.close
        if kind == "close-decode":
            data = b"secret\xff"
            path.write_bytes(data)

        def tracked_open(name, flags):
            fd = real_open(name, flags)
            opened.append(fd)
            return fd

        def tracked_close(fd):
            closed.append(fd)
            real_close(fd)

        def failed_fstat(fd):
            raise OSError("fstat failure")

        def failed_wrap(*args, **kwargs):
            raise OSError("text wrapper failure")

        class FailedReader:
            def __enter__(self):
                return self

            def read(self):
                reads.append(True)
                raise OSError("read failure")

            def __exit__(self, *args):
                return False

        with monkeypatch.context() as patcher:
            patcher.setattr(sources.os, "open", tracked_open)
            patcher.setattr(sources.os, "close", tracked_close)
            if kind == "close-fstat":
                patcher.setattr(sources.os, "fstat", failed_fstat)
            elif kind == "close-wrap":
                patcher.setattr(sources, "open", failed_wrap, raising=False)
            elif kind == "close-read":
                patcher.setattr(sources, "open", lambda *a, **k: FailedReader(), raising=False)
            if kind == "close-success":
                assert sources.ExclusionFileSource(str(path)).read_text() == "apple\r\n"
            else:
                with pytest.raises(sources.InputError):
                    sources.ExclusionFileSource(str(path)).read_text()
        assert len(opened) == 1 and closed == opened
        with pytest.raises(OSError):
            os.fstat(opened[0])
        assert reads == ([True] if kind == "close-read" else [])
        assert path.read_bytes() == data
        return

    target = path
    sock = None
    if kind == "broken":
        path.unlink()
        path.symlink_to(tmp_path / "absent")
    elif kind == "directory":
        path.unlink()
        path.mkdir()
    elif kind == "fifo":
        if not hasattr(os, "mkfifo"):
            pytest.skip("os.mkfifo unavailable; mock-fifo remains covered")
        path.unlink()
        os.mkfifo(path)
    elif kind == "device":
        target = Path("/dev/zero")
        if not target.exists() or not stat.S_ISCHR(target.stat().st_mode):
            pytest.skip("/dev/zero character device unavailable; mock-char remains covered")
    elif kind == "socket":
        if not hasattr(socket, "AF_UNIX"):
            pytest.skip("Unix sockets unavailable; mock-socket remains covered")
        path.unlink()
        sock = socket.socket(socket.AF_UNIX)
        with monkeypatch.context() as patcher:
            patcher.chdir(tmp_path)
            sock.bind(path.name)
    calls = []

    def forbidden(*args, **kwargs):
        calls.append(True)
        raise AssertionError("known special target must not open or read")

    try:
        with monkeypatch.context() as patcher:
            if kind.startswith("mock-"):
                mode = {"mock-char": stat.S_IFCHR, "mock-block": stat.S_IFBLK,
                        "mock-fifo": stat.S_IFIFO, "mock-socket": stat.S_IFSOCK}[kind]
                patcher.setattr(sources.os, "stat", lambda *a, **k: SimpleNamespace(st_mode=mode))
            patcher.setattr(sources.os, "open", forbidden)
            patcher.setattr(sources, "open", forbidden, raising=False)
            with pytest.raises(sources.InputError) as caught:
                sources.ExclusionFileSource(str(target)).read_text()
            assert str(target) in str(caught.value)
            assert isinstance(caught.value.__cause__, OSError)
            assert calls == []  # Both descriptor open and text open/read are forbidden.
    finally:
        if sock is not None:
            sock.close()
        if kind in ("fifo", "socket"):
            path.unlink(missing_ok=True)


@pytest.mark.parametrize("kind", [
    "missing", "directory", "permission-real", "permission-stat", "permission-open",
    "oserror-stat", "oserror-open", "oserror-read", "invalid-utf8", "truncated-utf8",
    "overlong-utf8", "surrogate-utf8", "bom-invalid-utf8",
])
def test_exclusion_source_errors(tmp_path, monkeypatch, kind):
    from wordfreq import sources

    path = tmp_path / "exclude.txt"
    data = b"private-content\n"
    path.write_bytes(data)
    expected_type, reason = OSError, "injected I/O failure"
    injected = None
    if kind == "missing":
        path.unlink()
        expected_type, reason = FileNotFoundError, "No such file"
    elif kind == "directory":
        path.unlink()
        path.mkdir()
        reason = "not a regular file"
    elif kind == "permission-real":
        path.chmod(0)
        expected_type, reason = PermissionError, "Permission denied"
    elif kind.startswith("permission-"):
        expected_type, reason = PermissionError, "injected permission denied"
        injected = PermissionError(reason)
    elif kind.startswith("oserror-"):
        injected = OSError(reason)
    else:
        data = {"invalid-utf8": b"\xff", "truncated-utf8": b"\xe3\x81",
                "overlong-utf8": b"\xc0\xaf", "surrogate-utf8": b"\xed\xa0\x80",
                "bom-invalid-utf8": b"\xef\xbb\xbf\xff"}[kind]
        path.write_bytes(data)
        expected_type, reason = UnicodeDecodeError, "decode"

    def denied(*args, **kwargs):
        assert injected is not None
        raise injected

    class FailedReader:
        def __enter__(self):
            return self

        def read(self):
            assert injected is not None
            raise injected

        def __exit__(self, *args):
            return False

    try:
        if kind == "permission-real" and os.access(path, os.R_OK):
            pytest.skip("current user bypasses chmod read denial; injected PermissionError is separate")
        with monkeypatch.context() as patcher:
            if kind.endswith("-stat"):
                patcher.setattr(sources.os, "stat", denied)
            elif kind.endswith("-open"):
                patcher.setattr(sources.os, "open", denied)
            elif kind == "oserror-read":
                patcher.setattr(sources, "open", lambda *a, **k: FailedReader(), raising=False)
            with pytest.raises(sources.InputError) as caught:
                sources.ExclusionFileSource(str(path)).read_text()
        assert str(path) in str(caught.value)
        assert reason in str(caught.value)
        assert isinstance(caught.value.__cause__, expected_type)
        if injected is not None:
            assert caught.value.__cause__ is injected
    finally:
        if kind == "permission-real":
            path.chmod(0o600)
    if kind not in ("missing", "directory"):
        assert path.read_bytes() == data
