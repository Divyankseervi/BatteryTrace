"""Smoke checks for the additive Nexus read-only console.

The shared ServerCase starts a real server with an isolated throw-away SQLite database.
"""
import unittest
from pathlib import Path
from harness import ServerCase

ROOT = Path(__file__).resolve().parents[1]


class NexusRoutingTests(ServerCase):
    def test_nexus_html_served_with_strict_csp(self):
        status, html, headers = self.get('/nexus.html')
        self.assertEqual(status, 200)
        self.assertIn('BatteryTrace Nexus', html)
        self.assertIn('/static/nexus.js', html)
        self.assertIn("script-src 'self'", headers.get('Content-Security-Policy', ''))
        self.assertNotIn('<script>', html)

    def test_nexus_assets_are_served_as_correct_types(self):
        status, js, headers = self.get('/static/nexus.js')
        self.assertEqual(status, 200)
        self.assertIn('application/javascript', headers.get('Content-Type', ''))
        self.assertIn("api('/api/summary')", js)
        self.assertNotIn('style=', js)
        status, css, headers = self.get('/static/nexus.css')
        self.assertEqual(status, 200)
        self.assertIn('text/css', headers.get('Content-Type', ''))
        self.assertIn('color-scheme:dark', css)

    def test_nexus_contract_matches_actual_data(self):
        status, summary, _ = self.get('/api/summary')
        self.assertEqual(status, 200)
        self.assertIsInstance(summary['assets'], int)
        self.assertIn('by_status', summary)
        self.assertIn('audit', summary)
        status, assets, _ = self.get('/api/assets?limit=8')
        self.assertEqual(status, 200)
        self.assertLessEqual(len(assets['items']), 8)
        self.assertEqual(assets['total'], summary['assets'])
        status, chain, _ = self.get('/api/audit/verify')
        self.assertEqual(status, 200)
        self.assertIsInstance(chain, dict)

    def test_missing_static_files_stay_inaccessible(self):
        status, payload, _ = self.get('/static/../db.py')
        self.assertNotEqual(status, 200)


if __name__ == '__main__':
    unittest.main()
