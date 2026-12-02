"""Version output owns bytes, flush failures, and interpreter shutdown."""
import errno
import io
import os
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


def closed_pipe_child(command):
    """Close the reader before spawning: even tiny writes cannot win a race."""
    reader, writer = os.pipe()
    process = None
    try:
        os.close(reader)
        reader = None
        process = subprocess.Popen(command, cwd=ROOT, stdout=writer,
                                   stderr=subprocess.PIPE)
        os.close(writer)
        writer = None
        stdout, stderr = process.communicate(timeout=5)
        return process.returncode, stdout, stderr
    finally:
        if reader is not None:
            os.close(reader)
        if writer is not None:
            os.close(writer)
        if process is not None:
            if process.poll() is None:
                process.kill()
            process.communicate(timeout=5)


@pytest.mark.parametrize("unbuffered", [False, True])
def test_pipe_shutdown_real_cli(unbuffered):
    command = [sys.executable, *(["-u"] if unbuffered else []),
               "-m", "wordfreq", "--version"]
    code, stdout, stderr = closed_pipe_child(command)
    assert code == 1
    assert stdout is None  # stdout goes to the actual pipe, not capture_output.
    assert stderr == b""


FLUSH_PIPE_CHILD = '''
import os
import sys
from wordfreq import __main__ as cli

class BufferedPipe:
    def __init__(self):
        self.pending = bytearray()
    def write(self, data):
        self.pending.extend(data)
        return len(data)
    def flush(self):
        if self.pending:
            os.write(1, self.pending)
            self.pending.clear()

class PipeOutput:
    def __init__(self):
        self.buffer = BufferedPipe()
    def fileno(self):
        return 1
    def flush(self):
        self.buffer.flush()
        # A wrapper can fail independently even after fd redirection succeeds.
        raise BrokenPipeError("wrapper remains failed")
    def close(self):
        self.flush()

sys.stdout = sys.__stdout__ = PipeOutput()
cli.resolve_version = lambda: "0.1.0"
if sys.argv[1] == "unsafe":
    cli._quiet_failed_stdout = lambda: None
cli.main(["--version"])
'''


def test_pipe_shutdown_flush_failure_with_real_descriptor():
    code, stdout, stderr = closed_pipe_child(
        [sys.executable, "-c", FLUSH_PIPE_CHILD, "safe"])
    assert code == 1
    assert stdout is None
    assert stderr == b""


def test_pipe_shutdown_catch_only_negative_control():
    code, stdout, stderr = closed_pipe_child(
        [sys.executable, "-c", FLUSH_PIPE_CHILD, "unsafe"])
    assert code == 120
    assert stdout is None
    assert b"BrokenPipeError" in stderr
    assert b"flushing sys.stdout" in stderr


def test_newline_text_wrapper_positive_control():
    raw = io.BytesIO()
    stream = io.TextIOWrapper(raw, encoding="utf-8", newline="\r\n")
    try:
        stream.write(LINE.decode("utf-8"))
        stream.flush()
        assert raw.getvalue() == b"wordfreq 0.1.0\r\n"
    finally:
        stream.close()


@pytest.mark.parametrize("entry", ["helper", "main"])
def test_newline_real_version_bypasses_crlf_translation(monkeypatch, entry):
    raw = io.BytesIO()
    stream = io.TextIOWrapper(raw, encoding="utf-8", newline="\r\n")
    diagnostic = io.StringIO()
    try:
        with monkeypatch.context() as patch:
            patch.setattr(sys, "stdout", stream)
            patch.setattr(sys, "stderr", diagnostic)
            patch.setattr(cli, "resolve_version", lambda: "0.1.0")
            if entry == "helper":
                cli._emit_version("0.1.0")
            else:
                with pytest.raises(SystemExit) as caught:
                    cli.main(["--version"])
                assert caught.value.code == 0
            assert raw.getvalue() == LINE
            assert b"\r" not in raw.getvalue()
            assert diagnostic.getvalue() == ""
    finally:
        stream.close()
