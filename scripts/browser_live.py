"""Real Chromium regression checks. Run from the repository with Playwright installed."""
import csv
from datetime import date, timedelta
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
from harness import ServerCase

out = Path("browser-evidence")
errors = []
def check(g, s):
    import time
    pending=set()
    g.on("request",lambda r:pending.add(r) if r.resource_type in ("fetch","xhr") else None)
    for event in ("requestfinished","requestfailed"):g.on(event,lambda r:pending.discard(r))
    def settle():
        start=time.time()
        g.wait_for_timeout(400)
        while pending and time.time()-start<75:g.wait_for_timeout(150)
    def loc(selector):
        return g.locator(selector).first
    def click(selector):
        loc(selector).click()
        settle()
    def snap(name):
        loc(".wf-banner h2").wait_for()
        assert g.locator(".wf-banner").count()==1
        assert g.locator('a[aria-current="page"]').count()>=1
        assert loc("h1").inner_text().strip()
        settle()
        g.evaluate("window.scrollTo({top:0,behavior:'instant'})")
        assert loc(".wf-banner").bounding_box()["y"] >= 0
        g.screenshot(path=out/(name+".png"))
        g.set_viewport_size({"width":390,"height":844})
        assert g.evaluate("document.documentElement.scrollWidth<=innerWidth"),name
        assert loc(".wf-banner").is_visible()
        g.set_viewport_size({"width":1440,"height":900})
        print(name, g.title(), g.url.split("/")[-1], flush=True)
    g.on("pageerror", lambda e: errors.append(str(e)))
    g.set_default_timeout(85000)
    g.goto(s.base)
    loc(".bt-kpis").wait_for()
    for page,selector in zip("overview assets lineage recall ledger quality lab".split(),
                             [".bt-kpis","#bt-q","#bt-go-asset","#bt-recall-form","#bt-ledger-filters","text=DQ-001","text=System & data model"]):
        click('[data-route="'+page+'"]')
        loc(selector).wait_for()
        if page=="assets":
            loc("#bt-q").fill("PACK-1001")
            click('button[form="bt-asset-filters"]')
            settle()
            assert "PACK-1001" in loc("main").inner_text()
        if page=="recall":
            loc("#bt-scope").select_option("batch")
            loc("#bt-scope-value").fill("NC-2024-W03")
            click('button[form="bt-recall-form"]')
            loc("text=VEH-2048").wait_for()
        snap(page)
        if page=="quality":
            click("#wf-review")
            assert g.evaluate("document.activeElement.classList.contains('bt-panel')")
        if page=="ledger":
            loc("#bt-event-q").fill("PACK-1001")
            click('button[form="bt-ledger-filters"]')
            loc("#bt-event-results tbody").wait_for()
            assert "PACK-1001" in loc("#bt-event-results").inner_text()
        if page=="lab":
            tabs=g.locator('[role=tab]').evaluate_all('nodes=>nodes.map(n=>n.id)')
            assert len(tabs)==8
            for tab in tabs:
                click('#'+tab)
                loc('#'+tab+'[aria-selected=true]').wait_for()
                settle()
                body=loc('#labBody').inner_text().strip()
                assert len(body)>25,body
                print(tab,body[:36])
                if tab=="tab-sql":
                    for action in ("runsql","explain"):
                        with g.expect_response("**/api/sql") as sql:
                            click('[data-act="'+action+'"]')
                        assert sql.value.status==200,sql.value.text()
    click('a[href="/nexus.html"]')
    for page in "overview registry recall audit architecture".split():
        click('.nav a[href="#/'+page+'"]')
        loc('a[aria-current="page"][href="#/'+page+'"]').wait_for()
        if page=="overview":
            assert "22" in loc(".kpis").inner_text()
            assert g.locator(".bar rect").count()==4
            click("#refresh")
            loc(".kpis").wait_for()
        if page=="registry":
            loc("[name=q]").fill("PACK-1001")
            click("#find button")
            loc("text=1–1 of 1").wait_for()
            with g.expect_download() as download:
                click("a[download]")
            with download.value.path().open(encoding="utf-8-sig") as f:
                assert [r["asset_code"] for r in csv.DictReader(f)]==["PACK-1001"]
            print("PASS filtered CSV")
        if page=="recall":
            loc("[name=batch]").fill("NC-2024-W03")
            click(".top button")
            loc("#export").wait_for()
            assert "VEH-2048" in loc("tbody").inner_text()
        if page=="audit":
            click("#verify")
            loc("text=Chain valid").wait_for()
        if page in ("recall","audit"):
            with g.expect_download() as download:
                click("#export")
            data=json.loads(download.value.path().read_bytes())
            if page=="audit":
                assert data["ok"] and data["checked"]==15
            else:
                assert data["counts"]["affected_total"]==5
            print("PASS",page,"JSON")
        snap("n-"+page)
        if page=="recall":
            loc("[name=direction]").select_option("down")
            loc("[name=mode]").select_option("AS_OF")
            loc("[name=as_of]").fill("2025-06-01")
            click("#trace button")
            loc("#export").wait_for()
            assert loc("[name=direction]").input_value()=="down"
            assert "2025-06-01" in loc(".focus").inner_text()
            loc("[name=batch]").fill("BT-NO-SUCH-BATCH")
            click("#trace button")
            loc("[role=alert]").wait_for()
            assert not g.locator("#export").count()
            print("PASS dated trace and failed trace clears prior results")
    print("PASS 12 design banners, active navigation and 390px width checks")
    g.goto(s.base+"/#/overview")
    for role,title in [("U-MFR","Assembly and inventory"),("U-SVC","Fleet health and servicing"),("U-REC","Second-life and material recovery"),("U-AUD","Integrity and trace review")]:
        loc("#actor").select_option(role)
        loc("text="+title).wait_for()
    loc("#actor").select_option("U-SVC")
    g.goto(s.base+"/#/lineage/PACK-1001")
    loc("text=Assembly hierarchy (BOM)").wait_for()
    click('[data-bt-action="passport"]')
    loc("text=Digital battery passport").wait_for()
    with g.expect_download() as passport_download:
        click("#bt-dialog-submit")
    passport=json.loads(passport_download.value.path().read_bytes())
    assert passport["asset"]["asset_code"]=="PACK-1001"
    assert passport["passport_history"]
    print("PASS role dashboards, BOM and passport download")
    g.goto(s.base+"/nexus.html#/architecture")
    loc('a[href="/#/lab"]').wait_for()

    click('a[href="/#/lab"]')
    click('[data-route="overview"]')
    loc("#actor").select_option("U-SVC")
    click('[data-bt-action="event"]')
    loc('#dlg [name=asset_code]').fill("PACK-1001")
    loc('#dlg [name=event_type]').select_option("INSPECTED")
    loc('#dlg [name=location]').fill("VIT lab")
    with g.expect_response("**/api/events") as response:
        click("#bt-dialog-submit")
    assert response.value.status==201,response.value.text()
    assert s.get("/api/audit/verify")[1]["checked"]==16
    print("PASS event write and chain length 15 to 16")
    for route,action,endpoint,values in [
        ("overview","diagnostic","diagnostics",dict(asset_code="PACK-1001",state_of_health_pct="94.2",cycle_count="210")),
        ("overview","transfer","transfers",dict(child_code="MOD-1001-B",new_parent_code="PACK-5001",reason="Lab transfer",effective_date=(date.today()-timedelta(days=1)).isoformat())),
        ("quality","close-link","relationships/close",dict(valid_to="2024-11-20",reason="Lab correction to old link"))]:
        click('[data-route="'+route+'"]')
        click('[data-bt-action="'+action+'"]')
        if action=="close-link":
            loc('#dlg [name=relationship_id]').select_option("8")
        for name,value in values.items():
            control = loc('#dlg [name='+name+']')
            if control.evaluate("(node) => node.tagName") == "SELECT":
                control.select_option(value)
            else:
                control.fill(value)
        with g.expect_response("**/api/"+endpoint) as post:
            click("#bt-dialog-submit")
        assert post.value.status==201,post.value.text()
        loc("#dlg").wait_for(state="hidden")
        print("PASS",endpoint,post.value.status)
        settle()
    assert s.get("/api/audit/verify")[1]["ok"]
    assert len(s.get("/api/issues")[1])==1
    loc("text=1 high priority").wait_for()
    g.goto(s.base+"/#/lineage/PACK-1001")
    loc(".wf-banner").wait_for()
    settle()
    assert "94.2% SoH" in loc(".wf-banner").inner_text()
    assert "MOD-1001-B" not in loc(".bt-table").inner_text()
    print("PASS live severity, diagnostic and placement updates")
    g.goto(s.base+"/nexus.html")
    g.set_viewport_size({"width":390,"height":844})
    for page in "overview registry recall audit architecture".split():
        click('.nav a[href="#/'+page+'"]')
        loc('a[aria-current="page"][href="#/'+page+'"]').wait_for()
        assert g.evaluate("document.documentElement.scrollWidth<=innerWidth"),page
    print("PASS five mobile width checks")
    g.set_viewport_size({"width":1440,"height":900})
    g.goto(s.base+"/#/overview")
    for role,code,kind,expected in [("U-SVC","PACK-1001","REPURPOSED","SECOND_LIFE"),("U-REC","PACK-5001","RECYCLED","RECYCLED")]:
        loc("#actor").select_option(role)
        settle()
        click('[data-bt-action="event"]')
        loc('#dlg [name=asset_code]').fill(code)
        loc('#dlg [name=event_type]').select_option(kind)
        loc('#dlg [name=location]').fill("VIT lab")
        with g.expect_response("**/api/events") as post:
            click("#bt-dialog-submit")
        assert post.value.status==201,post.value.text()
        loc("#dlg").wait_for(state="hidden")
        record=s.get("/api/lineage/"+code)[1]
        assert record["asset"]["status"]==expected
        assert record["passport_history"][0]["status"]==("ACTIVE" if role=="U-SVC" else "CLOSED")
        print("PASS",kind,code,expected)
        settle()
    assert s.get("/api/audit/verify")[1]["ok"]
    assert not errors,errors
    print("PASS no uncaught page errors")

if __name__=="__main__":
    if len(sys.argv)>1:
        out = Path(sys.argv[1])
    out.mkdir(exist_ok=True)
    ServerCase.setUpClass()
    try:
        with sync_playwright() as p:
            b=p.chromium.launch()
            print("Chromium",b.version)
            g=b.new_page(viewport={"width":1440,"height":900})
            try:
                check(g,ServerCase())
            except Exception:
                print(errors,g.locator("body").inner_text()[-500:])
                g.screenshot(path=out/"failure.png")
                raise
            finally:
                b.close()
    finally:
        ServerCase.tearDownClass()
