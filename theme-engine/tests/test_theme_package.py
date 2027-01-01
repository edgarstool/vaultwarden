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
        self.assertEqual(manifest.version, "1.1.0")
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


    def test_magical_girl_low_glare_link_and_admin_warning(self):
        scss = (THEME_DIR / "user.vaultwarden.scss.hbs").read_text(encoding="utf-8")
        admin = (THEME_DIR / "admin.base.hbs").read_text(encoding="utf-8")
        self.assertIn('a[routerlink="/signup"]', scss)
        self.assertIn(".alert-warning", admin)
        self.assertIn(".bg-danger", admin)
        self.assertIn("color-mix", admin)

    def test_magical_girl_defaults_to_soft_dark_with_bright_baseline(self):
        def luminance(hex_color):
            values = [int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5)]
            values = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values]
            return 0.2126 * values[0] + 0.7152 * values[1] + 0.0722 * values[2]

        tokens = json.loads((THEME_DIR / "tokens.json").read_text(encoding="utf-8"))
        colors = tokens["tokens"]["color"]
        self.assertLess(luminance(colors["bg"]), 0.12)
        self.assertLess(luminance(colors["surface"]), 0.20)
        self.assertGreater(luminance(colors["text"]), 0.55)
        self.assertNotEqual(colors["surface"].lower(), "#ffffff")

        bright_dir = THEME_DIR.parent / "magical-girl-bright"
        bright = load_manifest(bright_dir)
        self.assertEqual(bright.id, "magical-girl-bright")
        self.assertEqual(bright.markers["css"], '--edgar-vault-theme: "magical-girl-bright-1.0.0";')
        bright_tokens = json.loads((bright_dir / "tokens.json").read_text(encoding="utf-8"))
        self.assertEqual(bright_tokens["theme-marker"], "magical-girl-bright-1.0.0")
        self.assertGreater(luminance(bright_tokens["tokens"]["color"]["bg"]), 0.75)

    def test_all_w22_themes_contract_and_render(self):
        themes = {
            "magical-girl": ("girl-magic", "sparkle-mark"),
            "magical-girl-bright": ("girl-magic", "sparkle-mark"),
            "star-neon": ("star-neon", "neon-constellation"),
            "winter-tale": ("winter-tale", "frost-snowflake"),
            "forest-sprite": ("forest-sprite", "leaf-sprite"),
        }
        for theme_id, (token_name, asset_name) in themes.items():
            with self.subTest(theme=theme_id):
                theme_dir = THEME_DIR.parent / theme_id
                manifest = load_manifest(theme_dir)
                expected_version = "1.1.0" if theme_id == "magical-girl" else "1.0.0"
                self.assertEqual(manifest.version, expected_version)
                self.assertEqual(manifest.compatibility["vaultwarden"], "=1.38.0")
                self.assertEqual(manifest.compatibility["web_vault"], "=2026.11.5")
                tokens = json.loads((theme_dir / "tokens.json").read_text(encoding="utf-8"))
                self.assertEqual(tokens["name"], token_name)
                self.assertEqual(tokens["theme-marker"], f"{theme_id}-{expected_version}")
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
