"""Version output owns bytes, flush failures, and interpreter shutdown."""
import errno
import io
from pathlib import Path
import subprocess
import sys

import pytest

from wordfreq import __main__ as cli

ROOT = Path(__file__).resolve().parents[1]
LINE = b"wordfreq 0.1.0\n"
DIAGNOSTIC = "wordfreq: unable to output version\n"


class BinaryStream:
    def __init__(self, *, write_error=None, flush_error=None, result="all"):
        self.data = bytearray()
        self.write_error = write_error
        self.flush_error = flush_error
        self.result = result
        self.flushes = 0

    def write(self, data):
        if self.write_error:
            raise self.write_error
        count = len(data) if self.result == "all" else self.result
        if isinstance(count, int) and 0 < count <= len(data):
            self.data.extend(data[:count])
        return count

    def flush(self):
        self.flushes += 1
        if self.flush_error:
            raise self.flush_error


class OutputStream:
    def __init__(self, buffer, *, flush_error=None, close_error=None):
        self.buffer = buffer
        self.flush_error = flush_error
        self.close_error = close_error
        self.closed = False

    def write(self, text):
        raise AssertionError("version must never fall back to text write")

    def flush(self):
        if self.flush_error:
            raise self.flush_error
        self.buffer.flush()

    def close(self):
        self.closed = True
        if self.close_error:
            raise self.close_error


def invoke(monkeypatch, output, *, error_stream=None):
    diagnostic = io.StringIO() if error_stream is None else error_stream
    monkeypatch.setattr(sys, "stdout", output)
    monkeypatch.setattr(sys, "stderr", diagnostic)
    monkeypatch.setattr(cli, "resolve_version", lambda: "0.1.0")
    with pytest.raises(SystemExit) as caught:
        cli.main(["--version"])
    return caught.value.code, diagnostic


@pytest.mark.parametrize("size", ["all", 1, 3])
def test_complete_and_short_write_preserve_all_bytes(monkeypatch, size):
    binary = BinaryStream(result=size)
    code, diagnostic = invoke(monkeypatch, OutputStream(binary))
    assert code == 0
    assert bytes(binary.data) == LINE
    assert binary.flushes == 1
    assert diagnostic.getvalue() == ""


@pytest.mark.parametrize("result", [None, 0, -1, 100, "bad"])
def test_invalid_write_progress_is_failure(monkeypatch, result):
    binary = BinaryStream(result=result)
    code, diagnostic = invoke(monkeypatch, OutputStream(binary))
    assert code == 1
    assert diagnostic.getvalue() == DIAGNOSTIC


@pytest.mark.parametrize("operation", ["write", "flush"])
@pytest.mark.parametrize("error,expected", [
    (BrokenPipeError("private detail"), ""),
    (OSError(errno.EPIPE, "private detail"), ""),
    (OSError(errno.EIO, "private detail"), DIAGNOSTIC),
    (PermissionError("private detail"), DIAGNOSTIC),
    (ValueError("closed stream private detail"), DIAGNOSTIC),
])
def test_binary_write_and_flush_failures(monkeypatch, operation, error, expected):
    binary = BinaryStream(**{operation + "_error": error})
    code, diagnostic = invoke(monkeypatch, OutputStream(binary))
    assert code == 1
    assert diagnostic.getvalue() == expected
    assert bytes(binary.data) == (b"" if operation == "write" else LINE)


@pytest.mark.parametrize("error,expected", [
    (BrokenPipeError("private detail"), ""),
    (OSError(errno.EIO, "private detail"), DIAGNOSTIC),
])
def test_stdout_wrapper_flush_failure_is_not_success(monkeypatch, error, expected):
    binary = BinaryStream()
    code, diagnostic = invoke(monkeypatch, OutputStream(binary, flush_error=error))
    assert code == 1
    assert bytes(binary.data) == LINE
    assert diagnostic.getvalue() == expected


@pytest.mark.parametrize("kind", ["closed", "bufferless", "none"])
def test_unavailable_binary_stdout_has_single_diagnostic(monkeypatch, kind):
    if kind == "closed":
        output = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        output.close()
    else:
        output = io.StringIO() if kind == "bufferless" else None
    code, diagnostic = invoke(monkeypatch, output)
    assert code == 1
    assert diagnostic.getvalue() == DIAGNOSTIC


def test_descriptorless_cleanup_failure_preserves_exit(monkeypatch):
    output = OutputStream(BinaryStream(write_error=BrokenPipeError()),
                          close_error=OSError("cleanup private detail"))
    code, diagnostic = invoke(monkeypatch, output)
    assert code == 1
    assert diagnostic.getvalue() == ""
    assert output.closed
    assert sys.stdout is None


@pytest.mark.parametrize("stage", ["write", "flush"])
@pytest.mark.parametrize("acquisition_failure", [False, True])
def test_stderr_failure_cannot_replace_exit(monkeypatch, stage, acquisition_failure):
    class FailedDiagnostic:
        def write(self, text):
            if stage == "write":
                raise OSError("diagnostic private detail")
            return len(text)

        def flush(self):
            raise OSError("diagnostic private detail")

        def close(self):
            raise OSError("cleanup private detail")

    def resolve():
        raise cli.VersionError("acquisition private detail")

    output = OutputStream(BinaryStream(write_error=OSError("output private detail")))
    diagnostic = FailedDiagnostic()
    monkeypatch.setattr(sys, "stdout", output)
    monkeypatch.setattr(sys, "stderr", diagnostic)
    monkeypatch.setattr(cli, "resolve_version", resolve if acquisition_failure else lambda: "0.1.0")
    with pytest.raises(SystemExit) as caught:
        cli.main(["--version"])
    assert caught.value.code == 1
    assert sys.stderr is None


@pytest.mark.parametrize("failure", ["fileno", "open", "dup2"])
def test_real_stdout_cleanup_secondary_failure_in_child(failure):
    code = '''
import builtins
import sys
from wordfreq import __main__ as cli

def fail(*args, **kwargs):
    raise OSError("cleanup private detail")

mode = sys.argv[1]
if mode == "fileno":
    class FailedOutput:
        def fileno(self):
            raise OSError("no descriptor")
        def close(self):
            raise OSError("cannot close")
    sys.stdout = sys.__stdout__ = FailedOutput()
elif mode == "open":
    builtins.open = fail
else:
    cli.os.dup2 = fail
cli.resolve_version = lambda: "0.1.0"
cli._emit_version = fail
cli.main(["--version"])
'''
    result = subprocess.run([sys.executable, "-c", code, failure], cwd=ROOT,
                            capture_output=True, timeout=5)
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr == DIAGNOSTIC.encode()


@pytest.mark.parametrize("stage", ["write", "flush"])
def test_acquisition_stderr_failure_is_shutdown_safe_in_child(stage):
    code = '''
import sys
from wordfreq import __main__ as cli
class FailedDiagnostic:
    def write(self, text):
        if sys.argv[1] == "write":
            raise OSError("private write")
        return len(text)
    def flush(self):
        raise OSError("private flush")
    def close(self):
        raise OSError("private close")
sys.stderr = sys.__stderr__ = FailedDiagnostic()
def fail():
    raise cli.VersionError("private acquisition")
cli.resolve_version = fail
cli.main(["--version"])
'''
    result = subprocess.run([sys.executable, "-c", code, stage], cwd=ROOT,
                            capture_output=True, timeout=5)
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr == b""
