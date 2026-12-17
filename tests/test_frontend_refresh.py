"""Static contract tests for the BatteryTrace frontend refresh.

These tests deliberately verify that the new layer binds to the existing API and
seeded role IDs. They do not replace browser-level acceptance testing.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class FrontendRefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.js = (ROOT / "static" / "redesign.js").read_text(encoding="utf-8")
        cls.css = (ROOT / "static" / "redesign.css").read_text(encoding="utf-8")

    def test_refresh_loads_after_existing_application(self):
        self.assertIn('/static/app.js', self.index)
        self.assertIn('/static/redesign.js', self.index)
        self.assertLess(self.index.index('/static/app.js'), self.index.index('/static/redesign.js'))
        self.assertIn('/static/redesign.css', self.index)
        self.assertLess(self.index.index('/static/app.css'), self.index.index('/static/redesign.css'))

    def test_all_main_workflows_are_overridden(self):
        for route in ('overview', 'assets', 'lineage', 'recall', 'ledger', 'quality'):
            self.assertRegex(self.js, rf'PAGES\.{route}\s*=')
        for endpoint in (
            '/api/summary', '/api/assets', '/api/lineage/', '/api/recall',
            '/api/events', '/api/issues', '/api/rules', '/api/audit/verify'
        ):
            self.assertIn(endpoint, self.js)

    def test_mutation_buttons_use_existing_server_contract(self):
        for endpoint in ('/api/events', '/api/diagnostics', '/api/transfers', '/api/relationships/close'):
            self.assertIn(endpoint, self.js)
        self.assertIn("replace('T', ' ')", self.js)  # datetime-local to server's accepted format

    def test_dashboard_has_no_known_fallback_metrics(self):
        for value in ('94.8%', '95.4%', '49.8 kg', "|| 4)", "|| 2)"):
            self.assertNotIn(value, self.js)

    def test_seeded_role_ids_not_old_aliases(self):
        for role_id in ('U-MFR', 'U-SVC', 'U-REC', 'U-AUD'):
            self.assertIn(role_id, (ROOT / 'docs' / 'FIGMA_HANDOFF.md').read_text(encoding='utf-8') + self.js + self.index)
        self.assertNotIn('U-MFG', self.js)
        self.assertNotIn('U-REG', self.js)

    def test_guided_quality_repairs_require_explicit_historical_intent(self):
        self.assertIn("['DQ-002','DQ-006']", self.js)
        self.assertIn('data.correct_history = historical', self.js)
        self.assertIn('bt-correction-boundary', self.js)

    def test_restored_workflows_are_wired_to_real_records(self):
        for marker in ('roleDashboard(packs, summary, user, assets)', 'assemblyPanel(d)',
                       'passportDialog(await api(', 'collectAssets(', 'data-preset-child',
                       'recycled_lithium_pct', 'raw_material_kg_co2e'):
            self.assertIn(marker, self.js)

    def test_escape_function_used_for_rendered_api_data(self):
        self.assertIn('const safe = value => esc(', self.js)
        self.assertGreaterEqual(self.js.count('safe('), 35)

    def test_responsive_breakpoints_and_keyboard_focus_styles(self):
        self.assertIn('@media(max-width:760px)', self.css)
        self.assertIn('@media(max-width:420px)', self.css)
        self.assertIn('focus', self.css)
        self.assertIn('aria-label', self.index)


    def test_refresh_markup_avoids_inline_style_attributes(self):
        self.assertNotRegex(self.js, r"\sstyle\s*=")
        self.assertNotRegex(self.index, r"<button[^>]+bt-avatar")


if __name__ == '__main__':
    unittest.main(verbosity=2)
