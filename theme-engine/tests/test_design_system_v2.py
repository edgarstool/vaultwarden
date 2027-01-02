from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from edgar_vault_theme.engine import ThemeEngine, _flatten_tokens

ROOT = Path(__file__).resolve().parents[1]
DS = ROOT / "design-system" / "v2"
THEME = ROOT / "themes" / "magical-girl-v2"


def flatten(value, prefix=""):
    rows = {}
    for key, item in value.items():
        dot = f"{prefix}.{key}" if prefix else key
        if isinstance(item, dict):
            rows.update(flatten(item, dot))
        else:
            rows[dot] = str(item)
    return rows


class DesignSystemV2Tests(unittest.TestCase):
    def test_source_tokens_are_mirrored_by_theme(self):
        source = json.loads((DS / "tokens.json").read_text(encoding="utf-8"))
        packaged = json.loads((THEME / "tokens.json").read_text(encoding="utf-8"))
        packaged_tokens = _flatten_tokens(packaged, THEME / "tokens.json")
        for key, value in flatten(source).items():
            with self.subTest(key=key):
                self.assertEqual(packaged_tokens[key], value)

    def test_derived_rgb_tokens_match_source_hex(self):
        tokens = json.loads((THEME / "tokens.json").read_text(encoding="utf-8"))["tokens"]["color"]
        for name in ("bg", "surface", "text", "text-muted", "primary", "border-strong", "focus"):
            hex_value = tokens[name].lstrip("#")
            rgb = " ".join(str(int(hex_value[index:index + 2], 16)) for index in (0, 2, 4))
            with self.subTest(name=name):
                self.assertEqual(tokens[f"{name}-rgb"], rgb)

    def test_contrast_report_passes(self):
        report = json.loads((DS / "contrast-report.json").read_text(encoding="utf-8"))
        self.assertTrue(report["passed"])
        self.assertEqual(report["summary"]["failed"], 0)
        self.assertGreaterEqual(report["summary"]["checks"], 19)

    def test_manifest_pins_supported_versions_and_marker(self):
        manifest = json.loads((THEME / "theme.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["id"], "magical-girl-v2")
        self.assertEqual(manifest["version"], "2.0.0")
        self.assertEqual(manifest["compatibility"]["vaultwarden"], "=1.38.0")
        self.assertEqual(manifest["compatibility"]["web_vault"], "=2026.11.5")
        self.assertIn("magical-girl-v2-2.0.0", manifest["markers"]["css"])

    def test_all_placeholders_render_and_markers_survive(self):
        engine = ThemeEngine(THEME.parent, ROOT / ".unused-w23-test-data")
        tokens = engine._load_tokens(THEME)
        for entrypoint in ("user.vaultwarden.scss.hbs", "admin.base.hbs"):
            rendered = engine._render(THEME / entrypoint, THEME, tokens)
            with self.subTest(entrypoint=entrypoint):
                self.assertNotIn("{{EDGAR_", rendered)
                self.assertIn('--edgar-vault-theme:"magical-girl-v2-2.0.0"', rendered.replace(" ", ""))

    def test_theme_targets_real_vault_dom_and_avoids_generic_button_skin(self):
        scss = (THEME / "user.vaultwarden.scss.hbs").read_text(encoding="utf-8")
        self.assertIn("tr[appvaultcipherrow]", scss)
        self.assertIn("#bit-side-nav", scss)
        self.assertIn('#bit-side-nav[style*="width: 18.5rem"]', scss)
        self.assertIn("app-vault-header h1", scss)
        self.assertIn('button[bitbuttontype="primary"]', scss)
        self.assertIsNone(re.search(r"(?m)^button\s*\{", scss))

    def test_admin_preserves_functional_contract(self):
        admin = (THEME / "admin.base.hbs").read_text(encoding="utf-8")
        for needle in (
            'id="bd-theme"',
            'data-bs-theme-value="light"',
            'data-bs-theme-value="dark"',
            'data-bs-theme-value="auto"',
            '{{> (lookup this "page_content") }}',
            'src="{{urlpath}}/vw_static/bootstrap.bundle.js"',
            'href="{{urlpath}}/admin/users/overview"',
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, admin)

    def test_sample_has_all_views_and_no_external_runtime_dependencies(self):
        sample = (DS / "sample.html").read_text(encoding="utf-8")
        for view in ("login", "vault", "detail", "admin", "mobile"):
            self.assertIn(f'id="view-{view}"', sample)
        self.assertNotRegex(sample, r"<script[^>]+src=")
        self.assertNotRegex(sample, r"<link[^>]+rel=[\"']stylesheet")
        for asset in re.findall(r'(?:src|href)="(assets/[^"]+)"', sample):
            with self.subTest(asset=asset):
                self.assertTrue((DS / asset).is_file())


if __name__ == "__main__":
    unittest.main()
