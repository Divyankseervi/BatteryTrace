"""Public graph and workspace round trip. Use an isolated synthetic workspace."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1].rstrip("/")
out = Path(sys.argv[2] if len(sys.argv)>2 else "browser-evidence")
out.mkdir(exist_ok=True)
headers = {"Origin":url,"X-Demo-User":"U-SVC"}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":1440,"height":900})
    page.set_default_timeout(90000)
    errors = []
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto(url+"/#/lab")
    page.locator("#actor").select_option("U-AUD")
    page.locator("#tab-neo4j").click()
    page.get_by_text("Connected to Neo4j",exact=False).first.wait_for()
    print("PASS",page.locator("#labBody .notice").first.inner_text())
    with page.expect_response("**/api/neo4j/sync") as sync:
        page.locator('[data-act="neo4jsync"]').click()
    data = sync.value.json()
    assert data["synced_assets"]==22 and data["synced_relationships"]==14
    print("PASS projected",data["synced_assets"],"assets and",data["synced_relationships"],"relationships")
    for code,direction,target in [("PACK-1001","down","CELL-1001-A1"),("CELL-1001-A1","up","VEH-2048")]:
        page.fill("#neoCode",code)
        page.select_option("#neoDir",direction)
        with page.expect_response("**/api/neo4j/lineage/**") as trace:
            page.locator('[data-act="neo4jtrace"]').click()
        paths=trace.value.json()["paths"]
        assert any(r["path"][-1]==target for r in paths)
        page.locator("#neo4jOut").get_by_text(target,exact=False).first.wait_for()
        print("PASS",direction,code,len(paths),"paths to include",target)
        if direction=="down":
            page.locator("#labBody").evaluate("el=>el.scrollIntoView({block:'start',behavior:'instant'})")
            page.screenshot(path=out/"graph.png")
    assert page.request.post(url+"/api/neo4j/sync",headers=headers,data={}).status==403
    print("PASS service role denied graph sync")
    page.set_viewport_size({"width":390,"height":844})
    page.click("#workspaceKey")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    with page.expect_download() as download:
        page.click("#keyDownload")
    keyfile = download.value.path()
    assert keyfile.stat().st_size==108
    page.locator("#keyDialog form button").click()
    res = page.request.post(url+"/api/events",headers=headers,data=dict(asset_code="PACK-1001",event_type="INSPECTED",event_at="2026-12-16",organization="VIT",location="VIT lab"))
    assert res.status==201,res.status
    saved=page.request.get(url+"/api/audit/verify").json()
    assert saved["checked"]==16 and saved["ok"]
    fresh=browser.new_page()
    fresh.goto(url)
    assert fresh.request.get(url+"/api/audit/verify").json()["checked"]==15
    assert fresh.request.post(url+"/api/workspace/restore",headers=headers,data={"key":"invalid"}).status==400
    fresh.click("#workspaceKey")
    fresh.set_input_files("#keyFile",keyfile)
    with fresh.expect_navigation():
        fresh.click("#keyRestore")
    assert fresh.request.get(url+"/api/audit/verify").json()==saved
    print("PASS recovery file created before write restored latest audit hash in clean browser, invalid key rejected")
    assert not errors,errors
    browser.close()
