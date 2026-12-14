#!/usr/bin/env python3
"""Run a disposable local browser smoke test against the preview API harness.

This is a UI check only. tests/preview/index.html has mocked API responses and
must never be confused with or deployed as the real BatteryTrace backend.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

PREVIEW = Path(__file__).resolve().parents[1] / 'tests' / 'preview' / 'index.html'
CSS = Path(__file__).resolve().parents[1] / 'static' / 'redesign.css'
JS = Path(__file__).resolve().parents[1] / 'static' / 'redesign.js'
errors = []
checks = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1440, 'height': 1000})
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('console', lambda msg: errors.append('console: ' + msg.text) if msg.type == 'error' else None)
    html = PREVIEW.read_text(encoding='utf-8')
    html = html.replace('<link rel="stylesheet" href="../../static/redesign.css">', '<style>' + CSS.read_text(encoding='utf-8') + '</style>')
    html = html.replace('<script src="../../static/redesign.js"></script>', '<script>' + JS.read_text(encoding='utf-8') + '</script>')
    page.set_content(html, wait_until='load')
    page.wait_for_selector('.bt-kpis')
    checks.append(('overview renders', page.locator('.bt-kpis').count() == 1))
    checks.append(('overview shows actual summary count', page.get_by_text('Tracked assets').count() == 1 and page.get_by_text('22', exact=True).count() >= 1))

    routes = [
        ('assets', '#/assets', '.bt-table'),
        ('lineage', '#/lineage/PACK-1001', '.bt-asset-hero'),
        ('recall', '#/recall?batch=NC-2024-W03', '#bt-recall-form'),
        ('ledger', '#/ledger', '#bt-ledger-filters'),
        ('quality', '#/quality', 'DQ-001'),
        ('lab', '#/lab', 'System & data model')
    ]
    for name, hash_value, selector in routes:
        page.evaluate('(h) => { location.hash = h; }', hash_value)
        page.wait_for_timeout(160)
        if name == 'quality':
            page.wait_for_selector('text=DQ-001')
            ok = page.get_by_text('DQ-001').count() > 0 and page.get_by_text('DQ-002').count() > 0
        elif name == 'lab':
            ok = page.get_by_text('System & data model').count() > 0
        else:
            ok = page.locator(selector).count() > 0
        checks.append((name + ' route renders', ok))

    page.evaluate("location.hash = '#/overview'")
    page.wait_for_selector('[data-bt-action="event"]')
    page.locator('[data-bt-action="event"]').first.click()
    checks.append(('event dialog opens', page.locator('#dlg[open]').count() == 1))
    page.locator('[data-bt-action="close-dialog"]').first.click()

    # Role selector permissions: auditor still has safe recall and verification shortcuts.
    page.evaluate("S.user='U-AUD'; route()")
    page.wait_for_timeout(100)
    checks.append(('auditor role renders without write buttons', page.locator('[data-bt-action="event"]').count() == 0))

    overflows = {}
    for width in [1440, 1024, 768, 390, 360]:
        page.set_viewport_size({'width': width, 'height': 900})
        page.wait_for_timeout(80)
        overflows[width] = page.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth')
    checks.append(('responsive no horizontal overflow', not any(overflows.values())))

    print('CHECKS')
    for name, ok in checks:
        print(('PASS' if ok else 'FAIL'), name)
    print('OVERFLOW', overflows)
    print('BROWSER_ERRORS', errors)
    browser.close()

if not all(ok for _, ok in checks) or errors:
    raise SystemExit(1)
