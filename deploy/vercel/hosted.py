"""WSGI entry point for the hosted BatteryTrace lab, CPython 3.11+."""
import hashlib
import hmac
from http import HTTPStatus
from http.cookies import SimpleCookie, CookieError
from pathlib import Path
from urllib.parse import quote
import json
import os
import re
import secrets
import shutil
from urllib.parse import parse_qs
from contextlib import closing
import embedded
import time

import db
import server
from domain import DomainError

ROOT = Path(__file__).resolve().parent
import gzip, tempfile
from vercel.blob.sync import put_blob, get_blob, query_blobs
DATA = Path(tempfile.mkdtemp())
BASE = DATA / 'template.sqlite'
db.init_db(BASE)
SECRET = hmac.digest(os.environ["BLOB_READ_WRITE_TOKEN"].encode(),b"guest-cookie-v1","sha256")
LIFE = 365 * 86400
PAGES = ("/", "/index.html", "/nexus.html")
def latest(prefix):
    try:
        versions = query_blobs(prefix="lab/"+prefix+"-")
        return max((int(item.pathname.rsplit("-",1)[1].split(".")[0]) for item in versions), default=0)
    except Exception:
        raise DomainError("Could not check saved versions. Retry shortly.", "STORE",503) from None

QUERIES = {q["sql"].strip() for q in json.loads((ROOT / "sql/lab_queries.json").read_text(encoding="utf8"))}
QUERIES |= {"EXPLAIN QUERY PLAN " + q for q in QUERIES}


def cookie_value(sid):
    return sid + "." + hmac.new(SECRET, sid.encode(), hashlib.sha256).hexdigest()


def workspace(environ, writing):
    cookies = SimpleCookie()
    try:
        cookies.load(environ.get("HTTP_COOKIE", ""))
    except CookieError:
        cookies.clear()
    raw = cookies["bt_lab"].value if "bt_lab" in cookies else ""
    sid = raw.split(".")[0]
    now = int(time.time())
    if not (re.fullmatch(r"[0-9]{10}-[0-9a-f]{32}-[0-9]{1,12}", sid)
            and int(sid[:10]) <= now+60
            and hmac.compare_digest(cookie_value(sid).encode(), raw.encode())):
        sid = str(now) + "-" + secrets.token_hex(16)
        sid += "-0"
        environ["new_session"]=True
    prefix,rev=sid.rsplit("-",1)
    if environ["PATH_INFO"] in PAGES and not environ.get("new_session"):
        rev=str(max(int(rev),latest(prefix)))
        sid=prefix+"-"+rev
    target=environ["scratch"] / "guest.sqlite"
    if rev=="0":
        shutil.copyfile(BASE,target)
    else:
        try:
            target.write_bytes(gzip.decompress(get_blob("lab/"+sid+".gz",access="private").body))
        except Exception:
            raise DomainError("Could not open saved workspace. Retry shortly.","STORE",503) from None
    if writing and (target.stat().st_size>2000000):
        raise DomainError("Guest workspace limit reached.","CAPACITY",409)
    return target,sid


class Hosted(server.Handler):
    def __init__(self, env):
        self.env = env
        self.path = quote(env["PATH_INFO"], safe="/") + "?" + env.get("QUERY_STRING", "")
        self.headers = {"Content-Type": env.get("CONTENT_TYPE", ""),
                        "Content-Length": env.get("CONTENT_LENGTH") or "0",
                        "X-Demo-User": env.get("HTTP_X_DEMO_USER", "")}
        self.rfile = env["wsgi.input"]
        self.sid = None

    def _host_ok(self):
        return self.env.get("HTTP_HOST", "").lower() in ("batterytrace-nexus-divyank.vercel.app",os.getenv("VERCEL_PROJECT_PRODUCTION_URL"),os.getenv("VERCEL_URL"))

    def _send(self, status, data, ctype, extra=None):
        self.response = (status, data, ctype, extra or {})

    def serve(self):
        env = self.env
        path = env["PATH_INFO"]
        method = env["REQUEST_METHOD"]
        if method not in ("GET", "HEAD", "POST"):
            raise DomainError("Unsupported method.", "METHOD", 405)
        if method == "POST":
            if env.get("HTTP_ORIGIN") != os.environ.get("BT_ORIGIN", "https://" + env["HTTP_HOST"]):
                raise DomainError("Please submit from this site.", "ORIGIN", 403)
            if not self.headers["Content-Length"].isdigit():
                raise DomainError("Invalid length.", "LENGTH", 400)
            if path not in ("/api/sql", "/api/neo4j/sync", "/api/workspace/key", "/api/workspace/restore", "/api/events", "/api/transfers", "/api/diagnostics", "/api/relationships/close"):
                raise DomainError("Unknown path.", "NOT_FOUND", 404)
            self.payload = super()._body()
            if path == "/api/sql" and str(self.payload.get("sql", "")).strip() not in QUERIES:
                raise DomainError("Choose a built-in query on this public demo.", "LAB_ONLY", 403)
        if method == "POST" and path == "/api/workspace/restore":
            code = str(self.payload.get("key","")).strip()
            prefix=code.split(".")[0]
            if not re.fullmatch(r"[0-9]{10}-[0-9a-f]{32}",prefix) or not hmac.compare_digest(cookie_value(prefix).encode(),code.encode()):
                raise DomainError("Check your recovery key.","INVALID_KEY",400)
            rev=latest(prefix)
            if rev==0:
                raise DomainError("No saved changes found for this key.","EMPTY",404)
            self.sid=prefix+"-"+str(rev)
            return self._json(200,{"version":rev})
        writing=method=="POST" and path not in ("/api/sql","/api/neo4j/sync","/api/workspace/key")
        self.database, sid = workspace(env,writing)
        if path in PAGES:
            self.sid=sid
        if method=="POST" and path=="/api/workspace/key":
            self.sid=sid
            return self._json(200,{"key":cookie_value(sid.rsplit("-",1)[0])})
        if path.startswith("/api/neo4j/"):
            with closing(db.connect(self.database)) as con:
                if path=="/api/neo4j/status":
                    try:
                        result=embedded.project(con)
                        return self._json(200,dict(configured=True,available=True,uri=result["database"],database="neo4j",message="Connected to "+result["database"]+" · workspace isolated"))
                    except DomainError:
                        return self._json(200,dict(configured=True,available=False,message="Graph unavailable. Try again shortly."))
                if method=="POST" and path=="/api/neo4j/sync":
                    if self.headers["X-Demo-User"] not in ("U-AUD","U-MFR"):
                        raise DomainError("Choose the auditor or manufacturer role to sync.","FORBIDDEN",403)
                    return self._json(200,embedded.project(con))
                if path.startswith("/api/neo4j/lineage/"):
                    query=parse_qs(env.get("QUERY_STRING",""))
                    try:
                        depth=int(query.get("max_depth",["8"])[0])
                    except ValueError:
                        raise DomainError("Invalid depth.","BAD_DEPTH")
                    return self._json(200,embedded.project(con,path.split("/")[-1],query.get("direction",["down"])[0],depth))
                raise DomainError("Unknown graph endpoint.","NOT_FOUND",404)
        if path == "/api/health":
            with db.connect(self.database) as con:
                count = con.execute("SELECT count(*) FROM Asset").fetchone()[0]
            con.close()
            return self._json(200, {"ok":True,"assets":count,"database":"SQLite","synthetic_data":True})
        if method == "POST":
            self._post()
            if writing and 200<=self.response[0]<300:
                prefix,rev=sid.rsplit("-",1)
                nxt=prefix+"-"+str(int(rev)+1)
                try:
                    put_blob("lab/"+nxt+".gz",gzip.compress(self.database.read_bytes()),access="private",allow_overwrite=False)
                except Exception:
                    raise DomainError("Save could not be confirmed. Refresh before retrying.","SAVE",503) from None
                self.sid=nxt
        else:
            self._get()

    def _body(self):
        return self.payload


def application(environ, start_response):
    request = Hosted(environ)
    with tempfile.TemporaryDirectory() as folder:
        environ["scratch"]=Path(folder)
        request._dispatch(request.serve)
    status, data, mime, extra = request.response
    headers = [("Content-Type", mime), ("Content-Length", str(len(data))),
               ("Cache-Control", "private, no-store"), ("X-Content-Type-Options", "nosniff"),
               ("Content-Security-Policy", server.CSP), ("Referrer-Policy", "no-referrer"),
               *extra.items()]
    if request.sid:
        ttl = LIFE
        flags = "" if os.environ.get("BT_ORIGIN", "").startswith("http://127.0.0.1:") else "; Secure"
        headers.append(("Set-Cookie", f"bt_lab={cookie_value(request.sid)}; Max-Age={ttl}; Path=/; SameSite=Lax; HttpOnly{flags}"))
    start_response(f"{status} {HTTPStatus(status).phrase}", headers)
    return [] if environ["REQUEST_METHOD"] == "HEAD" else [data]
