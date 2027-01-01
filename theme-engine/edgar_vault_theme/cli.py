"""Command-line interface for the EDGAR Vault Theme Engine.

Usage: python -m edgar_vault_theme.cli [global options] <command> [args]
Prints one JSON object/array to stdout on success; prints a JSON error
object to stderr and exits nonzero on failure.
"""

import argparse
import json
import sys

from .engine import ThemeEngine, ThemeEngineError
from .manifest import load_manifest


class _ArgumentParser(argparse.ArgumentParser):
    """ArgumentParser that reports usage errors as JSON on stderr."""

    def error(self, message):
        _emit_error(f"usage error: {message}")
        raise SystemExit(2)


def _emit_error(message):
    print(json.dumps({"error": message}), file=sys.stderr)


def build_parser():
    parser = _ArgumentParser(
        prog="edgar-vault-theme",
        description="Install, activate, and verify EDGAR Vault themes.",
    )
    parser.add_argument("--themes-root", default="./themes", help="installed themes directory")
    parser.add_argument("--data-dir", default="./data", help="Vaultwarden data directory")
    parser.add_argument("--base-url", default=None, help="base URL of a running Vaultwarden")
    sub = parser.add_subparsers(dest="command", required=True)

    p_install = sub.add_parser("install", help="install a theme from a source directory")
    p_install.add_argument("source", help="path to the theme source directory")
    p_install.add_argument("--force", action="store_true", help="overwrite an existing install")

    sub.add_parser("list", help="list installed themes")
    sub.add_parser("status", help="show engine status")

    p_activate = sub.add_parser("activate", help="activate an installed theme")
    p_activate.add_argument("theme_id")

    sub.add_parser("deactivate", help="deactivate the active theme")
    sub.add_parser("rollback", help="roll back to the most recent backup")
    sub.add_parser("verify", help="verify the active theme against the server")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        engine = ThemeEngine(
            themes_root=args.themes_root,
            data_dir=args.data_dir,
            base_url=args.base_url,
        )
        if args.command == "install":
            installed = engine.install(args.source, force=args.force)
            manifest = load_manifest(installed)
            result = {
                "id": manifest.id,
                "name": manifest.name,
                "version": manifest.version,
                "path": str(installed),
            }
        elif args.command == "list":
            result = engine.list_themes()
        elif args.command == "status":
            result = engine.status()
        elif args.command == "activate":
            result = engine.activate(args.theme_id)
        elif args.command == "deactivate":
            result = engine.deactivate()
        elif args.command == "rollback":
            result = engine.rollback()
        elif args.command == "verify":
            result = engine.verify()
            print(json.dumps(result))
            return 0 if result["ok"] else 1
        else:
            parser.error(f"unknown command {args.command!r}")
    except (ThemeEngineError, ValueError, OSError) as exc:
        _emit_error(str(exc))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
