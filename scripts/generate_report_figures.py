from pathlib import Path
import subprocess
OUT=Path(__file__).resolve().parents[1]/'docs'/'figures'
OUT.mkdir(parents=True,exist_ok=True)
style='''graph [bgcolor="white", pad="0.25", nodesep="0.35", ranksep="0.55", fontname="Arial", fontsize=15, labelloc="t", labeljust="l"];
node [shape=box, style="rounded,filled", fontname="Arial", fontsize=10, margin="0.16,0.12", color="#CBD5E1", fillcolor="#F5F7FA", fontcolor="#24384D"];
edge [color="#6C8797", penwidth=1.5, arrowsize=0.7, fontname="Arial", fontsize=9, fontcolor="#52677B"];
'''
graphs={
'architecture':'''digraph G {'''+style+'''
 rankdir=LR; label="BatteryTrace application architecture (current implementation)";
 browser [label="Browser\nHTML / CSS / vanilla JS", fillcolor="#EAF5F1", color="#78A995"];
 server [label="Python HTTP server\nThreadingHTTPServer\n127.0.0.1:8000", fillcolor="#EDF4FD", color="#86A8D4"];
 services [label="Application services\nvalidation · transactions\nread models · exports", fillcolor="#EAF5F1", color="#78A995"];
 domain [label="Domain rules\nstate machine · role matrix\nhierarchy validation", fillcolor="#FFF5E6", color="#D3AE73"];
 sqlite [label="SQLite database\nschema · indexes · views\ntriggers and synthetic seed", fillcolor="#14263C", fontcolor="white", color="#14263C"];
 audit [label="SHA-256 event chain\nappend-only triggers\nverification", fillcolor="#EDF4FD", color="#86A8D4"];
 neo [label="Optional Neo4j read projection\nnot required for startup", style="rounded,dashed,filled", fillcolor="#F4F6F8"];
 browser->server->services; services->domain; services->sqlite; domain->sqlite; sqlite->audit [dir=both]; sqlite->neo [style=dashed,label="optional sync"];
}''',
'problems':'''digraph G {'''+style+'''
 rankdir=TB; label="The five selected problems and their implemented solutions";
 core [label="BatteryTrace\nidentity + lineage + evidence", fillcolor="#14263C", fontcolor="white", color="#14263C", fontsize=13];
 p1 [label="1. Passport history fragmented\nPassport versions + predecessor chain", fillcolor="#EAF5F1", color="#78A995"];
 p2 [label="2. Component placement changes\nDated relationships [from, to)", fillcolor="#EDF4FD", color="#86A8D4"];
 p3 [label="3. Recall propagation across levels\nRecursive CTE + time modes + warnings", fillcolor="#FFF5E6", color="#D3AE73"];
 p4 [label="4. Event history can be altered\nAppend-only rows + SHA-256 chain", fillcolor="#EDF4FD", color="#86A8D4"];
 p5 [label="5. Legacy defects remain in DB\nSeven data-quality rules + bounded repair", fillcolor="#FFF0EF", color="#D18A83"];
 {rank=same;p1;p2;p3;p4;p5}; core->p1;core->p2;core->p3;core->p4;core->p5;
}''',
'recall_example':'''digraph G {'''+style+'''
 rankdir=LR; label="Worked example: upstream trace from batch NC-2024-W03";
 batch [label="Batch\nNC-2024-W03", fillcolor="#14263C", fontcolor="white", color="#14263C"];
 c1 [label="CELL-1001-A1", fillcolor="#EDF4FD", color="#86A8D4"];
 c2 [label="CELL-1001-A2", fillcolor="#EDF4FD", color="#86A8D4"];
 mod [label="MOD-1001-A", fillcolor="#EAF5F1", color="#78A995"];
 pack [label="PACK-1001\n72 kWh · NMC", fillcolor="#EAF5F1", color="#78A995"];
 veh [label="VEH-2048", fillcolor="#FFF5E6", color="#D3AE73"];
 batch->c1 [style=dashed];batch->c2 [style=dashed];c1->mod;c2->mod;mod->pack;pack->veh;
}''',
'temporal_links':'''digraph G {'''+style+'''
 rankdir=LR; label="Temporal relationship example: moving a module from one pack to another";
 old [label="Pack A contains Module M\nvalid_from = 2024-01-01\nvalid_to = 2025-03-01", fillcolor="#EDF4FD", color="#86A8D4"];
 transfer [label="Transfer service\nBEGIN IMMEDIATE\nclose old + insert new\ncommit atomically", fillcolor="#FFF5E6", color="#D3AE73"];
 new [label="Pack B contains Module M\nvalid_from = 2025-03-01\nvalid_to = NULL", fillcolor="#EAF5F1", color="#78A995"];
 old->transfer->new;
 current [label="CURRENT\nPack B", fillcolor="#EAF5F1", color="#78A995"];
 asof [label="AS_OF 2024-09-01\nPack A", fillcolor="#EDF4FD", color="#86A8D4"];
 all [label="ALL\nPack A and Pack B history", fillcolor="#F4F6F8"];
 new->current [style=dashed];old->asof [style=dashed];old->all [style=dashed];new->all [style=dashed];
}''',
'hash_chain':'''digraph G {'''+style+'''
 rankdir=LR; label="Tamper-evident event chain (not a blockchain and not proof of truth)";
 gen [label="Genesis\nH0 = 000…000", fillcolor="#F4F6F8"];
 e1 [label="Event 1\ncanonical fields", fillcolor="#EDF4FD", color="#86A8D4"];
 h1 [label="SHA-256\nH1 = hash(H0 | E1)", fillcolor="#EAF5F1", color="#78A995"];
 e2 [label="Event 2\ncanonical fields", fillcolor="#EDF4FD", color="#86A8D4"];
 h2 [label="SHA-256\nH2 = hash(H1 | E2)", fillcolor="#EAF5F1", color="#78A995"];
 verify [label="Verifier recomputes\npredecessor + digest\nreports first broken row", fillcolor="#14263C", fontcolor="white", color="#14263C"];
 limits [label="Limits\nInput facts can be false\nAdmin can rebuild DB\nTail truncation needs external anchor", fillcolor="#FFF0EF", color="#D18A83"];
 gen->h1;e1->h1;h1->h2;e2->h2;h2->verify;verify->limits [style=dashed];
}''',
'quality_flow':'''digraph G {'''+style+'''
 rankdir=LR; label="Data-quality review and bounded correction";
 db [label="Existing database\nmay contain legacy defects", fillcolor="#14263C", fontcolor="white", color="#14263C"];
 rules [label="Seven rules\nDQ-001 … DQ-007", fillcolor="#EDF4FD", color="#86A8D4"];
 finding [label="Finding payload\nrule + severity + asset\nevidence + suggestion + limitation", fillcolor="#FFF5E6", color="#D3AE73"];
 review [label="Human evidence review", fillcolor="#F4F6F8"];
 action [label="DQ-002 only\nclose selected open link\nappend correction event", fillcolor="#EAF5F1", color="#78A995"];
 notauto [label="Other rules\nreview / investigate\nno generic auto-fix", fillcolor="#FFF0EF", color="#D18A83"];
 db->rules->finding->review;review->action;review->notauto;
}''',
}
for name,dot in graphs.items():
    src=OUT/(name+'.dot'); src.write_text(dot,encoding='utf-8')
    subprocess.run(['dot','-Tpng','-Gdpi=180',str(src),'-o',str(OUT/(name+'.png'))],check=True)
    subprocess.run(['dot','-Tsvg',str(src),'-o',str(OUT/(name+'.svg'))],check=True)
print('Generated',len(graphs),'report figures in',OUT)
