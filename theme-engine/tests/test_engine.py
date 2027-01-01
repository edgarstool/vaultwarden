import json
import tempfile
import unittest
from pathlib import Path

from edgar_vault_theme.engine import ThemeEngine, ThemeEngineError, VerificationError, VersionIncompatible


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.themes_root = self.root / "themes"
        self.data_dir = self.root / "data"
        self.source = self.root / "source" / "demo"
        self.source.mkdir(parents=True)
        (self.source / "assets").mkdir()
        (self.source / "assets" / "mascot.png").write_bytes(b"fake-png")
        (self.source / "tokens.json").write_text(
            json.dumps({"primary": "#ff4fa3", "radius": "18px"}), encoding="utf-8"
        )
        (self.source / "user.vaultwarden.scss.hbs").write_text(
            ':root { --edgar-vault-theme: "demo-1.0.0"; '
            "--edgar-primary: {{EDGAR_TOKEN:primary}}; "
            "--edgar-radius: {{EDGAR_TOKEN:radius}}; "
            "background-image: url('{{EDGAR_ASSET:mascot}}'); }",
            encoding="utf-8",
        )
        (self.source / "admin.base.hbs").write_text(
            '<html><head><style>:root{--edgar-vault-theme:"demo-1.0.0";'
            "--edgar-primary:{{EDGAR_TOKEN:primary}};}</style></head><body>EDGAR</body></html>",
            encoding="utf-8",
        )
        (self.source / "theme.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "id": "demo",
                    "name": "Demo Theme",
                    "version": "1.0.0",
                    "compatibility": {"vaultwarden": ">=1.33.0 <2.0.0"},
                    "entrypoints": {
                        "user_scss": "user.vaultwarden.scss.hbs",
                        "admin_template": "admin.base.hbs",
                    },
                    "markers": {
                        "css": '--edgar-vault-theme: "demo-1.0.0";',
                        "admin": '--edgar-vault-theme:"demo-1.0.0";',
                    },
                }
            ),
            encoding="utf-8",
        )
        self.native_scss = self.data_dir / "templates" / "scss" / "user.vaultwarden.scss.hbs"
        self.native_admin = self.data_dir / "templates" / "admin" / "base.hbs"
        self.native_scss.parent.mkdir(parents=True)
        self.native_admin.parent.mkdir(parents=True)
        self.native_scss.write_text("/* native scss */", encoding="utf-8")
        self.native_admin.write_text("<!-- native admin -->", encoding="utf-8")
        self.version = "1.38.0"
        self.css_body = ""
        self.admin_body = ""

    def tearDown(self):
        self.tmp.cleanup()

    def fake_get(self, url):
        if url.endswith("/api/version"):
            return 200, json.dumps(self.version)
        if url.endswith("/css/vaultwarden.css"):
            if not self.css_body and self.native_scss.exists():
                self.css_body = self.native_scss.read_text(encoding="utf-8")
            return 200, self.css_body
        if url.endswith("/admin"):
            if not self.admin_body and self.native_admin.exists():
                self.admin_body = self.native_admin.read_text(encoding="utf-8")
            return 200, self.admin_body
        raise AssertionError(f"unexpected URL: {url}")

    def engine(self):
        return ThemeEngine(
            themes_root=self.themes_root,
            data_dir=self.data_dir,
            base_url="http://vault.test",
            http_get=self.fake_get,
        )

    def test_install_copies_theme_and_lists_it(self):
        engine = self.engine()

        installed = engine.install(self.source)

        self.assertEqual(installed, self.themes_root / "demo")
        self.assertTrue((installed / "theme.json").is_file())
        self.assertEqual([t["id"] for t in engine.list_themes()], ["demo"])

    def test_activate_renders_tokens_assets_and_backs_up_native(self):
        engine = self.engine()
        engine.install(self.source)

        state = engine.activate("demo")

        rendered = self.native_scss.read_text(encoding="utf-8")
        self.assertIn("#ff4fa3", rendered)
        self.assertIn("18px", rendered)
        self.assertIn("data:image/png;base64,", rendered)
        self.assertNotIn("{{EDGAR_TOKEN:", rendered)
        self.assertNotIn("{{EDGAR_ASSET:", rendered)
        self.assertEqual(state["active_theme"], "demo")
        self.assertTrue((self.data_dir / "theme-engine" / "state.json").is_file())
        backups = list((self.data_dir / "theme-engine" / "backups").iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual(
            (backups[0] / "templates" / "scss" / "user.vaultwarden.scss.hbs").read_text(
                encoding="utf-8"
            ),
            "/* native scss */",
        )


    def test_activate_blocks_incompatible_version_without_changing_files(self):
        engine = self.engine()
        engine.install(self.source)
        self.version = "1.32.9"

        with self.assertRaises(VersionIncompatible):
            engine.activate("demo")

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")
        self.assertEqual(self.native_admin.read_text(encoding="utf-8"), "<!-- native admin -->")
        self.assertFalse((self.data_dir / "theme-engine" / "state.json").exists())

    def test_verification_failure_restores_native_files(self):
        engine = self.engine()
        engine.install(self.source)
        self.css_body = ":root { --edgar-vault-theme: \"native\"; }"

        with self.assertRaises(VerificationError):
            engine.activate("demo")

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")
        self.assertEqual(self.native_admin.read_text(encoding="utf-8"), "<!-- native admin -->")
        self.assertFalse((self.data_dir / "theme-engine" / "state.json").exists())

    def test_activate_flattens_nested_w22_tokens(self):
        engine = self.engine()
        (self.source / "tokens.json").write_text(
            json.dumps({
                "theme-marker": "demo-nested-1.0.0",
                "tokens": {
                    "color": {"primary": "#123456", "surface": "#ffffff"},
                    "radius": {"md": "12px"},
                    "font": {"family-sans": "system-ui, sans-serif"},
                },
            }),
            encoding="utf-8",
        )
        (self.source / "user.vaultwarden.scss.hbs").write_text(
            ':root { --edgar-vault-theme: "{{EDGAR_TOKEN:theme-marker}}"; '
            '--primary: {{EDGAR_TOKEN:color.primary}}; '
            '--surface: {{EDGAR_TOKEN:color.surface}}; '
            '--radius: {{EDGAR_TOKEN:radius.md}}; '
            '--font: {{EDGAR_TOKEN:font.family-sans}}; }',
            encoding="utf-8",
        )
        manifest_path = self.source / "theme.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["markers"]["css"] = '--edgar-vault-theme: "demo-nested-1.0.0";'
        manifest["entrypoints"].pop("admin_template", None)
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        engine.install(self.source)

        engine.activate("demo")

        rendered = self.native_scss.read_text(encoding="utf-8")
        self.assertIn("#123456", rendered)
        self.assertIn("#ffffff", rendered)
        self.assertIn("12px", rendered)
        self.assertIn("system-ui, sans-serif", rendered)
        self.assertNotIn("{{EDGAR_TOKEN:", rendered)

    def test_activate_rejects_path_traversal_theme_id(self):
        engine = self.engine()
        self.themes_root.mkdir(parents=True)
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "user.vaultwarden.scss.hbs").write_text(':root { --edgar-vault-theme: "outside"; }', encoding="utf-8")
        (outside / "theme.json").write_text(
            json.dumps({
                "schema_version": 1,
                "id": "outside",
                "name": "Outside",
                "version": "1.0.0",
                "compatibility": {"vaultwarden": "=1.38.0"},
                "entrypoints": {"user_scss": "user.vaultwarden.scss.hbs"},
                "markers": {"css": '--edgar-vault-theme: "outside";'},
            }),
            encoding="utf-8",
        )

        with self.assertRaises(ThemeEngineError):
            engine.activate("../outside")

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")

    def test_switch_keeps_native_baseline_for_deactivate(self):
        import shutil

        engine = self.engine()
        engine.install(self.source)
        engine.activate("demo")

        second = self.root / "source2"
        shutil.copytree(self.source, second)
        manifest_path = second / "theme.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["id"] = "demo2"
        manifest["name"] = "Demo Two"
        manifest["version"] = "2.0.0"
        manifest["markers"]["css"] = '--edgar-vault-theme: "demo2-2.0.0";'
        manifest["markers"]["admin"] = '--edgar-vault-theme:"demo2-2.0.0";'
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        (second / "user.vaultwarden.scss.hbs").write_text(
            ':root { --edgar-vault-theme: "demo2-2.0.0"; }', encoding="utf-8"
        )
        (second / "admin.base.hbs").write_text(
            '<html><head><style>:root{--edgar-vault-theme:"demo2-2.0.0";}</style></head><body>demo2</body></html>',
            encoding="utf-8",
        )
        engine.install(second)
        self.css_body = ""
        self.admin_body = ""
        engine.activate("demo2")

        engine.deactivate()

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")
        self.assertEqual(self.native_admin.read_text(encoding="utf-8"), "<!-- native admin -->")

    def test_switch_to_scss_only_restores_omitted_admin_target(self):
        import shutil

        engine = self.engine()
        engine.install(self.source)
        engine.activate("demo")

        second = self.root / "source-scss-only"
        shutil.copytree(self.source, second)
        manifest_path = second / "theme.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["id"] = "scss-only"
        manifest["name"] = "SCSS Only"
        manifest["entrypoints"] = {"user_scss": "user.vaultwarden.scss.hbs"}
        manifest["markers"] = {"css": '--edgar-vault-theme: "scss-only-1.0.0";'}
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        (second / "user.vaultwarden.scss.hbs").write_text(
            ':root { --edgar-vault-theme: "scss-only-1.0.0"; }', encoding="utf-8"
        )
        engine.install(second)
        self.css_body = ""
        self.admin_body = ""
        engine.activate("scss-only")

        self.assertEqual(self.native_admin.read_text(encoding="utf-8"), "<!-- native admin -->")
        engine.deactivate()
        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")

    def test_verify_reports_css_and_admin_markers(self):
        engine = self.engine()
        engine.install(self.source)
        engine.activate("demo")

        result = engine.verify()

        self.assertTrue(result["ok"])
        self.assertTrue(result["checks"]["css"])
        self.assertTrue(result["checks"]["admin"])

    def test_deactivate_restores_native_and_status_reports_inactive(self):
        engine = self.engine()
        engine.install(self.source)
        engine.activate("demo")

        engine.deactivate()

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")
        self.assertEqual(self.native_admin.read_text(encoding="utf-8"), "<!-- native admin -->")
        self.assertEqual(engine.status()["active_theme"], None)


    def test_rollback_removes_fresh_targets_absent_from_baseline(self):
        engine = self.engine()
        self.native_admin.unlink()
        engine.install(self.source)
        engine.activate("demo")

        engine.rollback()

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")
        self.assertFalse(self.native_admin.exists())
        self.assertEqual(engine.status()["active_theme"], None)

    def test_activate_oserror_restores_exact_pre_attempt_state(self):
        from unittest.mock import patch
        import edgar_vault_theme.engine as engine_module

        engine = self.engine()
        engine.install(self.source)
        original_write = engine_module._atomic_write_text
        calls = 0

        def flaky_write(path, text):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated disk full")
            return original_write(path, text)

        with patch.object(engine_module, "_atomic_write_text", side_effect=flaky_write):
            with self.assertRaises(OSError):
                engine.activate("demo")

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")
        self.assertEqual(self.native_admin.read_text(encoding="utf-8"), "<!-- native admin -->")
        self.assertFalse((self.data_dir / "theme-engine" / "state.json").exists())

    def test_rollback_with_null_baseline_removes_all_created_targets(self):
        engine = self.engine()
        self.native_scss.unlink()
        self.native_admin.unlink()
        engine.install(self.source)
        engine.activate("demo")
        state_path = self.data_dir / "theme-engine" / "state.json"
        self.assertIsNone(json.loads(state_path.read_text(encoding="utf-8"))["backup"])

        engine.rollback()

        self.assertFalse(self.native_scss.exists())
        self.assertFalse(self.native_admin.exists())
        self.assertEqual(engine.status()["active_theme"], None)

    def test_rollback_without_state_removes_fresh_targets(self):
        engine = self.engine()
        self.native_admin.unlink()
        engine.install(self.source)
        engine.activate("demo")
        (self.data_dir / "theme-engine" / "state.json").unlink()

        engine.rollback()

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")
        self.assertFalse(self.native_admin.exists())

    def test_activate_keyboard_interrupt_restores_pre_attempt_state(self):
        from unittest.mock import patch
        import edgar_vault_theme.engine as engine_module

        engine = self.engine()
        engine.install(self.source)
        original_write = engine_module._atomic_write_text
        calls = 0

        def flaky_write(path, text):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise KeyboardInterrupt
            return original_write(path, text)

        with patch.object(engine_module, "_atomic_write_text", side_effect=flaky_write):
            with self.assertRaises(KeyboardInterrupt):
                engine.activate("demo")

        self.assertEqual(self.native_scss.read_text(encoding="utf-8"), "/* native scss */")
        self.assertEqual(self.native_admin.read_text(encoding="utf-8"), "<!-- native admin -->")
        self.assertFalse((self.data_dir / "theme-engine" / "state.json").exists())

    def test_activate_oserror_restores_prior_active_state(self):
        import shutil
        from unittest.mock import patch
        import edgar_vault_theme.engine as engine_module

        engine = self.engine()
        engine.install(self.source)
        engine.activate("demo")
        state_path = self.data_dir / "theme-engine" / "state.json"
        prior_state = state_path.read_bytes()
        prior_scss = self.native_scss.read_bytes()
        prior_admin = self.native_admin.read_bytes()

        second = self.root / "source2"
        shutil.copytree(self.source, second)
        manifest_path = second / "theme.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["id"] = "demo2"
        manifest["name"] = "Demo Two"
        manifest["version"] = "2.0.0"
        manifest["markers"]["css"] = '--edgar-vault-theme: "demo2-2.0.0";'
        manifest["markers"]["admin"] = '--edgar-vault-theme:"demo2-2.0.0";'
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        (second / "user.vaultwarden.scss.hbs").write_text(':root { --edgar-vault-theme: "demo2-2.0.0"; }', encoding="utf-8")
        (second / "admin.base.hbs").write_text('<html><body>demo2</body></html>', encoding="utf-8")
        engine.install(second)
        self.css_body = ""
        self.admin_body = ""

        original_write = engine_module._atomic_write_text
        calls = 0

        def flaky_write(path, text):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated disk full")
            return original_write(path, text)

        with patch.object(engine_module, "_atomic_write_text", side_effect=flaky_write):
            with self.assertRaises(OSError):
                engine.activate("demo2")

        self.assertEqual(state_path.read_bytes(), prior_state)
        self.assertEqual(self.native_scss.read_bytes(), prior_scss)
        self.assertEqual(self.native_admin.read_bytes(), prior_admin)

    def test_verify_returns_failure_on_manifest_oserror(self):
        from unittest.mock import patch

        engine = self.engine()
        engine.install(self.source)
        engine.activate("demo")

        with patch("edgar_vault_theme.engine.load_manifest", side_effect=OSError("simulated unreadable manifest")):
            result = engine.verify()

        self.assertFalse(result["ok"])
        self.assertIn("simulated unreadable manifest", result["details"]["reason"])

    def test_verify_rejects_tampered_active_theme_path(self):
        engine = self.engine()
        engine.install(self.source)
        engine.activate("demo")
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "user.vaultwarden.scss.hbs").write_text(':root { --edgar-vault-theme: "outside"; }', encoding="utf-8")
        (outside / "theme.json").write_text(
            json.dumps({
                "schema_version": 1,
                "id": "outside",
                "name": "Outside",
                "version": "1.0.0",
                "compatibility": {"vaultwarden": "=1.38.0"},
                "entrypoints": {"user_scss": "user.vaultwarden.scss.hbs"},
                "markers": {"css": '--edgar-vault-theme: "outside";'},
            }),
            encoding="utf-8",
        )
        state_path = self.data_dir / "theme-engine" / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["active_theme"] = "../outside"
        state_path.write_text(json.dumps(state), encoding="utf-8")

        result = engine.verify()

        self.assertFalse(result["ok"])
        self.assertIn("invalid theme_id", result["details"]["reason"])


if __name__ == "__main__":
    unittest.main()
