"""Version acquisition contracts, using isolated sources and ownership fakes."""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def source_tree(tmp_path):
    root = tmp_path / "source"
    shutil.copytree(ROOT / "wordfreq", root / "wordfreq",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copy2(ROOT / "pyproject.toml", root / "pyproject.toml")
    return root


def source_cli(root, cwd=None, extra_path=None):
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(map(str, [root, *([extra_path] if extra_path else [])]))
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run([sys.executable, "-m", "wordfreq", "--version"],
                          cwd=cwd or root, env=env, capture_output=True, timeout=10)


def test_source_preserves_unnormalized_version(source_tree):
    path = source_tree / "pyproject.toml"
    data = path.read_bytes().replace(b'0.1.0', b'01.02.003')
    path.write_bytes(data)
    result = source_cli(source_tree)
    assert result.stdout == b"wordfreq 01.02.003\n"
    assert result.stderr == b""
    assert result.returncode == 0
    assert path.read_bytes() == data


def test_resolver_returns_only_version():
    assert importlib.util.find_spec("wordfreq.versioning") is not None, "version boundary required"
    from wordfreq.versioning import resolve_version

    assert resolve_version() == "0.1.0"
