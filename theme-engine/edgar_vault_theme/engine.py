"""End-to-end theme engine slice: install, list, and activate themes."""

import base64
import fcntl
import json
import mimetypes
import os
import re
import shutil
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .manifest import MANIFEST_FILENAME, load_manifest
from .semver import parse_range, satisfies

_TARGETS = {
    "user_scss": Path("templates/scss/user.vaultwarden.scss.hbs"),
    "admin_template": Path("templates/admin/base.hbs"),
}

_PLACEHOLDER_RE = re.compile(r"\{\{EDGAR_(TOKEN|ASSET):([A-Za-z0-9._-]+)\}\}")

_THEME_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


class ThemeEngineError(Exception):
    """Base class for all theme engine errors."""


class VersionIncompatible(ThemeEngineError):
    """The server version does not satisfy the theme's compatibility range."""


class VerificationError(ThemeEngineError):
    """Post-activation verification against the running server failed."""


def _default_http_get(url):
    import urllib.error
    import urllib.request

    try:
        with urllib.request.urlopen(url) as response:
            return response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


def _atomic_write_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _atomic_write_text(path, text):
    _atomic_write_bytes(path, text.encode("utf-8"))


def _atomic_copy(src, dst):
    _atomic_write_bytes(dst, src.read_bytes())


def _resolve_within(root, rel):
    """Resolve *rel* inside *root*, rejecting unsafe or missing paths."""
    rel_path = Path(rel)
    if rel_path.is_absolute() or rel_path.drive or ".." in rel_path.parts:
        raise ThemeEngineError(f"unsafe path {rel!r}: must be relative with no '..'")
    root = root.resolve()
    target = (root / rel_path).resolve()
    if not target.is_relative_to(root):
        raise ThemeEngineError(f"path {rel!r} escapes its base directory")
    if not target.is_file():
        raise ThemeEngineError(f"file not found: {target}")
    return target


def _is_valid_backup(path):
    """A backup dir is valid if it exists and contains at least one file."""
    return path.is_dir() and any(f.is_file() for f in path.rglob("*"))


def _flatten_tokens(data, source):
    """Flatten a tokens.json object into {dot-separated key: string} pairs.

    Supports the flat schema (top-level string keys, preserved unchanged,
    including scalar metadata such as "theme-marker"/"name"/"version") and
    the W22-B nested schema (a top-level "tokens" object recursively
    flattened into dot-separated keys, e.g. tokens.color.primary becomes
    "color.primary"). Non-string values and malformed nested structures
    raise ThemeEngineError.
    """
    flat = {}
    for key, value in data.items():
        if isinstance(value, str):
            flat[key] = value
        elif key == "tokens" and isinstance(value, dict):
            _flatten_token_group(value, "", flat, source)
        else:
            raise ThemeEngineError(
                f"malformed tokens structure in {source}: key {key!r} has a"
                f" non-string value of type {type(value).__name__}"
            )
    return flat


def _flatten_token_group(group, prefix, flat, source):
    """Recursively flatten a nested token group into dot-separated keys."""
    for key, value in group.items():
        dot_key = f"{prefix}{key}"
        if isinstance(value, str):
            flat[dot_key] = value
        elif isinstance(value, dict):
            _flatten_token_group(value, f"{dot_key}.", flat, source)
        else:
            raise ThemeEngineError(
                f"malformed tokens structure in {source}: token {dot_key!r} has"
                f" a non-string value of type {type(value).__name__}"
            )


class ThemeEngine:
    """Installs themes and activates them into a Vaultwarden data directory."""

    def __init__(self, themes_root, data_dir, base_url=None, http_get=None):
        self.themes_root = Path(themes_root)
        self.data_dir = Path(data_dir)
        self.base_url = base_url.rstrip("/") if base_url else None
        self._http_get = http_get or _default_http_get
        self._state_dir = self.data_dir / "theme-engine"
        self._backups_dir = self._state_dir / "backups"

    @contextmanager
    def _locked(self):
        self._state_dir.mkdir(parents=True, exist_ok=True)
        with open(self._state_dir / ".lock", "a") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle, fcntl.LOCK_UN)

    def install(self, source, force=False):
        """Validate the manifest at *source* and copy it to themes_root/<id>."""
        with self._locked():
            manifest = load_manifest(source)
            dest = self.themes_root / manifest.id
            if dest.exists() and not force:
                raise ThemeEngineError(
                    f"theme {manifest.id!r} is already installed; "
                    "pass force=True to overwrite"
                )
            self.themes_root.mkdir(parents=True, exist_ok=True)
            tmp = Path(
                tempfile.mkdtemp(prefix=f".{manifest.id}.tmp-", dir=self.themes_root)
            )
            try:
                shutil.copytree(source, tmp, dirs_exist_ok=True)
                if dest.exists():
                    shutil.rmtree(dest)
                os.replace(tmp, dest)
            except BaseException:
                shutil.rmtree(tmp, ignore_errors=True)
                raise
            return dest

    def list_themes(self):
        """Return installed themes as dicts with id/name/version, sorted by id."""
        themes = []
        if self.themes_root.is_dir():
            for child in self.themes_root.iterdir():
                if (
                    child.is_dir()
                    and not child.name.startswith(".")
                    and (child / MANIFEST_FILENAME).is_file()
                ):
                    manifest = load_manifest(child)
                    themes.append(
                        {
                            "id": manifest.id,
                            "name": manifest.name,
                            "version": manifest.version,
                        }
                    )
        themes.sort(key=lambda theme: theme["id"])
        return themes

    def _resolve_theme_root(self, theme_id):
        """Validate *theme_id* and return its resolved directory in themes_root.

        Rejects non-strings, absolute paths, separators, dots, path traversal
        and symlink escapes with ThemeEngineError, before any path join.
        """
        if not isinstance(theme_id, str) or not _THEME_ID_RE.match(theme_id):
            raise ThemeEngineError(
                f"invalid theme_id {theme_id!r}: must match {_THEME_ID_RE.pattern}"
                " (lowercase letters, digits, hyphens; no separators, dots or"
                " absolute paths)"
            )
        themes_root = self.themes_root.resolve()
        theme_root = (self.themes_root / theme_id).resolve()
        if theme_root.parent != themes_root:
            raise ThemeEngineError(
                f"invalid theme_id {theme_id!r}: resolved theme root is not"
                " directly inside themes_root (traversal or symlink escape)"
            )
        return theme_root

    def activate(self, theme_id):
        """Render and install the theme's entrypoints, then verify the result.

        *theme_id* is validated before any path join (see _resolve_theme_root).

        Backup semantics: the first activation from a native (inactive) state
        captures the current live files as the native baseline kept in
        state['backup']. Switching themes preserves that baseline and records
        a separate per-attempt backup of the current live files in
        state['last_attempt_backup'] for exact failure recovery and history.
        Targets the new theme omits but a previous theme managed are restored
        from the native baseline, or removed when no baseline file exists.

        Returns the state dict written to state.json. If post-activation
        verification or any write fails, restores the exact pre-attempt files
        and prior state before re-raising the original exception.
        """
        with self._locked():
            theme_root = self._resolve_theme_root(theme_id)
            if not theme_root.is_dir():
                raise ThemeEngineError(f"theme {theme_id!r} is not installed")
            manifest = load_manifest(theme_root)
            if manifest.id != theme_id:
                raise ThemeEngineError(
                    f"theme_id {theme_id!r} does not match manifest id {manifest.id!r}"
                )

            if self.base_url is not None:
                self._check_compatibility(manifest)

            prior_state = self._read_state()
            prior_entrypoints = (
                prior_state.get("entrypoints") if prior_state is not None else None
            )
            if not isinstance(prior_entrypoints, dict):
                prior_entrypoints = {}
            switching = bool(prior_state and prior_state.get("active_theme"))

            tokens = self._load_tokens(theme_root)
            plan = []
            for key, rel in _TARGETS.items():
                source_name = manifest.entrypoints.get(key)
                if source_name is None:
                    continue
                if not isinstance(source_name, str) or not source_name:
                    raise ThemeEngineError(
                        f"entrypoints.{key} must be a non-empty string"
                    )
                template = _resolve_within(theme_root, source_name)
                rendered = self._render(template, theme_root, tokens)
                plan.append((key, rel, self.data_dir / rel, rendered))
            new_keys = {key for key, _rel, _target, _rendered in plan}
            affected = new_keys | {key for key in prior_entrypoints if key in _TARGETS}

            now = datetime.now(timezone.utc)
            stamp = now.strftime("%Y%m%dT%H%M%S%fZ")
            attempt_dir = self._backups_dir / stamp
            suffix = 1
            while attempt_dir.exists():
                attempt_dir = self._backups_dir / f"{stamp}-{suffix}"
                suffix += 1

            # Attempt backup: the exact pre-attempt live files of every
            # affected target, for failure recovery and history.
            attempt_files = {}
            for key in sorted(affected):
                target = self.data_dir / _TARGETS[key]
                if target.exists():
                    attempt_file = attempt_dir / _TARGETS[key]
                    _atomic_copy(target, attempt_file)
                    attempt_files[target] = attempt_file

            # Native baseline: preserved across switches; captured fresh (as
            # the attempt backup) on the first activation from native.
            if switching:
                baseline = prior_state.get("backup")
                if not isinstance(baseline, str):
                    baseline = None
            else:
                baseline = str(attempt_dir) if attempt_files else None

            state_path = self._state_dir / "state.json"
            prior_state_bytes = state_path.read_bytes() if state_path.exists() else None
            try:
                for _key, _rel, target, rendered in plan:
                    _atomic_write_text(target, rendered)
                # Targets managed by a previous theme but omitted by the new
                # one return to the native baseline (or are removed).
                baseline_dir = Path(baseline) if baseline else None
                for key in sorted(affected - new_keys):
                    target = self.data_dir / _TARGETS[key]
                    baseline_file = (
                        baseline_dir / _TARGETS[key] if baseline_dir else None
                    )
                    if baseline_file is not None and baseline_file.is_file():
                        _atomic_copy(baseline_file, target)
                    else:
                        target.unlink(missing_ok=True)
                state = {
                    "active_theme": manifest.id,
                    "active_version": manifest.version,
                    "timestamp": now.isoformat(),
                    "backup": baseline,
                    "last_attempt_backup": str(attempt_dir) if attempt_files else None,
                    "entrypoints": dict(manifest.entrypoints),
                }
                _atomic_write_text(state_path, json.dumps(state, indent=2) + "\n")
                self._verify(
                    manifest, admin_active="admin_template" in manifest.entrypoints
                )
            except BaseException:
                # Restore the exact pre-attempt live files and prior state for
                # verification failures, I/O failures and interrupts alike. A
                # partially written theme must never remain live with stale
                # state; always re-raise the original exception.
                for key in sorted(affected):
                    target = self.data_dir / _TARGETS[key]
                    attempt_file = attempt_files.get(target)
                    if attempt_file is not None:
                        _atomic_copy(attempt_file, target)
                    else:
                        target.unlink(missing_ok=True)
                if prior_state_bytes is None:
                    state_path.unlink(missing_ok=True)
                else:
                    _atomic_write_bytes(state_path, prior_state_bytes)
                raise
            return state

    def deactivate(self):
        """Restore backed-up entrypoints and mark the engine inactive.

        Idempotent: calling it while no theme is active is a no-op.
        Backup history is kept.
        """
        with self._locked():
            state = self._read_state()
            if state is not None and state.get("active_theme") is None:
                return self.status()
            if state is not None:
                self._restore_entrypoints(state)
            backup = state.get("backup") if state is not None else None
            self._write_inactive_state(state, backup)
            return self.status()

    def rollback(self):
        """Restore the native baseline and mark the engine inactive.

        A non-null ``state['backup']`` is authoritative. A present but null
        backup means the theme was activated on a system with no native
        template files, so rollback removes the known targets instead of
        falling back to a themed attempt backup. Newest-backup fallback is
        used only when state is missing or has no backup key.
        """
        with self._locked():
            state = self._read_state()
            if state is not None and state.get("active_theme") is None:
                return self.status()

            backup_dir = None
            baseline_absent = False
            if state is not None and "backup" in state:
                candidate = state.get("backup")
                if candidate is None:
                    baseline_absent = True
                elif isinstance(candidate, str) and candidate and _is_valid_backup(Path(candidate)):
                    backup_dir = Path(candidate)
                else:
                    raise ThemeEngineError(f"invalid backup reference in state: {candidate!r}")
            else:
                backup_dir = self._newest_backup_dir()
                if backup_dir is None:
                    raise ThemeEngineError("no backup available to roll back to")

            raw_entrypoints = state.get("entrypoints") if state is not None else None
            entrypoints_unknown = not isinstance(raw_entrypoints, dict)
            entrypoints = raw_entrypoints if isinstance(raw_entrypoints, dict) else {}
            for key, rel in _TARGETS.items():
                target = self.data_dir / rel
                if baseline_absent:
                    target.unlink(missing_ok=True)
                    continue
                source = backup_dir / rel
                if source.is_file():
                    _atomic_copy(source, target)
                elif entrypoints_unknown or key in entrypoints:
                    # This target was created by the theme and was absent from
                    # the native baseline; rollback must remove it just like
                    # deactivate(). If state is missing/legacy, conservatively
                    # remove every known target absent from the backup.
                    target.unlink(missing_ok=True)
            self._write_inactive_state(state, None if baseline_absent else str(backup_dir))
            return self.status()

    def status(self):
        """Return the current state plus the installed theme list (read-only)."""
        state = self._read_state() or {}
        entrypoints = state.get("entrypoints")
        if not isinstance(entrypoints, dict):
            entrypoints = {}
        return {
            "active_theme": state.get("active_theme"),
            "active_version": state.get("active_version"),
            "timestamp": state.get("timestamp"),
            "backup": state.get("backup"),
            "last_attempt_backup": state.get("last_attempt_backup"),
            "entrypoints": entrypoints,
            "themes": self.list_themes(),
        }

    def verify(self):
        """Check the active theme against the running server (read-only).

        Returns {'ok': bool, 'checks': {'version': bool, 'css': bool,
        'admin': bool}, 'details': {...}}. Never mutates files or state.
        """
        checks = {"version": False, "css": False, "admin": False}
        details = {}
        state = self._read_state()
        theme_id = state.get("active_theme") if state is not None else None
        if not theme_id:
            details["reason"] = "no active theme"
            return {"ok": False, "checks": checks, "details": details}
        try:
            theme_root = self._resolve_theme_root(theme_id)
            manifest = load_manifest(theme_root)
            if manifest.id != theme_id:
                raise ThemeEngineError(
                    f"active theme_id {theme_id!r} does not match manifest id {manifest.id!r}"
                )
        except (ThemeEngineError, ValueError, OSError) as exc:
            details["reason"] = f"active theme {theme_id!r} unavailable: {exc}"
            return {"ok": False, "checks": checks, "details": details}
        if self.base_url is None:
            details["reason"] = "no base_url configured"
            return {"ok": False, "checks": checks, "details": details}
        entrypoints = state.get("entrypoints")
        admin_active = isinstance(entrypoints, dict) and "admin_template" in entrypoints
        checks, details = self._run_checks(manifest, admin_active)
        details["theme"] = theme_id
        return {"ok": all(checks.values()), "checks": checks, "details": details}

    def _read_state(self):
        """Return the parsed state dict, or None if missing or corrupt."""
        state_path = self._state_dir / "state.json"
        if not state_path.is_file():
            return None
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        return state if isinstance(state, dict) else None

    def _write_inactive_state(self, state, backup):
        now = datetime.now(timezone.utc).isoformat()
        entrypoints = state.get("entrypoints") if state is not None else None
        if not isinstance(entrypoints, dict):
            entrypoints = {}
        last_attempt = state.get("last_attempt_backup") if state is not None else None
        if not isinstance(last_attempt, str):
            last_attempt = None
        inactive = {
            "active_theme": None,
            "active_version": None,
            "timestamp": now,
            "deactivated": now,
            "backup": backup,
            "last_attempt_backup": last_attempt,
            "entrypoints": dict(entrypoints),
        }
        _atomic_write_text(
            self._state_dir / "state.json", json.dumps(inactive, indent=2) + "\n"
        )

    def _restore_entrypoints(self, state):
        """Restore targets from the state's backup; remove targets that were
        installed fresh (recorded entrypoint with no backed-up file)."""
        backup = state.get("backup")
        backup_dir = Path(backup) if isinstance(backup, str) and backup else None
        entrypoints = state.get("entrypoints")
        if not isinstance(entrypoints, dict):
            entrypoints = {}
        for key, rel in _TARGETS.items():
            target = self.data_dir / rel
            backup_file = backup_dir / rel if backup_dir is not None else None
            if backup_file is not None and backup_file.is_file():
                _atomic_copy(backup_file, target)
            elif key in entrypoints:
                target.unlink(missing_ok=True)

    def _newest_backup_dir(self):
        if not self._backups_dir.is_dir():
            return None
        candidates = sorted(
            (
                p
                for p in self._backups_dir.iterdir()
                if p.is_dir() and not p.name.startswith(".")
            ),
            key=lambda p: p.name,
            reverse=True,
        )
        for candidate in candidates:
            if _is_valid_backup(candidate):
                return candidate
        return None

    def _fetch_server_version(self):
        """GET /api/version and return the parsed version string."""
        url = f"{self.base_url}/api/version"
        try:
            status, body = self._http_get(url)
        except Exception as exc:
            raise ThemeEngineError(f"GET {url} failed: {exc}") from exc
        if status != 200:
            raise ThemeEngineError(f"GET {url} returned HTTP {status}")
        try:
            payload = json.loads(body)
        except json.JSONDecodeError as exc:
            raise ThemeEngineError(f"GET {url} returned invalid JSON: {exc}") from exc
        if isinstance(payload, str):
            return payload
        if isinstance(payload, dict) and isinstance(payload.get("version"), str):
            return payload["version"]
        raise ThemeEngineError(f"GET {url} returned an unexpected payload: {payload!r}")

    def _check_compatibility(self, manifest):
        version = self._fetch_server_version()
        required = manifest.compatibility["vaultwarden"]
        try:
            compatible = satisfies(version, parse_range(required))
        except ValueError as exc:
            raise ThemeEngineError(f"invalid server version {version!r}: {exc}") from exc
        if not compatible:
            raise VersionIncompatible(
                f"theme {manifest.id!r} requires Vaultwarden {required}, "
                f"but the server runs {version}"
            )

    def _try_get(self, path):
        """GET base_url + path; return (status, body, error)."""
        url = f"{self.base_url}{path}"
        try:
            status, body = self._http_get(url)
            return status, body, None
        except Exception as exc:
            return None, "", f"GET {url} failed: {exc}"

    def _run_checks(self, manifest, admin_active):
        """Run all verification checks; return (checks, details).

        Failures are reported as False check entries with details, never
        raised. A skipped admin check counts as True.
        """
        checks = {"version": False, "css": False, "admin": not admin_active}
        details = {}
        if not admin_active:
            details["admin"] = "skipped: no admin_template entrypoint"

        try:
            version = self._fetch_server_version()
            required = manifest.compatibility["vaultwarden"]
            checks["version"] = satisfies(version, parse_range(required))
            details["version"] = f"server {version}, required {required}"
        except (ThemeEngineError, ValueError) as exc:
            details["version"] = str(exc)

        for name, path, marker in (
            ("css", "/css/vaultwarden.css", manifest.markers.get("css")),
            ("admin", "/admin", manifest.markers.get("admin")),
        ):
            if name == "admin" and not admin_active:
                continue
            status, body, error = self._try_get(path)
            if error:
                details[name] = error
            elif status != 200:
                details[name] = f"GET {self.base_url}{path} returned HTTP {status}"
            elif not marker:
                details[name] = f"manifest defines no marker for {path}"
            elif marker not in body:
                details[name] = f"GET {self.base_url}{path} response lacks the marker"
            else:
                checks[name] = True
                details[name] = "marker found"
        return checks, details

    def _verify(self, manifest, admin_active):
        if self.base_url is None:
            return
        checks, details = self._run_checks(manifest, admin_active)
        failed = [name for name, ok in checks.items() if not ok]
        if failed:
            raise VerificationError(
                "verification failed: "
                + "; ".join(f"{name}: {details.get(name, 'unknown')}" for name in failed)
            )

    def _load_tokens(self, theme_root):
        """Load tokens.json, supporting both the flat and W22-B nested schemas.

        Flat string key/value pairs and top-level scalar metadata are kept
        as-is; a top-level "tokens" object is recursively flattened into
        dot-separated keys (e.g. tokens.color.primary -> "color.primary").
        """
        tokens_path = theme_root / "tokens.json"
        if not tokens_path.is_file():
            return {}
        try:
            data = json.loads(tokens_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ThemeEngineError(f"invalid JSON in {tokens_path}: {exc}") from exc
        if not isinstance(data, dict):
            raise ThemeEngineError(f"tokens file must be a JSON object: {tokens_path}")
        return _flatten_tokens(data, tokens_path)

    def _render(self, template, theme_root, tokens):
        text = template.read_text(encoding="utf-8")

        def replace(match):
            kind, name = match.group(1), match.group(2)
            if kind == "TOKEN":
                if name not in tokens:
                    raise ThemeEngineError(
                        f"unknown token {name!r} referenced in {template.name}"
                    )
                value = tokens[name]
                if not isinstance(value, str):
                    raise ThemeEngineError(f"token {name!r} must be a string")
                return value
            return self._asset_data_uri(theme_root / "assets", name, template)

        rendered = _PLACEHOLDER_RE.sub(replace, text)
        if "{{EDGAR_" in rendered:
            raise ThemeEngineError(f"unresolved EDGAR placeholder in {template.name}")
        return rendered

    def _asset_data_uri(self, assets_dir, name, template):
        if ".." in name:
            raise ThemeEngineError(f"unsafe asset name {name!r} in {template.name}")
        if not assets_dir.is_dir():
            raise ThemeEngineError(
                f"asset {name!r} requested but {assets_dir} does not exist"
            )
        matches = sorted(
            p
            for p in assets_dir.iterdir()
            if p.is_file() and (p.name == name or p.stem == name)
        )
        if not matches:
            raise ThemeEngineError(f"asset {name!r} not found in {assets_dir}")
        path = matches[0].resolve()
        if not path.is_relative_to(assets_dir.resolve()):
            raise ThemeEngineError(f"asset {name!r} escapes the assets directory")
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{encoded}"
