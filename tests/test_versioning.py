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


@pytest.fixture
def resolver_source(source_tree, monkeypatch):
    from wordfreq import versioning

    monkeypatch.setattr(versioning, "__file__", str(source_tree / "wordfreq/versioning.py"))
    monkeypatch.setattr(versioning.metadata, "distributions", lambda **kwargs: [])
    return versioning, source_tree


INVALID_SOURCE = [
    "", 'project = []', 'project = "bad"', '[[project]]\nname="wordfreq"',
    '[project]\nversion="1"', '[project]\nname="other"\nversion="1"',
    '[project]\nname="wordfreq"', '[project]\nname="wordfreq"\nversion=""',
    *[f'[project]\nname="wordfreq"\nversion={value}'
      for value in ['1', 'true', '[]', '{}', '["1"]', '{value="1"}']],
    *[f'[project]\nname="wordfreq"\nversion="1"\ndynamic={value}'
      for value in ['["version"]', '"other"', '[1]', '{}', 'false']],
    '[project]\nname="wordfreq"\ndynamic=["version"]',
    *[f'[project]\nname="wordfreq"\nversion="1{value}"'
      for value in ['\\n', '\\r', '\\t', '\\u0000', '\\u007f', '\\u0085', '\\u2028', '\\u2029']],
    '[project', '[project]\nname="wordfreq"\nversion="1"\nversion="2"',
]


@pytest.mark.parametrize("content", INVALID_SOURCE)
def test_invalid_source_definition_is_version_error(resolver_source, content):
    versioning, root = resolver_source
    path = root / "pyproject.toml"
    data = content.encode("utf-8")
    path.write_bytes(data)
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert caught.value.__cause__ is not None
    assert path.read_bytes() == data


def test_invalid_dynamic_container_is_not_static(resolver_source):
    versioning, root = resolver_source
    (root / "pyproject.toml").write_text(
        '[project]\nname="wordfreq"\nversion="1"\ndynamic="other"', encoding="utf-8")
    with pytest.raises(versioning.VersionError):
        versioning.resolve_version()


def test_source_missing_definition_has_cause(resolver_source):
    versioning, root = resolver_source
    (root / "pyproject.toml").unlink()
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert isinstance(caught.value.__cause__, FileNotFoundError)


@pytest.mark.parametrize("build_metadata", [False, True])
def test_source_permission_failure_is_injected(resolver_source, monkeypatch, build_metadata):
    versioning, root = resolver_source
    if build_metadata:
        owner = FakeDistribution(root, identity="wordfreq.egg-info")
        owner._path.mkdir()
        set_candidates(monkeypatch, versioning, [owner])
    original = Path.open
    calls = []

    def denied(path, *args, **kwargs):
        if path == root / "pyproject.toml":
            calls.append(args)
            raise PermissionError("private diagnostic")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", denied)
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert isinstance(caught.value.__cause__, PermissionError)
    assert calls == [("rb",)]


class FakeDistribution:
    """Adversarial metadata boundary only, never evidence of a real wheel."""
    def __init__(self, root, *, files=("wordfreq/__init__.py",), version: object="9.8.7", identity="owner.dist-info"):
        self.root = root
        self._path = root / identity
        self._files = files
        self._version = version
        self.calls = []

    def locate_file(self, entry):
        self.calls.append(("locate", entry))
        if entry == "broken":
            raise OSError("broken RECORD entry")
        return self.root / entry

    @property
    def files(self):
        self.calls.append(("files",))
        if isinstance(self._files, Exception):
            raise self._files
        return self._files

    @property
    def version(self):
        self.calls.append(("version",))
        if isinstance(self._version, Exception):
            raise self._version
        return self._version


def set_candidates(monkeypatch, versioning, candidates):
    def distributions(**kwargs):
        assert kwargs == {"name": "wordfreq"}
        return iter(candidates)
    monkeypatch.setattr(versioning.metadata, "distributions", distributions)


def test_owner_classification_precedes_source(resolver_source, monkeypatch):
    versioning, root = resolver_source
    (root / "pyproject.toml").write_text("broken TOML", encoding="utf-8")
    owner = FakeDistribution(root)
    set_candidates(monkeypatch, versioning, [owner])
    assert versioning.resolve_version() == "9.8.7"
    assert owner.calls[0] == ("locate", "wordfreq/__init__.py")
    assert owner.calls.index(("files",)) < owner.calls.index(("version",))


@pytest.mark.parametrize("files", [None, [], ["other.py"], ["broken"], [None], OSError("files failed")])
def test_owner_corruption_never_falls_back(resolver_source, monkeypatch, files):
    versioning, root = resolver_source
    owner = FakeDistribution(root, files=files)
    set_candidates(monkeypatch, versioning, [owner])
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert caught.value.__cause__ is not None
    assert ("version",) not in owner.calls


@pytest.mark.parametrize("value", [None, "", 1, [], "1\n", "1\r", "1\t", "1\x00", "1\x7f", "1\x85", "1\u2028", "1\u2029", RuntimeError("version unavailable")])
def test_invalid_metadata_version_never_falls_back(resolver_source, monkeypatch, value):
    versioning, root = resolver_source
    set_candidates(monkeypatch, versioning, [FakeDistribution(root, version=value)])
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert caught.value.__cause__ is not None


def test_multiple_distinct_owners_fail_even_same_name_and_version(resolver_source, monkeypatch):
    versioning, root = resolver_source
    set_candidates(monkeypatch, versioning, [FakeDistribution(root, identity="a.dist-info"),
                                             FakeDistribution(root, identity="b.dist-info")])
    with pytest.raises(versioning.VersionError):
        versioning.resolve_version()


def test_duplicate_metadata_location_is_not_ambiguous(resolver_source, monkeypatch):
    versioning, root = resolver_source
    set_candidates(monkeypatch, versioning, [FakeDistribution(root), FakeDistribution(root)])
    assert versioning.resolve_version() == "9.8.7"


def test_duplicate_location_with_conflicting_metadata_fails(resolver_source, monkeypatch):
    versioning, root = resolver_source
    set_candidates(monkeypatch, versioning, [FakeDistribution(root), FakeDistribution(root, version="2")])
    with pytest.raises(versioning.VersionError):
        versioning.resolve_version()


def test_enumeration_failure_does_not_mean_no_candidates(resolver_source, monkeypatch):
    versioning, root = resolver_source

    def failed(**kwargs):
        yield FakeDistribution(root)
        raise OSError("enumeration failed after first candidate")

    monkeypatch.setattr(versioning.metadata, "distributions", failed)
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert isinstance(caught.value.__cause__, OSError)


def test_locate_failure_is_not_source(resolver_source, monkeypatch):
    versioning, root = resolver_source
    owner = FakeDistribution(root)

    def failed(entry):
        raise PermissionError("locate denied")

    monkeypatch.setattr(owner, "locate_file", failed)
    set_candidates(monkeypatch, versioning, [owner])
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert isinstance(caught.value.__cause__, PermissionError)


def test_resolve_failure_is_version_error(resolver_source, monkeypatch):
    versioning, root = resolver_source

    def failed(path, *args, **kwargs):
        raise OSError("resolve failed")

    monkeypatch.setattr(Path, "resolve", failed)
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert isinstance(caught.value.__cause__, OSError)


def test_unrelated_distribution_files_are_not_consulted(resolver_source, monkeypatch, tmp_path):
    versioning, root = resolver_source
    unrelated = FakeDistribution(tmp_path / "elsewhere", files=AssertionError("must not inspect"))
    set_candidates(monkeypatch, versioning, [unrelated])
    assert versioning.resolve_version() == "0.1.0"
    assert unrelated.calls == [("locate", "wordfreq/__init__.py")]


def test_source_ignores_foreign_cwd_and_same_name_distribution(source_tree, tmp_path):
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    (cwd / "pyproject.toml").write_text('[project]\nname="wordfreq"\nversion="7"', encoding="utf-8")
    site = tmp_path / "foreign-site"
    info = site / "wordfreq-99.dist-info"
    info.mkdir(parents=True)
    (info / "METADATA").write_text("Metadata-Version: 2.1\nName: wordfreq\nVersion: 99\n", encoding="utf-8")
    result = source_cli(source_tree, cwd=cwd, extra_path=site)
    assert result.stdout == b"wordfreq 0.1.0\n"
    assert result.stderr == b""
    assert result.returncode == 0
    (source_tree / "pyproject.toml").unlink()
    result = source_cli(source_tree, cwd=cwd, extra_path=site)
    assert result.stdout == b""
    assert result.stderr == b"wordfreq: unable to obtain version\n"
    assert result.returncode == 1


def test_import_has_no_acquisition_io():
    script = '''
from importlib import metadata
from pathlib import Path
import tomllib

def forbidden(*args, **kwargs):
    raise AssertionError("acquisition during import")
metadata.distributions = forbidden
Path.resolve = forbidden
Path.open = forbidden
tomllib.load = forbidden
import wordfreq.versioning
'''
    result = subprocess.run([sys.executable, "-c", script], cwd=ROOT,
                            capture_output=True, timeout=10)
    assert result.stdout == b""
    assert result.stderr == b""
    assert result.returncode == 0


def test_adjacent_build_metadata_uses_source_without_inspecting_files(resolver_source, monkeypatch):
    versioning, root = resolver_source
    owner = FakeDistribution(root, identity="wordfreq.egg-info",
                             files=AssertionError("source ownership list must not be read"),
                             version=AssertionError("source metadata version must not be read"))
    owner._path.mkdir()
    set_candidates(monkeypatch, versioning, [owner])
    assert versioning.resolve_version() == "0.1.0"
    assert owner.calls == [("locate", "wordfreq/__init__.py")]


@pytest.mark.parametrize("identity", ["owner.dist-info", "other.egg-info", "nested/wordfreq.egg-info"])
def test_other_metadata_directories_remain_ordinary_owners(resolver_source, monkeypatch, identity):
    versioning, root = resolver_source
    owner = FakeDistribution(root, identity=identity, files=None)
    owner._path.mkdir(parents=True)
    set_candidates(monkeypatch, versioning, [owner])
    with pytest.raises(versioning.VersionError):
        versioning.resolve_version()


@pytest.mark.parametrize("kind", ["missing", "file", "outside-symlink"])
def test_non_directory_or_outside_egg_info_is_not_source(resolver_source, monkeypatch, tmp_path, kind):
    versioning, root = resolver_source
    owner = FakeDistribution(root, identity="wordfreq.egg-info", files=None)
    if kind == "file":
        owner._path.write_bytes(b"")
    elif kind == "outside-symlink":
        outside = tmp_path / "outside.egg-info"
        outside.mkdir()
        owner._path.symlink_to(outside, target_is_directory=True)
    set_candidates(monkeypatch, versioning, [owner])
    with pytest.raises(versioning.VersionError):
        versioning.resolve_version()


def test_provider_without_metadata_path_uses_listed_identity(resolver_source, monkeypatch):
    versioning, root = resolver_source
    owner = FakeDistribution(root, files=["wordfreq/__init__.py", "owner.dist-info/METADATA"])
    del owner._path
    set_candidates(monkeypatch, versioning, [owner])
    assert versioning.resolve_version() == "9.8.7"
    owner._files = None
    with pytest.raises(versioning.VersionError):
        versioning.resolve_version()


def test_matching_metadata_location_resolve_failure_has_cause(resolver_source, monkeypatch):
    versioning, root = resolver_source
    owner = FakeDistribution(root, identity="wordfreq.egg-info")
    owner._path.mkdir()
    original = Path.resolve

    def denied(path, *args, **kwargs):
        if path == owner._path:
            raise PermissionError("metadata location denied")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", denied)
    set_candidates(monkeypatch, versioning, [owner])
    with pytest.raises(versioning.VersionError) as caught:
        versioning.resolve_version()
    assert isinstance(caught.value.__cause__, PermissionError)
    assert ("files",) not in owner.calls


def test_unrelated_metadata_location_is_not_resolved(resolver_source, monkeypatch, tmp_path):
    versioning, root = resolver_source
    owner = FakeDistribution(tmp_path / "foreign", files=AssertionError("unrelated files"))
    original = Path.resolve

    def denied(path, *args, **kwargs):
        if path == owner._path:
            raise AssertionError("unrelated location")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", denied)
    set_candidates(monkeypatch, versioning, [owner])
    assert versioning.resolve_version() == "0.1.0"
