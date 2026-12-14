#!/usr/bin/env python3
"""Generate the editable multi-page diagrams.net source for BatteryTrace."""
from __future__ import annotations
from pathlib import Path
from xml.etree import ElementTree as ET

OUT = Path(__file__).resolve().parents[1] / 'diagrams' / 'BatteryTrace_Product_and_Engineering.drawio'


def page(name, nodes, edges, width=1650, height=950):
    dg = ET.Element('diagram', {'id': name.lower().replace(' ', '-').replace('&', 'and'), 'name': name})
    model = ET.SubElement(dg, 'mxGraphModel', {'dx': '1650', 'dy': '950', 'grid': '1', 'gridSize': '10', 'guides': '1', 'tooltips': '1', 'connect': '1', 'arrows': '1', 'fold': '1', 'page': '1', 'pageScale': '1', 'pageWidth': str(width), 'pageHeight': str(height), 'math': '0', 'shadow': '0'})
    root = ET.SubElement(model, 'root')
    ET.SubElement(root, 'mxCell', {'id': '0'})
    ET.SubElement(root, 'mxCell', {'id': '1', 'parent': '0'})
    for i, n in enumerate(nodes, start=2):
        ident = str(n.get('id', i))
        style = n.get('style', 'rounded=1;whiteSpace=wrap;html=0;fillColor=#FFFFFF;strokeColor=#CBD5E1;fontColor=#152336;fontSize=15;spacing=10;arcSize=12;')
        cell = ET.SubElement(root, 'mxCell', {'id': ident, 'value': n['label'], 'style': style, 'vertex': '1', 'parent': '1'})
        ET.SubElement(cell, 'mxGeometry', {'x': str(n['x']), 'y': str(n['y']), 'width': str(n['w']), 'height': str(n['h']), 'as': 'geometry'})
    for j, e in enumerate(edges, start=100):
        ident = str(e.get('id', j))
        style = e.get('style', 'edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=0;strokeColor=#718096;strokeWidth=2;endArrow=block;endFill=1;')
        cell = ET.SubElement(root, 'mxCell', {'id': ident, 'value': e.get('label', ''), 'style': style, 'edge': '1', 'parent': '1', 'source': str(e['s']), 'target': str(e['t'])})
        ET.SubElement(cell, 'mxGeometry', {'relative': '1', 'as': 'geometry'})
    return dg

NAVY = 'rounded=1;whiteSpace=wrap;html=0;fillColor=#14263C;strokeColor=#14263C;fontColor=#FFFFFF;fontSize=16;fontStyle=1;spacing=12;arcSize=12;'
GREEN = 'rounded=1;whiteSpace=wrap;html=0;fillColor=#EAF5F1;strokeColor=#78A995;fontColor=#214F40;fontSize=14;spacing=10;arcSize=12;'
BLUE = 'rounded=1;whiteSpace=wrap;html=0;fillColor=#EDF4FD;strokeColor=#86A8D4;fontColor=#264D7E;fontSize=14;spacing=10;arcSize=12;'
AMBER = 'rounded=1;whiteSpace=wrap;html=0;fillColor=#FFF5E6;strokeColor=#D3AE73;fontColor=#78551F;fontSize=14;spacing=10;arcSize=12;'
RED = 'rounded=1;whiteSpace=wrap;html=0;fillColor=#FFF0EF;strokeColor=#D18A83;fontColor=#8D3F3A;fontSize=14;spacing=10;arcSize=12;'
GREY = 'rounded=1;whiteSpace=wrap;html=0;fillColor=#F4F6F8;strokeColor=#C9D2DB;fontColor=#43566A;fontSize=13;spacing=10;arcSize=12;'
DASH = 'edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=0;strokeColor=#9AA7B5;strokeWidth=2;dashed=1;endArrow=block;endFill=1;'
SOLID = 'edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=0;strokeColor=#5F7E75;strokeWidth=2;endArrow=block;endFill=1;'

pages = []

# 1. Product system context
nodes = [
 {'id':2,'label':'BatteryTrace\nEvidence-aware battery lifecycle intelligence','x':590,'y':330,'w':440,'h':150,'style':NAVY},
 {'id':3,'label':'Manufacturer\nRegister identity\nAssemble and issue passport','x':80,'y':100,'w':280,'h':145,'style':GREEN},
 {'id':4,'label':'Service organisation\nInspect history\nRecord health and repair','x':80,'y':350,'w':280,'h':145,'style':BLUE},
 {'id':5,'label':'Recycler / second life\nAssess history\nRepurpose or recycle','x':80,'y':600,'w':280,'h':145,'style':AMBER},
 {'id':6,'label':'Auditor / evaluator\nInspect events\nReview rules and hashes','x':1280,'y':350,'w':280,'h':145,'style':GREY},
 {'id':7,'label':'Asset registry + passport history','x':600,'y':100,'w':420,'h':90,'style':GREEN},
 {'id':8,'label':'Temporal lineage + recall analysis','x':600,'y':610,'w':420,'h':90,'style':BLUE},
 {'id':9,'label':'Event ledger + data quality','x':1110,'y':610,'w':360,'h':90,'style':AMBER},
 {'id':10,'label':'Guardrails\nSynthetic starter data\nDemo roles ≠ authentication\nRecorded links ≠ complete truth','x':1110,'y':100,'w':360,'h':150,'style':RED},
]
edges = [{'s':3,'t':2,'style':SOLID},{'s':4,'t':2,'style':SOLID},{'s':5,'t':2,'style':SOLID},{'s':6,'t':2,'style':DASH},{'s':7,'t':2,'style':SOLID},{'s':2,'t':8,'style':SOLID},{'s':2,'t':9,'style':SOLID},{'s':10,'t':2,'style':DASH}]
pages.append(page('01 Product context', nodes, edges))

# 2. Application architecture
nodes = [
 {'id':2,'label':'Browser workspace\nOverview · Assets · Lineage\nRecall · Ledger · Quality · SQL Lab','x':70,'y':320,'w':280,'h':180,'style':NAVY},
 {'id':3,'label':'Python standard-library HTTP server\n127.0.0.1:8000\nRoutes · JSON · Static assets · Security headers','x':430,'y':320,'w':330,'h':180,'style':BLUE},
 {'id':4,'label':'Application services\nTransactions · Read models\nValidation · Pagination · Exports','x':850,'y':160,'w':300,'h':150,'style':GREEN},
 {'id':5,'label':'Domain rules\nLifecycle state machine\nRole-event matrix · Hierarchy','x':850,'y':365,'w':300,'h':150,'style':AMBER},
 {'id':6,'label':'SQLite authoritative store\nAsset · Passport · Relationships\nLifecycleEvent · TestResult\nCarbonFootprint · CriticalMinerals','x':1280,'y':320,'w':300,'h':190,'style':NAVY},
 {'id':7,'label':'Database enforcement\nCHECK / UNIQUE / FK\nTriggers · indexes · views','x':1280,'y':600,'w':300,'h':125,'style':GREEN},
 {'id':8,'label':'audit.py\nSHA-256 hash chain\nAppend-only ledger checks','x':850,'y':620,'w':300,'h':125,'style':BLUE},
 {'id':9,'label':'Optional Neo4j read projection\nSQLite remains authoritative\nNot required for local startup','x':430,'y':620,'w':330,'h':125,'style':GREY},
 {'id':10,'label':'Local prototype boundary\nNo account authentication\nNo tenant isolation\nNo external evidence attestation','x':70,'y':620,'w':280,'h':125,'style':RED},
]
edges=[{'s':2,'t':3,'style':SOLID},{'s':3,'t':4,'style':SOLID},{'s':3,'t':5,'style':SOLID},{'s':4,'t':6,'style':SOLID},{'s':5,'t':6,'style':SOLID},{'s':6,'t':7,'style':SOLID},{'s':4,'t':8,'style':SOLID},{'s':6,'t':9,'style':DASH},{'s':10,'t':2,'style':DASH}]
pages.append(page('02 System architecture',nodes,edges))

# 3. Passport lifecycle
nodes=[
 {'id':2,'label':'Asset registered\nUnique asset_code','x':70,'y':300,'w':230,'h':110,'style':BLUE},
 {'id':3,'label':'Passport v1\nACTIVE','x':380,'y':300,'w':220,'h':110,'style':GREEN},
 {'id':4,'label':'Lifecycle transition\nREPURPOSED','x':690,'y':300,'w':230,'h':110,'style':AMBER},
 {'id':5,'label':'Passport v1\nSUPERSEDED','x':1030,'y':155,'w':220,'h':110,'style':GREY},
 {'id':6,'label':'Passport v2\nACTIVE\nprevious_passport_id → v1','x':1030,'y':420,'w':260,'h':125,'style':GREEN},
 {'id':7,'label':'Lifecycle transition\nRECYCLED','x':1330,'y':300,'w':220,'h':110,'style':RED},
 {'id':8,'label':'Passport v2\nCLOSED','x':1330,'y':570,'w':220,'h':110,'style':GREY},
 {'id':9,'label':'Database guarantees\nOne active passport per asset\nUnique (asset, version)\nPredecessor must be same asset and earlier version','x':370,'y':600,'w':560,'h':150,'style':NAVY},
]
edges=[{'s':2,'t':3,'style':SOLID},{'s':3,'t':4,'style':SOLID},{'s':4,'t':5,'style':SOLID},{'s':4,'t':6,'style':SOLID},{'s':6,'t':7,'style':SOLID},{'s':7,'t':8,'style':SOLID},{'s':9,'t':3,'style':DASH}]
pages.append(page('03 Problem 1 passport versioning',nodes,edges))

# 4. Temporal lineage
nodes=[
 {'id':2,'label':'Example: a module is moved from Pack A to Pack B','x':80,'y':80,'w':650,'h':80,'style':NAVY},
 {'id':3,'label':'Pack A contains Module M\nvalid_from: 2024-01-01\nvalid_to: 2025-03-01','x':120,'y':300,'w':350,'h':140,'style':BLUE},
 {'id':4,'label':'Pack B contains Module M\nvalid_from: 2025-03-01\nvalid_to: NULL (open)','x':1000,'y':300,'w':350,'h':140,'style':GREEN},
 {'id':5,'label':'Transfer operation\nClose old link + open new link\nSingle transaction','x':590,'y':300,'w':260,'h':140,'style':AMBER},
 {'id':6,'label':'CURRENT\nOnly open links','x':120,'y':600,'w':260,'h':100,'style':GREEN},
 {'id':7,'label':'AS_OF 2024-09-01\nPack A is the parent','x':500,'y':600,'w':300,'h':100,'style':BLUE},
 {'id':8,'label':'ALL\nBoth historical and current links','x':1000,'y':600,'w':350,'h':100,'style':GREY},
 {'id':9,'label':'Interval convention: [valid_from, valid_to)\nStart inclusive; end exclusive. New overlapping parent periods are rejected.','x':400,'y':780,'w':700,'h':85,'style':NAVY},
]
edges=[{'s':3,'t':5,'style':SOLID},{'s':5,'t':4,'style':SOLID},{'s':9,'t':6,'style':DASH},{'s':9,'t':7,'style':DASH},{'s':9,'t':8,'style':DASH}]
pages.append(page('04 Problem 2 temporal lineage',nodes,edges))

# 5. Recall path
nodes=[
 {'id':2,'label':'Production batch\nNC-2024-W03','x':60,'y':360,'w':230,'h':100,'style':NAVY},
 {'id':3,'label':'CELL-1001-A1','x':400,'y':220,'w':210,'h':90,'style':BLUE},
 {'id':4,'label':'CELL-1001-A2','x':400,'y':500,'w':210,'h':90,'style':BLUE},
 {'id':5,'label':'MOD-1001-A','x':740,'y':360,'w':220,'h':100,'style':GREEN},
 {'id':6,'label':'PACK-1001','x':1080,'y':360,'w':220,'h':100,'style':GREEN},
 {'id':7,'label':'VEH-2048','x':1400,'y':360,'w':210,'h':100,'style':AMBER},
 {'id':8,'label':'Trace parameters\nUPSTREAM / DOWNSTREAM\nCURRENT / AS_OF / ALL\nMaximum depth 1–12','x':60,'y':70,'w':380,'h':180,'style':GREY},
 {'id':9,'label':'Warnings and boundaries\nMissing parent / host\nConflicting parents\nHistorical link\nDepth truncation\nRecorded links only','x':1080,'y':650,'w':430,'h':180,'style':RED},
]
edges=[{'s':2,'t':3,'style':SOLID},{'s':2,'t':4,'style':SOLID},{'s':3,'t':5,'style':SOLID},{'s':4,'t':5,'style':SOLID},{'s':5,'t':6,'style':SOLID},{'s':6,'t':7,'style':SOLID},{'s':8,'t':2,'style':DASH},{'s':9,'t':6,'style':DASH}]
pages.append(page('05 Problem 3 recall tracing',nodes,edges))

# 6. Hash chain
nodes=[
 {'id':2,'label':'Genesis hash\n0000…0000','x':70,'y':340,'w':210,'h':100,'style':GREY},
 {'id':3,'label':'Event 1 canonical fields\nasset · type · date · actor\nevidence · notes','x':370,'y':285,'w':260,'h':150,'style':BLUE},
 {'id':4,'label':'SHA-256\nH1 = hash(H0 | fields1)','x':720,'y':340,'w':240,'h':100,'style':GREEN},
 {'id':5,'label':'Event 2 canonical fields\nasset · type · date · actor\nevidence · notes','x':1050,'y':285,'w':260,'h':150,'style':BLUE},
 {'id':6,'label':'SHA-256\nH2 = hash(H1 | fields2)','x':1370,'y':340,'w':240,'h':100,'style':GREEN},
 {'id':7,'label':'Verify chain\nRecompute in event order\nFind first broken predecessor or digest','x':560,'y':610,'w':500,'h':150,'style':NAVY},
 {'id':8,'label':'Honest limits\nDoes not prove truth at entry\nAdmin can rebuild DB\nTail truncation needs external anchor','x':1160,'y':610,'w':390,'h':150,'style':RED},
]
edges=[{'s':2,'t':4,'style':SOLID},{'s':3,'t':4,'style':SOLID},{'s':4,'t':6,'style':SOLID},{'s':5,'t':6,'style':SOLID},{'s':6,'t':7,'style':SOLID},{'s':8,'t':7,'style':DASH}]
pages.append(page('06 Problem 4 event integrity',nodes,edges))

# 7. Data quality
nodes=[
 {'id':2,'label':'Legacy or imported records','x':80,'y':340,'w':270,'h':130,'style':NAVY},
 {'id':3,'label':'Seven explicit rules\nDQ-001 passport/status\nDQ-002 multiple parents\nDQ-003 missing passport\nDQ-004 bad version chain\nDQ-005 broken event hash\nDQ-006 overlap history\nDQ-007 event before creation','x':470,'y':230,'w':360,'h':300,'style':BLUE},
 {'id':4,'label':'Finding record\nRule ID + severity\nAsset + detail + evidence\nSuggestion + limitation','x':940,'y':300,'w':300,'h':170,'style':AMBER},
 {'id':5,'label':'Human evidence review','x':1350,'y':100,'w':250,'h':110,'style':GREY},
 {'id':6,'label':'DQ-002 only\nGuided close-link path\nDated correction event','x':1350,'y':330,'w':250,'h':130,'style':GREEN},
 {'id':7,'label':'Other findings\nReview evidence; no generic one-click fix','x':1350,'y':600,'w':250,'h':120,'style':RED},
 {'id':8,'label':'Why the repair is bounded\nThe system does not know the physical truth.\nA user must confirm which link is incorrect.','x':470,'y':650,'w':520,'h':130,'style':NAVY},
]
edges=[{'s':2,'t':3,'style':SOLID},{'s':3,'t':4,'style':SOLID},{'s':4,'t':5,'style':SOLID},{'s':4,'t':6,'style':SOLID},{'s':4,'t':7,'style':SOLID},{'s':8,'t':6,'style':DASH}]
pages.append(page('07 Problem 5 data quality',nodes,edges))

# 8. Data model
nodes=[
 {'id':2,'label':'Asset\nasset_id PK\nasset_code UNIQUE\nasset_type, status, batch_code','x':650,'y':360,'w':330,'h':160,'style':NAVY},
 {'id':3,'label':'Passport\npassport_id PK\nasset_id FK\nversion + status\nprevious_passport_id FK','x':120,'y':100,'w':320,'h':160,'style':GREEN},
 {'id':4,'label':'AssetRelationship\nrelationship_id PK\nparent_asset_id FK\nchild_asset_id FK\nvalid_from / valid_to','x':120,'y':640,'w':340,'h':160,'style':BLUE},
 {'id':5,'label':'LifecycleEvent\nevent_id PK\nasset_id FK\nactor / evidence\nprev_hash / event_hash','x':1110,'y':100,'w':340,'h':160,'style':AMBER},
 {'id':6,'label':'TestResult\ntest_result_id PK\nasset_id FK\nSoH / cycles / telemetry','x':1110,'y':400,'w':340,'h':140,'style':BLUE},
 {'id':7,'label':'AppUser\nuser_id PK\norganisation + role\nDemo identity only','x':650,'y':700,'w':330,'h':130,'style':GREY},
 {'id':8,'label':'CarbonFootprint\ncarbon_id PK\npassport_id FK\nstage totals / class','x':650,'y':100,'w':330,'h':140,'style':GREEN},
 {'id':9,'label':'CriticalMinerals\nmineral_id PK\nasset_id FK\nmineral mass / recycled %','x':1110,'y':680,'w':340,'h':140,'style':GREY},
]
edges=[{'s':2,'t':3,'label':'1 : many','style':SOLID},{'s':2,'t':4,'label':'parent / child','style':SOLID},{'s':2,'t':5,'label':'1 : many','style':SOLID},{'s':2,'t':6,'label':'1 : many','style':SOLID},{'s':7,'t':5,'label':'actor','style':DASH},{'s':3,'t':8,'label':'1 : many','style':DASH},{'s':2,'t':9,'label':'1 : many','style':DASH}]
pages.append(page('08 Entity relationship overview',nodes,edges))

# 9. WBS
nodes=[
 {'id':2,'label':'BatteryTrace Refresh & Product Blueprint','x':590,'y':70,'w':460,'h':90,'style':NAVY},
 {'id':3,'label':'1. Product definition\nProblem analysis\nRequirements and boundaries\nAcceptance criteria','x':80,'y':270,'w':330,'h':170,'style':GREEN},
 {'id':4,'label':'2. Engineering refresh\nDashboard and navigation\nAsset / recall / ledger UX\nError and empty states','x':470,'y':270,'w':330,'h':170,'style':BLUE},
 {'id':5,'label':'3. Validation\nRegression checks\nBrowser acceptance\nResponsive + accessibility review','x':860,'y':270,'w':330,'h':170,'style':AMBER},
 {'id':6,'label':'4. Handoff\nFigma specification\nDraw.io diagrams\nReport and roadmap','x':1250,'y':270,'w':330,'h':170,'style':GREY},
 {'id':7,'label':'Shared integration / peer review\nProposed responsibility split only; confirm actual contribution before submission.','x':450,'y':610,'w':750,'h':120,'style':RED},
]
edges=[{'s':2,'t':3,'style':SOLID},{'s':2,'t':4,'style':SOLID},{'s':2,'t':5,'style':SOLID},{'s':2,'t':6,'style':SOLID},{'s':3,'t':7,'style':DASH},{'s':4,'t':7,'style':DASH},{'s':5,'t':7,'style':DASH},{'s':6,'t':7,'style':DASH}]
pages.append(page('09 Work breakdown structure',nodes,edges))

# 10. Roadmap
nodes=[
 {'id':2,'label':'Phase 0\nLocal prototype + data-honest UI\nThis handoff','x':70,'y':330,'w':240,'h':145,'style':GREEN},
 {'id':3,'label':'Phase 1\nAuthentication + tenant isolation','x':390,'y':330,'w':240,'h':145,'style':BLUE},
 {'id':4,'label':'Phase 2\nEvidence provenance + signed anchors','x':710,'y':330,'w':260,'h':145,'style':AMBER},
 {'id':5,'label':'Phase 3\nManufacturer / BMS / recycler integration','x':1050,'y':330,'w':260,'h':145,'style':GREY},
 {'id':6,'label':'Phase 4\nRecall case management + approval','x':1380,'y':330,'w':250,'h':145,'style':BLUE},
 {'id':7,'label':'Phase 5\nValidated diagnostics / second-life support','x':390,'y':630,'w':320,'h':135,'style':GREEN},
 {'id':8,'label':'Phase 6\nProduction operations, backup, monitoring, security','x':870,'y':630,'w':390,'h':135,'style':NAVY},
 {'id':9,'label':'Gate: never claim live, certified or verified unless identity, source evidence and operational controls support the claim.','x':80,'y':80,'w':1490,'h':100,'style':RED},
]
edges=[{'s':2,'t':3,'style':SOLID},{'s':3,'t':4,'style':SOLID},{'s':4,'t':5,'style':SOLID},{'s':5,'t':6,'style':SOLID},{'s':6,'t':7,'style':DASH},{'s':7,'t':8,'style':SOLID},{'s':9,'t':2,'style':DASH}]
pages.append(page('10 Product roadmap',nodes,edges))

# 11. Screen flow
nodes=[
 {'id':2,'label':'Role selector\nDemo personas','x':80,'y':350,'w':220,'h':110,'style':GREY},
 {'id':3,'label':'Overview\nDataset summary\nRecent events / attention','x':400,'y':330,'w':270,'h':150,'style':NAVY},
 {'id':4,'label':'Asset register\nSearch and filter','x':800,'y':100,'w':250,'h':120,'style':BLUE},
 {'id':5,'label':'Asset detail\nPassport / lineage / tests / events','x':800,'y':300,'w':300,'h':150,'style':GREEN},
 {'id':6,'label':'Recall analysis\nTrace scope / time mode / paths','x':1200,'y':100,'w':310,'h':150,'style':AMBER},
 {'id':7,'label':'Event ledger\nEvent details / chain check','x':1200,'y':360,'w':310,'h':150,'style':BLUE},
 {'id':8,'label':'Data quality\nRules / evidence / bounded correction','x':780,'y':630,'w':360,'h':150,'style':RED},
 {'id':9,'label':'System & data model\nSchema / SQL / benchmark / design notes','x':1230,'y':650,'w':350,'h':130,'style':GREY},
]
edges=[{'s':2,'t':3,'style':SOLID},{'s':3,'t':4,'style':SOLID},{'s':3,'t':5,'style':SOLID},{'s':5,'t':6,'style':SOLID},{'s':3,'t':7,'style':SOLID},{'s':3,'t':8,'style':SOLID},{'s':3,'t':9,'style':DASH},{'s':5,'t':8,'style':DASH}]
pages.append(page('11 Figma screen map',nodes,edges))

mxfile = ET.Element('mxfile', {'host':'app.diagrams.net','modified':'2026-12-13T00:00:00.000Z','agent':'BatteryTrace Engineering Release','version':'24.7.17','type':'device'})
for dg in pages:
    mxfile.append(dg)
ET.indent(mxfile, space='  ')
OUT.parent.mkdir(parents=True, exist_ok=True)
ET.ElementTree(mxfile).write(OUT, encoding='utf-8', xml_declaration=True)
print(f'Wrote {OUT} with {len(pages)} pages')
