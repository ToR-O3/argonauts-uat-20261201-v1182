"""Real local wheels: isolated build/install and public CLI ownership contracts."""
from email.parser import BytesParser
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from zipfile import ZipFile

import pytest

from test_versioning import INVALID_SOURCE

ROOT = Path(__file__).resolve().parents[1]


def clean_environment():
    # Do not inherit source paths, alternate registries, or build-isolation overrides.
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("PYTHON", "UV_", "PIP_"))}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["UV_PYTHON_DOWNLOADS"] = "never"
    return env


def packaging_command(command, cwd):
    started = time.monotonic()
    result = subprocess.run(command, cwd=cwd, env=clean_environment(),
                            capture_output=True, timeout=120)
    print(json.dumps({"command": command, "elapsed": time.monotonic() - started,
                      "returncode": result.returncode,
                      "stdout": result.stdout.decode(), "stderr": result.stderr.decode()}))
    assert result.returncode == 0, result.stderr.decode()
    return result


def build_wheel(root, version):
    source = root / "source"
    shutil.copytree(ROOT / "wordfreq", source / "wordfreq",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    definition = (ROOT / "pyproject.toml").read_bytes().replace(b'"0.1.0"',
                                                                  f'"{version}"'.encode())
    (source / "pyproject.toml").write_bytes(definition)
    # Observe the same definition before backend-generated egg-info exists.
    source_result = installed_cli(source, root, "--version")
    assert_version(source_result, version)
    packaging_command(["uv", "build", "--wheel", "--python", sys.executable,
                       "--out-dir", str(root / "wheels"), "--no-config", "--no-cache",
                       "--default-index", "https://pypi.org/simple", str(source)], root)
    source_after = installed_cli(source, root, "--version")
    wheels = list((root / "wheels").glob("*.whl"))
    assert len(wheels) == 1
    wheel = wheels[0]
    with ZipFile(wheel) as archive:
        assert not any(Path(name).name == "pyproject.toml" for name in archive.namelist())
        metadata_names = [name for name in archive.namelist() if name.endswith(".dist-info/METADATA")]
        assert len(metadata_names) == 1
        oracle = BytesParser().parsebytes(archive.read(metadata_names[0]))["Version"]
    site = root / "site"
    packaging_command(["uv", "pip", "install", "--python", sys.executable,
                       "--target", str(site), "--no-deps", "--no-index", "--no-config",
                       "--no-cache", str(wheel)], root)
    assert not list(site.rglob("pyproject.toml"))
    assert (source / "pyproject.toml").read_bytes() == definition
    print(json.dumps({"wheel": str(wheel), "site": str(site), "oracle": oracle,
                      "source": str(source)}))
    return {"root": root, "source": source, "site": site, "wheel": wheel, "oracle": oracle,
            "source_before": source_result, "source_after": source_after}


@pytest.fixture(scope="module")
def wheel_install(tmp_path_factory):
    return build_wheel(tmp_path_factory.mktemp("real-wheel"), "0.1.0")


def isolated_python(site, cwd, body, *args, extra_sites=()):
    # -I -S excludes cwd, PYTHONPATH, user/system site-packages, and .pth hooks.
    prefix = '''
import sys
from pathlib import Path
sites = sys.argv[1].split("\\n")
sys.path[:0] = sites
import wordfreq
executing = Path(wordfreq.__file__).resolve()
assert executing == (Path(sites[0]) / "wordfreq/__init__.py").resolve(), executing
'''
    paths = "\n".join(map(str, [site, *extra_sites]))
    return subprocess.run([sys.executable, "-I", "-S", "-c", prefix + body, paths, *map(str, args)],
                          cwd=cwd, env=clean_environment(), capture_output=True, timeout=10)


def installed_cli(site, cwd, *args, extra_sites=()):
    return isolated_python(site, cwd, '''
import runpy
sys.argv = ["wordfreq", *sys.argv[2:]]
runpy.run_module("wordfreq", run_name="__main__", alter_sys=True)
''', *args, extra_sites=extra_sites)


def assert_version(result, version):
    assert result.stdout == f"wordfreq {version}\n".encode()
    assert result.stderr == b""
    assert result.returncode == 0


def test_wheel_version(wheel_install, tmp_path):
    site = wheel_install["site"]
    assert wheel_install["oracle"] == "0.1.0"
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname="unrelated"\nversion="99"', encoding="utf-8")
    assert_version(installed_cli(site, tmp_path, "--version"), "0.1.0")
    probe = isolated_python(site, tmp_path, '''
import json
from importlib import metadata
owners = [dist for dist in metadata.distributions(name="wordfreq")
          if Path(dist.locate_file("wordfreq/__init__.py")).resolve() == executing]
assert len(owners) == 1
owner = owners[0]
assert owner.files
assert executing in [Path(owner.locate_file(entry)).resolve() for entry in owner.files]
print(json.dumps({"init": str(executing), "metadata": str(owner._path),
                  "version": owner.version, "files_owned": True}))
''')
    assert probe.returncode == 0, probe.stderr
    assert probe.stderr == b""
    observation = json.loads(probe.stdout)
    assert observation["version"] == wheel_install["oracle"]
    assert observation["files_owned"] is True
    assert Path(observation["init"]).is_relative_to(site)
    assert not Path(observation["init"]).is_relative_to(wheel_install["source"])
    print(json.dumps(observation))


@pytest.mark.parametrize("option", ["--help", "-h"])
def test_installed_help(wheel_install, tmp_path, option):
    result = installed_cli(wheel_install["site"], tmp_path, option)
    assert result.returncode == 0
    assert result.stderr == b""
    for token in (b"filename", b"--top", b"--format", b"--version", b"exit"):
        assert token in result.stdout


@pytest.mark.parametrize("options,expected", [
    ([], b"2\tapple\n1\tbee\n"),
    (["--to", "1", "--fo", "json"], b'[{"word": "apple", "count": 2}]\n'),
])
def test_installed_aggregation(wheel_install, tmp_path, options, expected):
    path = tmp_path / "input.txt"
    data = b"apple Apple bee"
    path.write_bytes(data)
    result = installed_cli(wheel_install["site"], tmp_path, path, *options)
    assert result.stdout == expected
    assert result.stderr == b""
    assert result.returncode == 0
    assert path.read_bytes() == data


@pytest.fixture(scope="module")
def normalized_install(tmp_path_factory):
    return build_wheel(tmp_path_factory.mktemp("normalized-wheel"), "01.02.003")


def test_wheel_normalization(normalized_install, tmp_path):
    oracle = normalized_install["oracle"]
    assert oracle != "01.02.003"
    assert oracle == "1.2.3"
    assert_version(installed_cli(normalized_install["site"], tmp_path, "--version"), oracle)
    assert_version(normalized_install["source_before"], "01.02.003")
    assert_version(normalized_install["source_after"], "01.02.003")
    assert_version(installed_cli(normalized_install["source"], tmp_path, "--version"), "01.02.003")


def assert_built_source_metadata(source, cwd):
    assert (source / "wordfreq.egg-info").is_dir()
    probe = isolated_python(source, cwd, '''
from importlib import metadata
owners = [dist for dist in metadata.distributions(name="wordfreq")
          if Path(dist.locate_file("wordfreq/__init__.py")).resolve() == executing]
assert len(owners) == 1
owner = owners[0]
assert Path(owner._path).resolve() == Path(sites[0]) / "wordfreq.egg-info"
assert owner.version == "1.2.3"
''')
    assert probe.stdout == b""
    assert probe.stderr == b""
    assert probe.returncode == 0


def test_built_source_version_tracer(normalized_install, tmp_path):
    source = normalized_install["source"]
    assert_built_source_metadata(source, tmp_path)
    assert normalized_install["oracle"] == "1.2.3"
    assert_version(installed_cli(normalized_install["site"], tmp_path, "--version"), "1.2.3")
    assert_version(normalized_install["source_before"], "01.02.003")
    assert_version(normalized_install["source_after"], "01.02.003")
    assert_version(installed_cli(source, tmp_path, "--version"), "01.02.003")


@pytest.mark.parametrize("definition", [None, b"\xff\xfe", *[value.encode("utf-8") for value in INVALID_SOURCE]])
def test_built_source_invalid_definition(normalized_install, tmp_path, definition):
    source = tmp_path / "source"
    shutil.copytree(normalized_install["source"], source)
    path = source / "pyproject.toml"
    original = (normalized_install["source"] / "pyproject.toml").read_bytes()
    if definition is None:
        path.unlink()
    else:
        path.write_bytes(definition)
    # Metadata still claims the normalized version and locates this exact init.
    assert_built_source_metadata(source, tmp_path)
    result = installed_cli(source, tmp_path, "--version")
    assert result.stdout == b""
    assert result.stderr == b"wordfreq: unable to obtain version\n"
    assert result.returncode == 1
    assert (normalized_install["source"] / "pyproject.toml").read_bytes() == original
    if definition is None:
        assert not path.exists()
    else:
        assert path.read_bytes() == definition
    assert_version(installed_cli(normalized_install["site"], tmp_path, "--version"), "1.2.3")


def test_built_source_unreadable_definition(normalized_install, tmp_path):
    source = tmp_path / "source"
    shutil.copytree(normalized_install["source"], source)
    assert_built_source_metadata(source, tmp_path)
    marker = tmp_path / "permission-reached"
    result = isolated_python(source, tmp_path, '''
from wordfreq import __main__ as cli
target = Path(sites[0]) / "pyproject.toml"
original = Path.open
calls = []
def denied(path, *args, **kwargs):
    if path == target and args == ("rb",) and not kwargs:
        calls.append(True)
        raise PermissionError("private source permission diagnostic")
    return original(path, *args, **kwargs)
Path.open = denied
try:
    cli.main(["--version"])
except SystemExit as error:
    assert calls == [True], calls
    Path(sys.argv[2]).write_bytes(b"reached rb exactly once")
    raise
''', marker)
    assert result.stdout == b""
    assert result.stderr == b"wordfreq: unable to obtain version\n"
    assert result.returncode == 1
    assert marker.read_bytes() == b"reached rb exactly once"
    assert_version(installed_cli(normalized_install["site"], tmp_path, "--version"), "1.2.3")


@pytest.mark.parametrize("foreign_first", [True, False])
def test_wheel_ignores_different_same_name_distribution(wheel_install, normalized_install,
                                                       tmp_path, foreign_first):
    site = wheel_install["site"]
    foreign = normalized_install["site"]
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname="wordfreq"\nversion="77"', encoding="utf-8")
    # Import the requested installed package first, then vary metadata discovery order.
    body = '''
import runpy
foreign = sys.argv[2]
sys.path.insert(0 if sys.argv[3] == "True" else 1, foreign)
sys.argv = ["wordfreq", "--version"]
runpy.run_module("wordfreq", run_name="__main__", alter_sys=True)
'''
    result = isolated_python(site, tmp_path, body, foreign, foreign_first)
    assert_version(result, wheel_install["oracle"])


FAILURES = ["metadata-missing", "version-missing", "version-empty", "version-control",
            "version-folded", "version-duplicate-same", "version-duplicate-conflicting",
            "record-missing", "record-empty", "record-no-init", "record-malformed",
            "record-bad-hash", "record-bad-size", "multiple-owner-same-version",
            "multiple-owner-different-version"]


def damage_wheel_owner(site, damage):
    assert damage in FAILURES
    info, = site.glob("wordfreq-*.dist-info")
    metadata = info / "METADATA"
    record = info / "RECORD"
    original = metadata.read_bytes()
    version_line = b"Version: 0.1.0\n"
    assert version_line in original
    if damage == "metadata-missing":
        metadata.unlink()
    elif damage == "version-missing":
        metadata.write_bytes(original.replace(version_line, b""))
    elif damage == "version-empty":
        metadata.write_bytes(original.replace(version_line, b"Version: \n"))
    elif damage == "version-control":
        metadata.write_bytes(original.replace(version_line, b"Version: 1\x00INJECTED\n"))
    elif damage == "version-folded":
        metadata.write_bytes(original.replace(version_line, b"Version: 1\n INJECTED\n"))
    elif damage.startswith("version-duplicate"):
        duplicate = b"0.1.0" if damage.endswith("same") else b"99"
        metadata.write_bytes(original.replace(version_line,
                             version_line + b"Version: " + duplicate + b"\n"))
    elif damage == "record-missing":
        record.unlink()
    elif damage == "record-empty":
        record.write_bytes(b"")
    elif damage == "record-no-init":
        record.write_bytes(b"wordfreq/__main__.py,,\n")
    elif damage == "record-malformed":
        record.write_bytes(b"wordfreq/__init__.py,,,extra\n")
    elif damage == "record-bad-hash":
        record.write_bytes(b"wordfreq/__init__.py,broken,44\n")
    elif damage == "record-bad-size":
        record.write_bytes(b"wordfreq/__init__.py,,not-an-int\n")
    else:
        second = site / "wordfreq-99.dist-info"
        shutil.copytree(info, second)
        if damage.endswith("different-version"):
            (second / "METADATA").write_bytes(original.replace(version_line, b"Version: 99\n"))


@pytest.mark.parametrize("damage", FAILURES)
def test_wheel_ownership_failures(wheel_install, tmp_path, damage):
    site = tmp_path / "site"
    shutil.copytree(wheel_install["site"], site)
    # Valid nearby source definition must not hide an installed-owner failure.
    (site / "pyproject.toml").write_bytes((ROOT / "pyproject.toml").read_bytes())
    damage_wheel_owner(site, damage)
    result = installed_cli(site, tmp_path, "--version")
    assert result.stdout == b""
    assert result.stderr == b"wordfreq: unable to obtain version\n"
    assert result.returncode == 1


def test_duplicate_discovery_of_same_metadata_is_not_ambiguous(wheel_install, tmp_path):
    site = wheel_install["site"]
    assert_version(installed_cli(site, tmp_path, "--version", extra_sites=(site,)),
                   wheel_install["oracle"])


def mixed_wheel_site(wheel_install, normalized_install, tmp_path):
    site = tmp_path / "site"
    shutil.copytree(wheel_install["site"], site)
    (site / "pyproject.toml").write_bytes((ROOT / "pyproject.toml").read_bytes())
    shutil.copytree(normalized_install["source"] / "wordfreq.egg-info",
                    site / "wordfreq.egg-info")
    assert wheel_install["oracle"] == "0.1.0"
    assert normalized_install["oracle"] == "1.2.3"
    probe = isolated_python(site, tmp_path, '''
from importlib import metadata
owners = list(metadata.distributions(name="wordfreq"))
assert len(owners) == 2
assert all(Path(dist.locate_file("wordfreq/__init__.py")).resolve() == executing
           for dist in owners)
versions = {Path(dist._path).name: dist.version for dist in owners}
assert versions == {"wordfreq-0.1.0.dist-info": "0.1.0", "wordfreq.egg-info": "1.2.3"}
assert executing.is_relative_to(Path(sites[0]))
''')
    assert probe.stdout == b""
    assert probe.stderr == b""
    assert probe.returncode == 0
    return site


def ordered_mixed_cli(site, cwd, egg_first, duplicate=False):
    # Reorder real Distribution objects only; invoke the real public CLI next.
    return isolated_python(site, cwd, '''
from importlib import metadata
import runpy
owners = list(metadata.distributions(name="wordfreq"))
owners.sort(key=lambda dist: Path(dist._path).name == "wordfreq.egg-info",
            reverse=sys.argv[2] == "True")
assert (Path(owners[0]._path).name == "wordfreq.egg-info") == (sys.argv[2] == "True")
if sys.argv[3] == "True":
    owners = [*owners, *owners]
def distributions(**kwargs):
    assert kwargs == {"name": "wordfreq"}
    return iter(owners)
metadata.distributions = distributions
sys.argv = ["wordfreq", "--version"]
runpy.run_module("wordfreq", run_name="__main__", alter_sys=True)
''', egg_first, duplicate)


@pytest.mark.parametrize("damage", FAILURES)
def test_wheel_corruption_with_source_egg_info(wheel_install, normalized_install,
                                               tmp_path, damage):
    site = mixed_wheel_site(wheel_install, normalized_install, tmp_path)
    damage_wheel_owner(site, damage)
    results = [installed_cli(site, tmp_path, "--version"),
               ordered_mixed_cli(site, tmp_path, True),
               ordered_mixed_cli(site, tmp_path, False)]
    for result in results:
        assert result.stdout == b""
        assert result.stderr == b"wordfreq: unable to obtain version\n"
        assert result.returncode == 1


@pytest.mark.parametrize("egg_first", [True, False])
@pytest.mark.parametrize("duplicate", [True, False])
def test_wheel_with_source_egg_info_control(wheel_install, normalized_install,
                                            tmp_path, egg_first, duplicate):
    site = mixed_wheel_site(wheel_install, normalized_install, tmp_path)
    assert_version(installed_cli(site, tmp_path, "--version"), "0.1.0")
    assert_version(ordered_mixed_cli(site, tmp_path, egg_first, duplicate), "0.1.0")
