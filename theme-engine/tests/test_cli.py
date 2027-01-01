import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CliTests(unittest.TestCase):
    def test_install_list_and_status_emit_json(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source = root / "source"
            source.mkdir()
            (source / "user.vaultwarden.scss.hbs").write_text(":root { color: pink; }", encoding="utf-8")
            (source / "theme.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "id": "demo",
                        "name": "Demo",
                        "version": "1.0.0",
                        "compatibility": {"vaultwarden": ">=1.33.0 <2.0.0"},
                        "entrypoints": {"user_scss": "user.vaultwarden.scss.hbs"},
                        "markers": {"css": '--demo: "1";'},
                    }
                ),
                encoding="utf-8",
            )
            themes = root / "themes"
            data = root / "data"
            env = dict(os.environ)
            env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])

            def run(*args):
                return subprocess.run(
                    [sys.executable, "-m", "edgar_vault_theme.cli", "--themes-root", str(themes), "--data-dir", str(data), *args],
                    text=True,
                    capture_output=True,
                    env=env,
                    check=False,
                )

            installed = run("install", str(source))
            self.assertEqual(installed.returncode, 0, installed.stderr)
            self.assertEqual(json.loads(installed.stdout)["id"], "demo")

            listed = run("list")
            self.assertEqual(listed.returncode, 0, listed.stderr)
            self.assertEqual(json.loads(listed.stdout)[0]["id"], "demo")

            status = run("status")
            self.assertEqual(status.returncode, 0, status.stderr)
            self.assertIsNone(json.loads(status.stdout)["active_theme"])


if __name__ == "__main__":
    unittest.main()
