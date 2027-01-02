import json
import tempfile
import unittest
from pathlib import Path

from edgar_vault_theme.manifest import load_manifest


class ManifestTests(unittest.TestCase):
    def write_theme(self, root: Path, manifest: dict) -> Path:
        theme = root / "demo"
        theme.mkdir(parents=True)
        (theme / "theme.json").write_text(json.dumps(manifest), encoding="utf-8")
        return theme

    def test_loads_valid_manifest(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            theme = self.write_theme(
                root,
                {
                    "schema_version": 1,
                    "id": "demo",
                    "name": "Demo Theme",
                    "version": "1.0.0",
                    "compatibility": {"vaultwarden": ">=1.33.0 <2.0.0"},
                    "entrypoints": {"user_scss": "user.vaultwarden.scss.hbs"},
                    "markers": {"css": '--edgar-vault-theme: "demo-1.0.0";'},
                },
            )
            (theme / "user.vaultwarden.scss.hbs").write_text(":root { color: pink; }", encoding="utf-8")

            manifest = load_manifest(theme)

            self.assertEqual(manifest.id, "demo")
            self.assertEqual(manifest.version, "1.0.0")
            self.assertEqual(manifest.entrypoints["user_scss"], "user.vaultwarden.scss.hbs")


if __name__ == "__main__":
    unittest.main()
