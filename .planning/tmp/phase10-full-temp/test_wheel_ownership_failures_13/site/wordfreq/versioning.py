"""Read-only version acquisition, bound to the executing package's owner."""
from importlib import metadata
from os import PathLike
from pathlib import Path
import tomllib
from typing import cast
import unicodedata


class VersionError(Exception):
    """The executing package's version could not be established safely."""


def _validate_version(value: object) -> str:
    if (not isinstance(value, str) or not value
            or any(unicodedata.category(char) in {"Cc", "Cs", "Zl", "Zp"} for char in value)):
        raise ValueError("invalid version string")
    return value


def _is_source_build_metadata(distribution: metadata.Distribution, executing: Path) -> bool:
    """Exclude only this source root's real setuptools build metadata directory."""
    location = getattr(distribution, "_path", None)
    if location is None:
        return False
    resolved = Path(location).resolve()
    return (resolved == executing.parent.parent / "wordfreq.egg-info"
            and resolved.is_dir())


def _distribution_version(executing: Path) -> str | None:
    # Classify by locate first: missing RECORD must never masquerade as source.
    candidates = []
    for distribution in metadata.distributions(name="wordfreq"):
        # This product supports local source trees and ordinary wheels, not
        # arbitrary SimplePath providers (e.g. archive members).
        location = cast(str | PathLike[str], distribution.locate_file("wordfreq/__init__.py"))
        located = Path(location).resolve()
        if located == executing:
            candidates.append(distribution)
    # Finish all locate checks before classification; enumeration/resolve failures
    # cannot be mistaken for absence. Never classify using TOML or files success.
    candidates = [distribution for distribution in candidates
                  if not _is_source_build_metadata(distribution, executing)]
    if not candidates:
        return None

    owners = {}
    for distribution in candidates:
        files = distribution.files
        if not files:
            raise ValueError("missing ownership list")
        # importlib parses RECORD hashes permissively (even "broken" becomes
        # mode="broken", value=""). Reject that corrupt ownership information.
        for entry in files:
            digest = getattr(entry, "hash", None)
            if digest is not None and (not digest.mode or not digest.value):
                raise ValueError("malformed ownership hash")
        located_files = [Path(cast(str | PathLike[str], distribution.locate_file(entry))).resolve()
                         for entry in files]
        if executing not in located_files:
            raise ValueError("executing package not owned")
        # PathDistribution exposes its metadata directory as _path; for other
        # providers derive the same identity from the listed METADATA file.
        location = getattr(distribution, "_path", None)
        if location is None:
            locations = [path.parent for entry, path in zip(files, located_files)
                         if str(entry).endswith(".dist-info/METADATA")]
            if len(locations) != 1:
                raise ValueError("metadata location unavailable")
            location = locations[0]
        identity = Path(location).resolve()
        # Full metadata providers must supply exactly one Version header.
        # distribution.version alone silently selects the first duplicate.
        headers = getattr(distribution, "metadata", None)
        if headers is not None and len(headers.get_all("Version") or []) != 1:
            raise ValueError("missing or duplicate metadata version")
        value = _validate_version(distribution.version)
        if identity in owners and owners[identity] != value:
            raise ValueError("conflicting duplicate metadata")
        owners[identity] = value
    if len(owners) != 1:
        raise ValueError("ambiguous distribution ownership")
    return next(iter(owners.values()))


def _source_version(root: Path) -> str:
    with (root / "pyproject.toml").open("rb") as source:
        config = tomllib.load(source)
    project = config["project"]
    if not isinstance(project, dict) or project.get("name") != "wordfreq":
        raise ValueError("invalid project identity")
    dynamic = project.get("dynamic", [])
    if not isinstance(dynamic, list) or any(not isinstance(field, str) for field in dynamic):
        raise ValueError("invalid dynamic definition")
    if "version" in dynamic:
        raise ValueError("dynamic version unsupported")
    return _validate_version(project["version"])


def resolve_version() -> str:
    """Return source spelling or the owning distribution's metadata version.

    No acquisition occurs at import time; failures never fall back to another
    version source after the ownership classification has been established.
    """
    try:
        executing = Path(__file__).resolve().with_name("__init__.py").resolve()
        version = _distribution_version(executing)
        return version if version is not None else _source_version(executing.parent.parent)
    except Exception as error:
        raise VersionError("unable to resolve wordfreq version") from error
