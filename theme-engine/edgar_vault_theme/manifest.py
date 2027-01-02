"""Theme manifest (theme.json) loading and validation."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .semver import parse_range, parse_version

MANIFEST_FILENAME = "theme.json"
SCHEMA_VERSION = 1

_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
_REQUIRED_FIELDS = ("id", "name", "version", "compatibility", "entrypoints", "markers")


@dataclass(frozen=True)
class Manifest:
    id: str
    name: str
    version: str
    compatibility: dict
    entrypoints: dict
    markers: dict
    root: Path
    manifest_path: Path


def load_manifest(theme_dir) -> Manifest:
    """Load and validate the theme manifest in *theme_dir*.

    Raises ValueError with a clear message for any invalid input.
    """
    root = Path(theme_dir)
    if not root.is_dir():
        raise ValueError(f"theme directory does not exist or is not a directory: {root}")
    root = root.resolve()

    manifest_path = root / MANIFEST_FILENAME
    if not manifest_path.is_file():
        raise ValueError(f"missing manifest file: {manifest_path}")
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {manifest_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"manifest must be a JSON object: {manifest_path}")

    schema_version = data.get("schema_version")
    if type(schema_version) is not int or schema_version != SCHEMA_VERSION:
        raise ValueError(
            f"unsupported schema_version {schema_version!r}; expected {SCHEMA_VERSION}"
        )

    for key in _REQUIRED_FIELDS:
        if key not in data:
            raise ValueError(f"missing required field {key!r} in {manifest_path}")

    theme_id = data["id"]
    if not isinstance(theme_id, str) or not _ID_RE.match(theme_id):
        raise ValueError(f"invalid id {theme_id!r}: must match {_ID_RE.pattern}")

    name = data["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("field 'name' must be a non-empty string")

    version = data["version"]
    parse_version(version)  # raises ValueError on invalid semver

    compatibility = data["compatibility"]
    if not isinstance(compatibility, dict):
        raise ValueError("field 'compatibility' must be an object")
    if "vaultwarden" not in compatibility:
        raise ValueError("field 'compatibility.vaultwarden' is required")
    parse_range(compatibility["vaultwarden"])

    entrypoints = data["entrypoints"]
    if not isinstance(entrypoints, dict):
        raise ValueError("field 'entrypoints' must be an object")
    user_scss = entrypoints.get("user_scss")
    if not isinstance(user_scss, str) or not user_scss:
        raise ValueError("field 'entrypoints.user_scss' must be a non-empty string")
    _check_entrypoint(root, user_scss)

    markers = data["markers"]
    if not isinstance(markers, dict):
        raise ValueError("field 'markers' must be an object")

    return Manifest(
        id=theme_id,
        name=name,
        version=version,
        compatibility=compatibility,
        entrypoints=entrypoints,
        markers=markers,
        root=root,
        manifest_path=manifest_path,
    )


def _check_entrypoint(root: Path, rel: str) -> Path:
    """Validate that *rel* is a safe relative path to an existing file in *root*."""
    rel_path = Path(rel)
    if rel_path.is_absolute() or rel_path.drive:
        raise ValueError(f"entrypoints.user_scss must be a relative path: {rel!r}")
    if ".." in rel_path.parts:
        raise ValueError(f"entrypoints.user_scss must not contain '..': {rel!r}")
    target = (root / rel_path).resolve()
    if not target.is_relative_to(root):
        raise ValueError(
            f"entrypoints.user_scss escapes the theme directory (symlink?): {rel!r}"
        )
    if not target.is_file():
        raise ValueError(f"entrypoints.user_scss file does not exist: {target}")
    return target
