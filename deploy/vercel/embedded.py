"""Project the current SQLite view into a private Neo4j transaction."""
from pathlib import Path
import json, os, subprocess, tempfile, threading, tarfile, select, time
from domain import DomainError

ROOT = Path(__file__).resolve().parent
HOME = Path(tempfile.mkdtemp())
lock = threading.Lock()
worker = None

def start():
    java = HOME / "java/bin/java"
    if not java.exists():
        with tarfile.open(ROOT / "java.tgz") as archive:
            archive.extractall(HOME,filter="data")
    return subprocess.Popen([
        str(java), "-Xmx384m", "-Xms48m", "-XX:ActiveProcessorCount=2",
        "-XX:TieredStopAtLevel=1", "-Djava.io.tmpdir="+str(HOME),
        "-cp",str(ROOT)+":"+str(ROOT/"neo/lib/*"),"Projection",str(HOME/"db")
    ], cwd=HOME, env={"HOME":str(HOME),"LANG":"C.UTF-8","PATH":"/usr/bin:/bin"},
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=0)

def project(con,code="",direction="down",depth=8):
    global worker
    if direction not in ("up","down"):
        raise DomainError("Select up or down.","BAD_DIRECTION")
    assets=[dict(row) for row in con.execute("SELECT asset_code,asset_type,manufacturer,chemistry,capacity_kwh,batch_code,status,created_at FROM Asset")]
    links=[dict(row) for row in con.execute("""SELECT r.relationship_id,p.asset_code parent_code,c.asset_code child_code,
        r.relationship_type,r.valid_from,r.valid_to FROM AssetRelationship r
        JOIN Asset p ON p.asset_id=r.parent_asset_id JOIN Asset c ON c.asset_id=r.child_asset_id""")]
    data=dict(assets=assets,links=links,code=code,direction=direction,depth=max(1,min(depth,20)))
    with lock:
        try:
            if worker is None or worker.poll() is not None:
                worker=start()
            worker.stdin.write(json.dumps(data).encode()+b"\n")
            deadline=time.monotonic()+70
            while select.select([worker.stdout],[],[],max(0,deadline-time.monotonic()))[0]:
                line=worker.stdout.readline()
                if not line:
                    raise RuntimeError("Neo4j worker exited")
                if line.startswith(b"BT:"):
                    result=json.loads(line[3:])
                    if not result or (result['synced_assets'],result['synced_relationships'])!=(len(assets),len(links)):
                        raise RuntimeError("Projection mismatch")
                    return result
            raise TimeoutError
        except Exception as exc:
            print("Graph worker error",type(exc).__name__,str(exc)[:110],flush=True)
            if worker is not None:
                worker.kill()
                worker.wait()
                worker=None
            raise DomainError("Neo4j could not complete this request. Retry shortly.","GRAPH_UNAVAILABLE",503) from None
