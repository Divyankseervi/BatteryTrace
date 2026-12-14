#!/usr/bin/env python3
from __future__ import annotations
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_BREAK

ROOT = Path(__file__).resolve().parents[1]
OUT = Path('/mnt/data/BatteryTrace_Final_Project_Report.docx')
LOGO = ROOT / 'assets' / 'vit_logo_from_sample.png'
FIG = ROOT / 'docs' / 'figures'

NAVY = '14263C'
GREEN = '237B65'
PALE = 'EAF5F1'
BLUE = 'EDF4FD'
AMBER = 'FFF5E6'
RED = 'FFF0EF'
GREY = 'F3F6F8'
INK = '1E2F43'
MUTED = '66788B'
BORDER = 'D9E2E9'


def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tcPr.append(shd)
    shd.set(qn('w:fill'), fill)


def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    borders = tcPr.first_child_found_in('w:tcBorders')
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tcPr.append(borders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        if edge in kwargs:
            tag = 'w:{}'.format(edge)
            element = borders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                borders.append(element)
            for key in ['val', 'sz', 'space', 'color']:
                if key in kwargs[edge]:
                    element.set(qn('w:' + key), str(kwargs[edge][key]))


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tcMar.find(qn('w:' + m))
        if node is None:
            node = OxmlElement('w:' + m)
            tcMar.append(node)
        node.set(qn('w:w'), str(v))
        node.set(qn('w:type'), 'dxa')


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)


def add_page_field(paragraph):
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = ' PAGE '
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2)


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    r_id = part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    hyperlink = OxmlElement('w:hyperlink'); hyperlink.set(qn('r:id'), r_id)
    new_run = OxmlElement('w:r'); rPr = OxmlElement('w:rPr')
    color = OxmlElement('w:color'); color.set(qn('w:val'), GREEN); rPr.append(color)
    underline = OxmlElement('w:u'); underline.set(qn('w:val'), 'single'); rPr.append(underline)
    new_run.append(rPr)
    t = OxmlElement('w:t'); t.text = text; new_run.append(t)
    hyperlink.append(new_run); paragraph._p.append(hyperlink)


def set_repeat_header_and_borders(table):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for row in table.rows:
        for cell in row.cells:
            set_cell_margins(cell)
            set_cell_border(cell,
                top={'val':'single','sz':4,'color':BORDER},
                bottom={'val':'single','sz':4,'color':BORDER},
                left={'val':'single','sz':4,'color':BORDER},
                right={'val':'single','sz':4,'color':BORDER})
    if table.rows:
        set_repeat_table_header(table.rows[0])


def add_table(doc, headers, rows, widths=None, font_size=8.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_repeat_table_header(table.rows[0])
    for i, header in enumerate(headers):
        c = table.rows[0].cells[i]
        set_cell_shading(c, NAVY)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(header)); r.bold = True; r.font.size = Pt(font_size); r.font.color.rgb = RGBColor(255,255,255)
        if widths: c.width = Inches(widths[i])
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            c = cells[i]; c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ridx % 2: set_cell_shading(c, 'F7F9FB')
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.05
            r = p.add_run(str(value)); r.font.size = Pt(font_size); r.font.color.rgb = RGBColor.from_string(INK)
            if widths: c.width = Inches(widths[i])
    set_repeat_header_and_borders(table)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style='List Bullet' if level == 0 else 'List Bullet 2')
    p.paragraph_format.space_after = Pt(2)
    p.add_run(text)
    return p


def add_number(doc, text):
    p = doc.add_paragraph(style='List Number')
    p.paragraph_format.space_after = Pt(2)
    p.add_run(text)
    return p


def add_callout(doc, title, body, fill=PALE):
    t = doc.add_table(rows=1, cols=1)
    c = t.cell(0,0); set_cell_shading(c, fill); set_cell_margins(c, 150, 180, 150, 180)
    set_cell_border(c, top={'val':'single','sz':7,'color':BORDER}, bottom={'val':'single','sz':7,'color':BORDER}, left={'val':'single','sz':7,'color':BORDER}, right={'val':'single','sz':7,'color':BORDER})
    p=c.paragraphs[0]; p.paragraph_format.space_after=Pt(3)
    r=p.add_run(title); r.bold=True; r.font.color.rgb=RGBColor.from_string(NAVY); r.font.size=Pt(10)
    p2=c.add_paragraph(body); p2.paragraph_format.space_after=Pt(0); p2.paragraph_format.line_spacing=1.1
    for r in p2.runs: r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string(INK)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)


def add_figure(doc, filename, caption, width=6.25):
    path = FIG / filename
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Inches(width))
    cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)
    r=cap.add_run(caption); r.italic=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(MUTED)


def add_problem_section(doc, number, title, situation, impact, solution, why, evidence, limitation, image=None):
    doc.add_heading(f'Problem {number} — {title}', level=2)
    for label, text in [('What happens', situation), ('Why it matters', impact), ('BatteryTrace solution', solution), ('Why this design was chosen', why), ('How it is checked', evidence), ('Current limitation', limitation)]:
        p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(4); p.paragraph_format.keep_together=True
        r=p.add_run(label + '. '); r.bold=True; r.font.color.rgb=RGBColor.from_string(GREEN)
        p.add_run(text)
    if image: add_figure(doc, image[0], image[1], width=image[2] if len(image)>2 else 6.0)


doc=Document()
sec=doc.sections[0]
sec.top_margin=Inches(.72); sec.bottom_margin=Inches(.68); sec.left_margin=Inches(.82); sec.right_margin=Inches(.82)
sec.header_distance=Inches(.32); sec.footer_distance=Inches(.32)

# Set page border on this section (double-line academic-style cover/report border).
sectPr=sec._sectPr
pgBorders=OxmlElement('w:pgBorders'); pgBorders.set(qn('w:offsetFrom'),'page')
for edge in ('top','left','bottom','right'):
    el=OxmlElement('w:'+edge); el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'5'); el.set(qn('w:space'),'18'); el.set(qn('w:color'),'B7C5D2'); pgBorders.append(el)
sectPr.append(pgBorders)

styles=doc.styles
normal=styles['Normal']; normal.font.name='Aptos'; normal.font.size=Pt(9.3); normal.font.color.rgb=RGBColor.from_string(INK)
normal.paragraph_format.space_after=Pt(5); normal.paragraph_format.line_spacing=1.13
for name,size,color in [('Title',28,NAVY),('Heading 1',19,NAVY),('Heading 2',13,GREEN),('Heading 3',10,NAVY)]:
    st=styles[name]; st.font.name='Aptos Display' if name!='Heading 3' else 'Aptos'; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor.from_string(color)
    st.paragraph_format.space_before=Pt(10 if name!='Title' else 0); st.paragraph_format.space_after=Pt(5)
    st.paragraph_format.keep_with_next=True
for sty_name in ['List Bullet','List Bullet 2','List Number']:
    styles[sty_name].font.name='Aptos'; styles[sty_name].font.size=Pt(9.1)

# Header / footer
header=sec.header.paragraphs[0]
header.text='BATTERYTRACE  |  SOFTWARE ENGINEERING PROJECT'
header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
for r in header.runs: r.font.size=Pt(7.5); r.font.bold=True; r.font.color.rgb=RGBColor.from_string(MUTED)
footer=sec.footer.paragraphs[0]
footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=footer.add_run('BatteryTrace · VIT  |  December 2026  |  Page '); r.font.size=Pt(7.5); r.font.color.rgb=RGBColor.from_string(MUTED)
add_page_field(footer)

# Cover page
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(38); p.paragraph_format.space_after=Pt(20)
p.add_run().add_picture(str(LOGO), width=Inches(5.6))
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(12); p.paragraph_format.space_after=Pt(4)
r=p.add_run('VELLORE INSTITUTE OF TECHNOLOGY'); r.bold=True; r.font.size=Pt(17); r.font.color.rgb=RGBColor.from_string(NAVY)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('SOFTWARE ENGINEERING LABORATORY'); r.bold=True; r.font.size=Pt(12); r.font.color.rgb=RGBColor.from_string(GREEN)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(26)
r=p.add_run('FINAL PROJECT REPORT'); r.bold=True; r.font.size=Pt(13); r.font.color.rgb=RGBColor.from_string(MUTED)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(7); p.paragraph_format.space_after=Pt(4)
r=p.add_run('BATTERYTRACE'); r.bold=True; r.font.size=Pt(30); r.font.color.rgb=RGBColor.from_string(NAVY)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('Evidence-aware Battery Lifecycle Intelligence and Recall Analysis'); r.font.size=Pt(13); r.font.color.rgb=RGBColor.from_string(GREEN)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(10)
r=p.add_run('A software engineering design, implementation review and product roadmap'); r.italic=True; r.font.size=Pt(10); r.font.color.rgb=RGBColor.from_string(MUTED)

# Details card
doc.add_paragraph().paragraph_format.space_after=Pt(8)
t=doc.add_table(rows=4, cols=2); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
cover_rows=[('Course code','BCSE301P'),('Submitted by','Divyank Seervi — 24BCE0793\nVidushi Negi — 24BCE0786'),('Faculty','Dr. Arun Prasath G'),('Submission','December 2026')]
for i,(a,b) in enumerate(cover_rows):
    c1,c2=t.rows[i].cells; c1.width=Inches(1.6); c2.width=Inches(4.5); set_cell_shading(c1,PALE)
    for c in (c1,c2): set_cell_margins(c,130,160,130,160); set_cell_border(c,top={'val':'single','sz':4,'color':BORDER},bottom={'val':'single','sz':4,'color':BORDER},left={'val':'single','sz':4,'color':BORDER},right={'val':'single','sz':4,'color':BORDER})
    rr=c1.paragraphs[0].add_run(a); rr.bold=True; rr.font.size=Pt(9); rr.font.color.rgb=RGBColor.from_string(NAVY)
    rr=c2.paragraphs[0].add_run(b); rr.font.size=Pt(9); rr.font.color.rgb=RGBColor.from_string(INK)

doc.add_page_break()

# Version and scope

doc.add_heading('Document information', level=1)
add_table(doc,['Item','Details'],[
 ('Project','BatteryTrace — battery lifecycle traceability and digital passport prototype'),
 ('Repository baseline','Divyankseervi/BatteryTrace · main · commit 72d29470c9866d109fb74ca6dfe4be069c0c8258'),
 ('Report purpose','Explain the selected problems, the implemented solutions, the product redesign and the next engineering steps.'),
 ('Change-set scope','Front-end shell and page renderer refresh, regression checks, Figma handoff, editable draw.io diagrams and project documentation.'),
 ('Backend scope','Existing server, services, domain model, database schema, triggers, recall query and SQL guard remain unchanged in this release.'),
 ('Evidence note','Repository facts and sample records are separated from recommendations for a future product.')
], widths=[1.65,4.95], font_size=8.5)

# Executive summary

doc.add_heading('Executive summary', level=1)
doc.add_paragraph('BatteryTrace addresses a recurring problem in battery lifecycle management: the information needed to understand a battery is spread across organisations and across time. A cell, module, pack, vehicle or stationary storage system may move through manufacturing, installation, service, second-life use and recycling. If identity, component placement and lifecycle evidence are not connected, a reviewer can struggle to answer basic questions about a battery or to understand which assets may be affected by a component defect.')
doc.add_paragraph('The project models each tracked item as an asset, stores passport versions separately, represents component placement through dated parent-child relationships, records lifecycle events in an append-only SHA-256 hash chain, and uses a recursive SQL query to trace an asset or production batch. Seven data-quality rules identify inconsistencies and show supporting evidence and limitations. The application also includes an educational SQL and architecture lab.')
doc.add_paragraph('The engineering refresh in this handoff focuses on making the browser interface match the actual implementation. The previous dashboard included role identifiers that did not match the starter database and fixed fallback metrics that could be mistaken for measurements. The refreshed screens use the existing API, show missing values instead of making them up, distinguish stored evidence from verified evidence, and limit repair actions to backend operations that actually exist.')
add_callout(doc,'The important distinction','BatteryTrace is a working local prototype with synthetic starter records. The project demonstrates data modelling, lifecycle validation, graph traversal, audit integrity and data-quality analysis. It is not yet an authenticated multi-organisation platform, a live BMS integration, or a legal compliance certification.',AMBER)

# Contents
doc.add_heading('Report contents', level=1)
for item in [
 '1. Project context, objectives and scope',
 '2. Selected problem statements and their solutions',
 '3. Requirements and user workflows',
 '4. Architecture and data model',
 '5. Front-end and Figma design',
 '6. Implementation and validation evidence',
 '7. Risks, limitations and product roadmap',
 '8. Work breakdown and conclusion'
]: add_bullet(doc,item)

# 1 context

doc.add_heading('1. Project context, objectives and scope', level=1)
doc.add_heading('1.1 The problem space', level=2)
doc.add_paragraph('A battery is not a static product record. Its identity persists while its relationships and operating condition change. Cells become modules, modules become packs, packs are installed into vehicles or storage systems, and packs may later be repaired, repurposed or recycled. An accurate history therefore needs both a stable identity and time-aware relationships. It also needs to preserve the event that caused a change, rather than silently overwrite the previous state.')
doc.add_heading('1.2 Project objectives', level=2)
for x in [
 'Maintain a searchable register of cells, modules, battery packs, vehicles and storage systems.',
 'Preserve passport version succession and enforce at most one active passport per asset.',
 'Represent component placement using dated relationships rather than a static parent field.',
 'Trace upstream and downstream relationships from asset codes or production batches.',
 'Make selected post-entry changes detectable through append-only events and a SHA-256 chain.',
 'Identify seeded and legacy data inconsistencies with explainable rules and bounded corrective actions.',
 'Present the system through a clear workspace interface and an inspectable architecture lab.'
]: add_bullet(doc,x)
doc.add_heading('1.3 What is included in the current implementation', level=2)
add_table(doc,['Area','Current implementation'],[
 ('Runtime','Python 3.11+ standard library; local `ThreadingHTTPServer`; SQLite database.'),
 ('Frontend','Static HTML, CSS and vanilla JavaScript.'),
 ('Asset types','CELL, MODULE, BATTERY_PACK, VEHICLE and STORAGE_SYSTEM.'),
 ('Lifecycle','Manufacture, assembly, installation, testing, inspection, transfer, repair, repurpose and recycle events.'),
 ('Passport','Separate version rows, previous-version link, active/superseded/closed status.'),
 ('Lineage','Time-bounded parent-child relationships and recursive SQL traversal.'),
 ('Integrity','Append-only event rows and SHA-256 predecessor chain.'),
 ('Data quality','Seven explicit rules, evidence fields, suggestions and limitations.'),
 ('Optional graph','Neo4j read projection; SQLite remains authoritative and Neo4j is not required for startup.')
], widths=[1.45,5.15], font_size=8.2)
doc.add_heading('1.4 Seed dataset used for classroom testing', level=2)
doc.add_paragraph('The repository seed creates a small, deterministic dataset. The counts below describe the seed and should not be presented as real fleet statistics. The data is deliberately small enough for a lecturer or developer to inspect the database rows and reproduce the sample queries.')
add_table(doc,['Seed element','Count / example'],[
 ('Tracked assets','22 across five asset types'),('Battery packs','9'),('Active passport rows','9'),('Lifecycle event rows','15'),('Data-quality findings in clean seed','2: DQ-001 and DQ-002'),('Recall example','NC-2024-W03 → CELL-1001-A1 and CELL-1001-A2 → MOD-1001-A → PACK-1001 → VEH-2048')
],widths=[2.0,4.6],font_size=8.4)

# 2 problems

doc.add_heading('2. Selected problem statements and their solutions', level=1)
doc.add_paragraph('The project is organised around five problems. They are related, but each one has a different failure mode. Passport history is about version continuity; lineage is about changing physical placement; recall is about finding connected assets; the event ledger is about detecting stored-record changes; and data quality is about finding contradictions that already exist in the database.')
add_figure(doc,'problems.png','Figure 1. The five selected problems and the corresponding implemented mechanisms.',6.2)

add_problem_section(doc,1,'Battery identity and passport history become fragmented',
 'A battery can change state many times during its life. A single passport row that is edited in place cannot explain which version was used before repurposing or why the current version replaced it.',
 'An operator may read a passport that describes an earlier use case. If recycling is recorded but the active passport remains open, the database tells two conflicting stories about the same asset.',
 'BatteryTrace keeps passport versions as separate rows. Each version belongs to one asset, has a version number and status, and can point to its predecessor. The database enforces a unique version per asset and at most one ACTIVE passport. The REPURPOSED transition creates a new version and supersedes the previous one. RECYCLED closes the active passport.',
 'The passport history is part of the relational model, so the database can validate version succession rather than relying only on UI code. It is also straightforward to query and explain in a lab demonstration.',
 'The repository includes tests for the partial unique index, predecessor validity, repurposing, recycling and transaction rollback. DQ-001 deliberately detects PACK-3001 as RECYCLED while P-3001 is still ACTIVE.',
 'The prototype does not verify the identity of the issuer, sign passport contents or provide an externally trusted QR resolver. A correctly linked database version is not a compliance certificate.',
 image=('architecture.png','Figure 2. The existing application keeps the passport and event logic inside the local relational system.',5.9))

add_problem_section(doc,2,'Component relationships change over time',
 'A module can be removed from one pack and placed into another. A static `parent_id` can only show one current arrangement and loses the old installation when updated.',
 'A reviewer investigating an earlier incident needs to know which pack contained the module on the incident date. A recall query run against only the current structure may miss a historical placement or include a component that was not installed at the time.',
 'AssetRelationship stores parent and child asset IDs, relationship type, valid_from and valid_to. The relationship interval is half-open: [valid_from, valid_to). The transfer service closes the prior open link and inserts the new link in one transaction. HierarchyRule and database triggers restrict valid asset-type combinations and prevent newly introduced overlapping parent intervals.',
 'The model preserves old relationships and still gives the application a clean current view. The same table supports CURRENT, AS_OF and ALL traversal modes.',
 'Tests cover interval boundaries, transfer sequencing, invalid hierarchy, overlaps and historical recall. DQ-002 demonstrates an asset with two open parents.',
 'The database cannot infer which parent is physically correct. A person must check the service or inventory evidence before closing an incorrect relationship.',
 image=('temporal_links.png','Figure 3. A transfer ends one interval and begins another; it does not erase the earlier parent.',6.1))

add_problem_section(doc,3,'A component or production batch can affect assets several levels away',
 'A defect can originate at a cell or production-batch level while the battery pack may be nested in a vehicle or used in a stationary storage system. The asset of interest is not necessarily a direct child or parent of the defective component.',
 'A flat search can miss affected items several relationships away. A trace that hides missing links or conflicting parents can also create false confidence that the output is complete.',
 'recall.py resolves asset codes or a production batch and uses a recursive SQL CTE to traverse the relationship graph in upstream or downstream direction. CURRENT, AS_OF and ALL define which relationships count. The result is depth-bounded and cycle-safe, includes shortest paths, and returns uncertainty warnings. CSV and JSON exports are available.',
 'The relational query works with the authoritative SQLite data and supports the historical interval model. Neo4j is optional and is not required for the classroom application to start.',
 'The API test asserts the five expected assets in the NC-2024-W03 upstream example. The repository also tests branching, cycles, missing links, depth limits and independently generated ground truth fixtures.',
 'A result is only complete relative to relationships actually recorded in the database. It is a traceability analysis, not a formal recall notice or proof that all products have been located.',
 image=('recall_example.png','Figure 4. The seeded batch example traverses from two cells through one module and pack to a vehicle.',6.2))

add_problem_section(doc,4,'Lifecycle history can be altered after it is recorded',
 'A normal database table permits updates and deletes unless the application prevents them. If a previously recorded event is edited, a later reviewer may not know the original value.',
 'Service, repair, recycling and manufacturing history is often used as evidence in later decisions. Silent edits make it harder to establish which record version a reviewer actually examined.',
 'Each LifecycleEvent row stores canonical event fields, a previous hash and a SHA-256 event hash. The first row starts from a genesis hash. Database triggers reject UPDATE and DELETE, and the verifier recomputes the chain in event order. Service writes run inside explicit transactions so the event, asset status, passport and relationships are not partially committed.',
 'A hash chain is simple to implement with the existing standard library and is easy to demonstrate in tests. It makes certain changes to stored rows detectable without bringing blockchain governance into a small local project.',
 'Tests verify the chain and exercise injected failures to confirm rollback. The Event Ledger page exposes a verification operation and shows the event hashes.',
 'The chain does not prove the event was true at the time of entry. A database administrator could rebuild the chain, and truncating the newest tail requires an external anchor to detect reliably. A production system should sign and independently store periodic chain tips.',
 image=('hash_chain.png','Figure 5. Each event digest includes the previous digest; verification checks linkage and event contents.',6.1))

add_problem_section(doc,5,'Legacy data defects can remain inside a database that otherwise works',
 'Triggers can stop some invalid new writes, but older imported or seeded rows may still violate the current rules. Examples include an active passport on a recycled asset and multiple simultaneously open parent links.',
 'An application can appear healthy while a small number of contradictory records affect lineage, compliance review or recall analysis. Generic warnings do not give a reviewer enough context to decide what to correct.',
 'The repository defines seven quality rules, DQ-001 through DQ-007. Findings carry a rule ID, severity, asset, detail, evidence, suggested action and limitation. The refreshed interface shows those fields. It offers a guided close-link action only for DQ-002, because that is the corrective operation implemented by the backend.',
 'The user sees what was detected and what the system cannot conclude. This avoids giving the impression that every anomaly can safely be auto-fixed.',
 'The starter dataset deliberately includes exactly two findings. Tests assert the issue codes and supporting evidence. The close-relationship operation is tested against the double-parent example.',
 'The rule set is deliberately limited. It is not a complete regulatory engine, a fraud detector or a substitute for physical inspection and source evidence.',
 image=('quality_flow.png','Figure 6. Findings are routed through evidence review; only the implemented DQ-002 repair is exposed.',6.0))

# cross cutting

doc.add_heading('2.6 Cross-cutting issue — dashboard values must mean what they say', level=2)
doc.add_paragraph('The previous browser code mixed API values with illustrative constants. Some cards used fallback values when the API returned zero or null; one recycler metric was fixed at 95.4%. The role catalogue also used identifiers such as U-MFG and U-REG, while the database seeds U-MFR and U-AUD. These mismatches can make a role view fall back to the wrong persona or show a number that was not measured.')
doc.add_paragraph('The refreshed interface maps the actual four seeded users and uses the existing read endpoints. It does not insert fallback percentages or invent organisation names. Missing values are shown as “Not recorded” or an em dash. The local environment and synthetic dataset are visible throughout the workspace.')

# 3 requirements

doc.add_heading('3. Requirements and user workflows', level=1)
doc.add_heading('3.1 Functional requirements', level=2)
frs=[
 ('FR-01','Register and search assets','A user can search the asset register by asset code, batch or manufacturer and filter by type and status.'),
 ('FR-02','Inspect an asset','The detail page shows asset identity, active passport, passport versions, relationships, diagnostics and events.'),
 ('FR-03','Maintain passport succession','Repurposing creates a new passport version linked to the predecessor; recycling closes the active version.'),
 ('FR-04','Maintain dated lineage','A component transfer closes the previous relationship and creates a new dated relationship atomically.'),
 ('FR-05','Trace recall scope','A user can trace upstream or downstream by asset code or production batch.'),
 ('FR-06','Select time mode','The trace can use current links, links valid on a date, or all recorded historical links.'),
 ('FR-07','Review event history','A user can search lifecycle events and inspect actor, evidence status and hashes.'),
 ('FR-08','Verify event chain','A user can request a recomputation of the SHA-256 event chain.'),
 ('FR-09','Review quality findings','A user can inspect rule ID, severity, evidence, suggestion and limitation.'),
 ('FR-10','Correct supported link conflict','An authorised demo role can close a selected open relationship with a date and reason.'),
 ('FR-11','Record diagnostics','Manufacturer and Service demo roles can record SoH, cycles and optional telemetry fields.'),
 ('FR-12','Inspect the engineering model','A user can examine schema, triggers, views, indexes, SQL examples and benchmark notes in the lab.')]
add_table(doc,['ID','Requirement','Acceptance summary'],frs,widths=[.65,1.65,4.3],font_size=7.8)

doc.add_heading('3.2 Non-functional requirements', level=2)
nfrs=[
 ('NFR-01','Data integrity','Use database constraints, triggers and atomic transactions for lifecycle changes.'),
 ('NFR-02','Traceability','Preserve actor, event date, relationship interval, evidence status and event hash.'),
 ('NFR-03','Input safety','Escape dynamic text, validate values server-side and use parameterised SQL.'),
 ('NFR-04','Bounded operation','Limit pagination, exports, recall depth and SQL lab execution.'),
 ('NFR-05','Usability','Provide search, clear labels, loading, empty, error and success states.'),
 ('NFR-06','Responsive layout','Keep main workflows usable on desktop, tablet and narrow mobile widths.'),
 ('NFR-07','Explainability','Show definitions, evidence, warnings and limitations alongside results.'),
 ('NFR-08','Honest presentation','Never substitute a missing measurement with an illustrative value.')]
add_table(doc,['ID','Quality attribute','Expected behaviour'],nfrs,widths=[.75,1.35,4.5],font_size=8.0)

doc.add_heading('3.3 Primary workflows', level=2)
add_number(doc,'Manufacturer registers or selects an asset, records its manufacturing event and issues the first passport record.')
add_number(doc,'Service team inspects the asset history, records a test or repair event, and moves a component if its physical placement changes.')
add_number(doc,'An investigator selects a batch or asset, chooses a direction and time window, runs the recall trace and inspects the paths and warnings.')
add_number(doc,'An auditor inspects the event rows, runs the hash-chain check and reviews any data-quality findings.')

# 4 architecture

doc.add_heading('4. Architecture and data model', level=1)
doc.add_heading('4.1 Current application architecture', level=2)
doc.add_paragraph('The current repository is designed to run locally without installing third-party Python packages. The browser loads static files from the Python server. The server routes JSON requests to application services; services apply domain validation and perform writes inside explicit transactions; SQLite stores the authoritative records. Database triggers and indexes provide a second line of enforcement.')
add_figure(doc,'architecture.png','Figure 7. Current implemented architecture. The optional Neo4j projection is not required for the local path.',6.25)
add_callout(doc,'Do not confuse the deployment blueprint with the running prototype','The repository contains a cloud architecture document and a conceptual multi-tier deployment description. The code inspected for this release starts a local Python HTTP server and uses one SQLite database file. Load balancing, redundant availability zones and multi-organisation deployment are not part of the current runtime.',RED)

doc.add_heading('4.2 Main data entities', level=2)
add_table(doc,['Entity','Role in the model'],[
 ('Asset','Stable identity, asset type, manufacturer, chemistry, capacity, batch, status and creation date.'),
 ('Passport','A versioned record linked to one asset; status and predecessor ID preserve the version chain.'),
 ('AssetRelationship','Parent-child relationship with type and validity interval.'),
 ('HierarchyRule','Allowed parent-child asset-type pairs and relationship labels.'),
 ('LifecycleEvent','Chronological event, actor, organisation, evidence metadata, idempotency key and hash chain.'),
 ('AppUser','Four seeded demonstration identities with role and organisation labels.'),
 ('TestResult','Repeated health measurements including SoH and cycle count plus optional telemetry columns.'),
 ('CarbonFootprint','Stored lifecycle-stage carbon declaration fields associated with a passport.'),
 ('CriticalMinerals','Stored mass and recycled-content fields associated with an asset.')
],widths=[1.55,5.05],font_size=8.2)

doc.add_heading('4.3 Data model view', level=2)
doc.add_paragraph('The asset is the common anchor for lineage, lifecycle and diagnostics. Passport records are versioned independently because a single asset may have several passport versions over its life. Relationships are stored as their own rows so that the previous parent is not erased after a transfer. Events reference the asset and the demonstration actor. Carbon and mineral declarations are separate entities because they have different keys and validation needs.')
add_figure(doc,'temporal_links.png','Figure 8. The temporal relationship model gives the application both a current view and historical context.',6.1)

# 5 frontend + Figma

doc.add_heading('5. Front-end and Figma design', level=1)
doc.add_heading('5.1 Front-end refresh', level=2)
doc.add_paragraph('The refreshed interface is designed as a working operations workspace. The navigation separates the six day-to-day workflows from the System & Data Model lab. The overview reports counts from `/api/summary`, the asset register queries `/api/assets`, and each screen uses its existing service endpoint rather than maintaining a second copy of application data in the browser.')
add_table(doc,['Page','Main job','Primary API source'],[
 ('Overview','Understand record counts, status distribution, latest activity and high-severity findings.','/api/summary, /api/events, /api/assets'),
 ('Asset register','Search and filter cells, modules, packs, vehicles and storage systems.','/api/assets'),
 ('Asset detail','Inspect passport history, dated links, diagnostics and events for one asset.','/api/lineage/{asset_code}'),
 ('Recall analysis','Trace a batch or asset with direction, time mode and maximum depth.','/api/recall, /api/recall.csv'),
 ('Event ledger','Search events, inspect details and verify the hash chain.','/api/events, /api/audit/verify'),
 ('Data quality','Review the seven rules, evidence, suggestions and supported correction.','/api/issues, /api/rules'),
 ('System & data model','Inspect schema, SQL examples, ACID mapping and benchmarks.','Existing Architecture Lab endpoints')
],widths=[1.15,3.2,2.25],font_size=7.8)

doc.add_heading('5.2 Interaction design decisions', level=2)
for x in [
 'The local dataset indicator stays visible so a screenshot or demo is not mistaken for a production connection.',
 'The workspace-role selector uses the IDs returned by the API. It is explicitly labelled as a demonstration role switch.',
 'Metric cards show definitions and use API values; absent measurements remain absent.',
 'The asset detail page separates open relationships from the dated relationship history.',
 'Recall results show paths and uncertainty warnings together, not just an affected-asset count.',
 'The event ledger distinguishes a chain verification result from source evidence verification.',
 'The data-quality screen only offers the backend-supported DQ-002 relationship-close operation.'
]: add_bullet(doc,x)

doc.add_heading('5.3 Figma handoff', level=2)
doc.add_paragraph('The editable Figma baseline contains five primary frames: Fleet Overview, Asset & Lineage, Recall Simulation, Event Ledger and Data Quality. The frame set is the visual handoff for the interface; the implementation should remain data-bound and should not depend on static values copied into Figma.')
p=doc.add_paragraph(); p.add_run('Figma file: '); add_hyperlink(p,'BatteryTrace — Software Engineering Lab UI Design','https://www.figma.com/design/nNVBJ4zLh15ZXpaeMHGV5j')
add_table(doc,['Figma frame','Node ID','Content to bind'],[
 ('Fleet overview','3:2','Summary KPIs, status distribution, attention findings and recent events.'),
 ('Asset & lineage','3:91','Asset identity, active passport, relationship history, diagnostics and events.'),
 ('Recall simulation','3:174','Scope, direction, time mode, depth, affected paths and uncertainty warnings.'),
 ('Event ledger','3:249','Event ID, asset, event date, actor, evidence status and chain verification.'),
 ('Data quality','3:325','Rule IDs, severity, affected asset, evidence, limitation and supported action.')
],widths=[1.4,.8,4.4],font_size=8.0)
doc.add_paragraph('The handoff also includes `figma/DESIGN_SYSTEM.json`, which records colours, typography, spacing, component inventory and the UI-to-API mapping. The Figma file is a design artefact; the browser implementation remains the source of truth for actual data and interactions.')

# 6 validation

doc.add_heading('6. Implementation and validation evidence', level=1)
doc.add_heading('6.1 Repository baseline checks', level=2)
doc.add_paragraph('The repository main branch was inspected at commit `72d29470c9866d109fb74ca6dfe4be069c0c8258`. The latest GitHub Actions run available for this commit is run 41090372613. Both Python 3.11 and Python 3.12 jobs completed successfully. The job log reports 111 tests passing, and the workflow includes JavaScript syntax checks for the existing app and lab scripts.')
p=doc.add_paragraph(); p.add_run('CI run: '); add_hyperlink(p,'BatteryTrace tests — run 41090372613','https://github.com/Divyankseervi/BatteryTrace/actions/runs/41090372613')

doc.add_heading('6.2 New change-set checks', level=2)
add_table(doc,['Check','Result','What it means'],[
 ('New static regression tests','9 passed','Checks script load order, API usage, supported actions, role IDs, no fallback numbers and responsive CSS breakpoints.'),
 ('JavaScript syntax','Passed','`node --check static/redesign.js` completed without syntax errors.'),
 ('Draw.io XML structure','11 pages valid','Every diagram page contains an mxGraph model and root graph cells.'),
 ('Browser preview smoke test','11 checks passed','The new renderer was exercised in a disposable browser harness with mocked API responses.'),
 ('Browser console errors','0','No runtime or console errors in the preview test.'),
 ('Horizontal overflow','None at 1440, 1024, 768, 390 and 360 px','The preview layout fit at the tested viewport widths.')
],widths=[1.55,1.1,3.95],font_size=7.8)
add_callout(doc,'Validation boundary','The browser smoke test used a local preview harness with mocked responses shaped like the existing API. It verifies the new UI renderers and responsive layout, but it does not replace running the refreshed files against the actual Python server. Antigravity should perform the integrated browser acceptance steps in the handoff README before merging.',AMBER)

doc.add_heading('6.3 Test cases to repeat after integration', level=2)
for x in [
 'Start from a fresh database and confirm the 22-asset seed and two deliberate data-quality findings appear.',
 'Trace batch NC-2024-W03 upstream and verify the two cells, module, pack and vehicle are returned.',
 'Open PACK-1001 and check its passport, links, tests and three lifecycle events.',
 'Verify the event chain before and after a permitted lifecycle write in a disposable database.',
 'Record a diagnostic test and confirm both TestResult and the linked TESTED event are created.',
 'Transfer a component and confirm the former link is closed and the new link is open.',
 'Use the Auditor demo role and confirm write controls are not exposed in the refreshed UI.',
 'Inspect empty, error, loading and mobile states for every main page.'
]: add_bullet(doc,x)

# 7 limitations and roadmap

doc.add_heading('7. Risks, limitations and product roadmap', level=1)
doc.add_heading('7.1 Current limitations', level=2)
add_table(doc,['Limit','Why it matters','Required next step'],[
 ('Synthetic records','The starter identities and measurements do not describe a real battery fleet.','Import source-approved records and keep provenance for every imported field.'),
 ('Demo roles, not authentication','The browser role selector is not a security boundary.','Add identity provider, server-side authorization and tenant isolation.'),
 ('No signed evidence attestation','The event hash proves record linkage only under stated assumptions.','Add signed evidence and independent chain-tip anchoring.'),
 ('Manual diagnostics','SoH values are entered through the app; there is no BMS/telematics stream.','Define device identity, API contract, validation and integration replay.'),
 ('Local single-node runtime','The current server binds locally and uses a single SQLite file.','Harden the application and use managed operational infrastructure before pilot.'),
 ('Small rule catalogue','Seven rules cover selected contradictions only.','Expand with reviewed rules and explicit ownership/retention policies.'),
 ('Recall is trace-only','The output does not contact owners or manage remediation.','Build reviewable cases and human approval before any operational action.')
],widths=[1.35,2.6,2.65],font_size=7.5)

doc.add_heading('7.2 The next high-value idea: Evidence-aware Recall Workbench', level=2)
doc.add_paragraph('The strongest product extension is to turn a recall trace from a one-time query into a controlled investigation. The existing recursive query already returns a connected set and warns about uncertainty. A future workbench can freeze that result as a case, group affected assets, attach source evidence, assign a reviewer, record approval and track the resolution of each affected item. This turns a technically useful graph traversal into a workflow that an operations team could actually manage.')
for x in [
 'Create an investigation from an asset code or production batch and freeze the trace parameters and result snapshot.',
 'Group affected assets by type, lifecycle status, last recorded organisation and uncertainty warning.',
 'Record evidence provenance for each relationship and distinguish self-reported, imported and externally attested data.',
 'Route the case for human review and capture approval or rejection as an immutable event.',
 'Track action status for each affected asset and export a reproducible investigation pack.'
]: add_number(doc,x)
add_callout(doc,'Safety and governance condition','Do not automatically stop vehicles, notify customers or submit a regulatory filing from this prototype. Those actions require authenticated identities, trusted evidence, legal review and explicit approval.',RED)

doc.add_heading('7.3 Roadmap', level=2)
add_table(doc,['Phase','Focus','Exit condition'],[
 ('0 — Refresh','Data-honest UI, tests, Figma handoff and diagrams.','Integrated browser review and existing test suite pass.'),
 ('1 — Identity','Authentication, organisation membership and tenant isolation.','Cross-tenant and privilege tests pass; security review complete.'),
 ('2 — Provenance','Signed evidence and externally anchored event-chain tips.','Independent verifier can validate evidence and anchor history.'),
 ('3 — Integrations','Manufacturer, BMS/telematics, service and recycler data contracts.','Partner-approved integration tests and replay safety pass.'),
 ('4 — Recall cases','Frozen investigations, human review and remediation tracking.','Every decision and action has an audited owner and status.'),
 ('5 — Health decision support','Validated SoH history and second-life support.','Held-out evaluation, calibration and known failure modes published.'),
 ('6 — Production operations','Managed deployment, secrets, monitoring, backup and restore.','Operational drills, load tests and security sign-off complete.')
],widths=[1.1,2.7,2.8],font_size=7.7)
add_figure(doc,'problems.png','Figure 9. The five implemented problem areas remain the foundation of the longer product direction.',6.0)

# 8 WBS and conclusion

doc.add_heading('8. Work breakdown and conclusion', level=1)
doc.add_heading('8.1 Work breakdown structure', level=2)
add_table(doc,['Work package','Activities','Deliverables'],[
 ('WP-1: Problem definition','Identify data fragmentation, temporal lineage, recall, integrity and data-quality problems.','Problem-analysis document and requirements.'),
 ('WP-2: Data and backend review','Inspect schema, triggers, domain rules, transactions, recall query, audit logic and SQL lab.','Architecture review and API contract.'),
 ('WP-3: Interface refresh','Replace shell, add data-bound page renderers, responsive design and supported dialogs.','index.html, redesign.css and redesign.js.'),
 ('WP-4: Verification','Add static regression checks; test UI with a mocked API preview; prepare integrated checklist.','9 frontend static checks and browser smoke script.'),
 ('WP-5: Design and diagrams','Align Figma screen mapping, tokens and editable diagrams.','Figma handoff and 11-page draw.io source.'),
 ('WP-6: Final documentation','Explain each problem and solution, describe limits and roadmap.','Final report, product blueprint and engineering handoff.')
],widths=[1.35,2.8,2.45],font_size=7.6)

doc.add_heading('8.2 Team and supervision', level=2)
add_table(doc,['Role','Name / identifier'],[
 ('Student 1','Divyank Seervi — 24BCE0793'),
 ('Student 2','Vidushi Negi — 24BCE0786'),
 ('Faculty','Dr. Arun Prasath G')
],widths=[1.5,5.1],font_size=8.5)
doc.add_paragraph('The report describes the work packages without assigning a contribution split to either student. The final submission should record the actual division of work agreed by the team rather than infer it from the code or design files.')

doc.add_heading('8.3 Conclusion', level=2)
doc.add_paragraph('BatteryTrace demonstrates how software engineering ideas can be applied to a lifecycle problem in which identity, time, evidence and integrity matter together. The five selected problems are not solved by a single feature: they require a versioned passport model, time-bounded relationships, recursive traversal, append-only events and explainable data-quality rules. The existing tests provide meaningful evidence that these mechanisms work on the synthetic dataset.')
doc.add_paragraph('The engineering refresh makes the product easier to inspect and reduces the risk of presenting sample values as real measurements. The work also clarifies what must happen before the prototype can become a real service: identity, organisation-level permissions, trusted evidence, external integrations, controlled recall cases and production operations. That is the path from a classroom prototype to a credible pilot, and each stage has a measurable acceptance gate.')

# References

doc.add_heading('References and project artefacts', level=1)
refs=[
 ('[1] BatteryTrace source repository','https://github.com/Divyankseervi/BatteryTrace'),
 ('[2] Repository baseline commit','https://github.com/Divyankseervi/BatteryTrace/commit/72d29470c9866d109fb74ca6dfe4be069c0c8258'),
 ('[3] GitHub Actions test run','https://github.com/Divyankseervi/BatteryTrace/actions/runs/41090372613'),
 ('[4] Figma editable design file','https://www.figma.com/design/nNVBJ4zLh15ZXpaeMHGV5j'),
 ('[5] Repository implementation notes','README.md; docs/ARCHITECTURE_DECISIONS.md; docs/EXPERIMENT.md; docs/ACCEPTANCE_CHECKLIST.md; docs/CASE_STUDY_SUBMISSION_GUIDE.md'),
 ('[6] Draw.io source','diagrams/BatteryTrace_Product_and_Engineering.drawio (11 editable pages)'),
 ('[7] Product problem analysis','docs/PROBLEM_ANALYSIS.md'),
 ('[8] Product roadmap','docs/IMPLEMENTATION_ROADMAP.md')
]
for label,url in refs:
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(3); p.add_run(label + ' — ')
    if url.startswith('http'): add_hyperlink(p,url,url)
    else: p.add_run(url)

# final technical appendix

doc.add_heading('Appendix A — API surface used by the refreshed UI', level=1)
add_table(doc,['Purpose','Existing endpoint'],[
 ('Dataset summary','GET /api/summary'),('Asset search and pagination','GET /api/assets'),('Asset lineage and history','GET /api/lineage/{asset_code}'),('Batch or asset trace','GET /api/recall'),('CSV recall export','GET /api/recall.csv'),('Event list','GET /api/events'),('Audit verification','GET /api/audit/verify'),('Data-quality issues','GET /api/issues'),('Data-quality rule catalogue','GET /api/rules'),('Lifecycle event write','POST /api/events'),('Diagnostic measurement write','POST /api/diagnostics'),('Component transfer','POST /api/transfers'),('Relationship correction','POST /api/relationships/close')
],widths=[2.1,4.5],font_size=8.1)
doc.add_paragraph('The UI refresh does not add a backend endpoint. The existing Architecture Lab is retained and continues to call the repository’s existing schema, query, benchmark and optional Neo4j routes.')

# metadata
props=doc.core_properties
props.title='BatteryTrace — Final Project Report'
props.subject='Battery lifecycle traceability, software engineering design and implementation review'
props.author='Divyank Seervi and Vidushi Negi'
props.keywords='BatteryTrace, Software Engineering, VIT, battery passport, lineage, recall, audit'

doc.save(OUT)
print('Saved',OUT)
