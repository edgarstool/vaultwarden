import json
import tempfile
import unittest
from pathlib import Path

from edgar_vault_theme.engine import ThemeEngine
from edgar_vault_theme.manifest import load_manifest


THEME_DIR = Path(__file__).resolve().parents[1] / "themes" / "magical-girl"


class MagicalGirlThemeTests(unittest.TestCase):
    def test_theme_package_contract_and_render(self):
        manifest = load_manifest(THEME_DIR)
        self.assertEqual(manifest.id, "magical-girl")
        self.assertEqual(manifest.version, "1.0.0")
        self.assertEqual(manifest.compatibility["vaultwarden"], "=1.38.0")
        self.assertTrue((THEME_DIR / "assets" / "sparkle-mark.svg").is_file())
        self.assertTrue((THEME_DIR / "assets" / "edgar-data-cat.png").is_file())
        self.assertTrue((THEME_DIR / "assets" / "edgar-star-guardian.png").is_file())

        tokens = json.loads((THEME_DIR / "tokens.json").read_text(encoding="utf-8"))
        self.assertIn("primary", tokens["tokens"]["color"])
        self.assertIn("accent", tokens["tokens"]["color"])
        self.assertIn("bg", tokens["tokens"]["color"])

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            data = root / "data"
            native = data / "templates" / "scss" / "user.vaultwarden.scss.hbs"
            native.parent.mkdir(parents=True)
            native.write_text("/* native */", encoding="utf-8")

            def fake_get(url):
                if url.endswith("/api/version"):
                    return 200, json.dumps("1.38.0")
                if url.endswith("/css/vaultwarden.css"):
                    return 200, native.read_text(encoding="utf-8")
                if url.endswith("/admin"):
                    admin = data / "templates" / "admin" / "base.hbs"
                    return 200, admin.read_text(encoding="utf-8")
                raise AssertionError(url)

            engine = ThemeEngine(root / "themes", data, "http://vault.test", fake_get)
            engine.install(THEME_DIR)
            engine.activate("magical-girl")

            rendered = native.read_text(encoding="utf-8")
            self.assertIn(tokens["tokens"]["color"]["primary"], rendered)
            self.assertIn("data:image/svg+xml;base64,", rendered)
            self.assertIn("data:image/png;base64,", rendered)
            self.assertNotIn("{{EDGAR_TOKEN:", rendered)
            self.assertNotIn("{{EDGAR_ASSET:", rendered)
            self.assertIn("prefers-reduced-motion", rendered)
            self.assertIn(manifest.markers["css"], rendered)

            admin = (data / "templates" / "admin" / "base.hbs").read_text(encoding="utf-8")
            self.assertIn(manifest.markers["admin"], admin)
            self.assertIn("EDGAR Vault", admin)


    def test_all_w22_themes_contract_and_render(self):
        themes = {
            "magical-girl": ("girl-magic", "sparkle-mark"),
            "star-neon": ("star-neon", "neon-constellation"),
            "winter-tale": ("winter-tale", "frost-snowflake"),
            "forest-sprite": ("forest-sprite", "leaf-sprite"),
        }
        for theme_id, (token_name, asset_name) in themes.items():
            with self.subTest(theme=theme_id):
                theme_dir = THEME_DIR.parent / theme_id
                manifest = load_manifest(theme_dir)
                self.assertEqual(manifest.version, "1.0.0")
                self.assertEqual(manifest.compatibility["vaultwarden"], "=1.38.0")
                self.assertEqual(manifest.compatibility["web_vault"], "=2026.11.5")
                tokens = json.loads((theme_dir / "tokens.json").read_text(encoding="utf-8"))
                self.assertEqual(tokens["name"], token_name)
                self.assertEqual(tokens["theme-marker"], f"{theme_id}-1.0.0")
                self.assertTrue((theme_dir / "assets" / f"{asset_name}.svg").is_file())

                with tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    data = root / "data"
                    native = data / "templates" / "scss" / "user.vaultwarden.scss.hbs"
                    native.parent.mkdir(parents=True)
                    native.write_text("/* native */", encoding="utf-8")

                    def fake_get(url):
                        if url.endswith("/api/version"):
                            return 200, json.dumps("1.38.0")
                        if url.endswith("/css/vaultwarden.css"):
                            return 200, native.read_text(encoding="utf-8")
                        if url.endswith("/admin"):
                            admin = data / "templates" / "admin" / "base.hbs"
                            return 200, admin.read_text(encoding="utf-8")
                        raise AssertionError(url)

                    engine = ThemeEngine(root / "themes", data, "http://vault.test", fake_get)
                    engine.install(theme_dir)
                    engine.activate(theme_id)
                    rendered = native.read_text(encoding="utf-8")
                    self.assertIn(tokens["tokens"]["color"]["primary"], rendered)
                    self.assertIn("data:image/svg+xml;base64,", rendered)
                    self.assertIn(manifest.markers["css"], rendered)
                    self.assertNotIn("{{EDGAR_TOKEN:", rendered)
                    self.assertNotIn("{{EDGAR_ASSET:", rendered)
                    admin = (data / "templates" / "admin" / "base.hbs").read_text(encoding="utf-8")
                    self.assertIn(manifest.markers["admin"], admin)


if __name__ == "__main__":
    unittest.main()
