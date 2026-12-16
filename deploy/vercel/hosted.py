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
import threading
import time

import db
import server
from domain import DomainError

ROOT = Path(__file__).resolve().parent
import gzip, tempfile
from vercel.blob.sync import put_blob, get_blob
DATA = Path(tempfile.mkdtemp())
BASE = DATA / 'template.sqlite'
db.init_db(BASE)
SECRET = hmac.digest(os.environ["BLOB_READ_WRITE_TOKEN"].encode(),b"guest-cookie-v1","sha256")
LIFE = 7 * 86400
LOCK = threading.Lock()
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
    if not (re.fullmatch(r"[0-9]{10}-[0-9a-f]{32}-[0-9]{1,5}", sid)
            and now - LIFE < int(sid[:10]) <= now
            and hmac.compare_digest(cookie_value(sid).encode(), raw.encode())):
        sid = str(now) + "-" + secrets.token_hex(16)
        sid += "-0"
        environ["new_session"]=True
    prefix,rev=sid.rsplit("-",1)
    target=environ["scratch"] / "guest.sqlite"
    if rev=="0":
        shutil.copyfile(BASE,target)
    else:
        try:
            target.write_bytes(gzip.decompress(get_blob("lab/"+sid+".gz",access="private").body))
        except Exception:
            raise DomainError("Could not open saved workspace. Retry shortly.","STORE",503) from None
    if writing and (target.stat().st_size>2000000 or int(rev)>=250):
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
        if path.startswith("/api/neo4j/") and path != "/api/neo4j/status":
            raise DomainError("Neo4j is available in the local lab only.", "GRAPH_DISABLED", 503)
        if method == "POST":
            if env.get("HTTP_ORIGIN") != os.environ.get("BT_ORIGIN", "https://" + env["HTTP_HOST"]):
                raise DomainError("Please submit from this site.", "ORIGIN", 403)
            if not self.headers["Content-Length"].isdigit():
                raise DomainError("Invalid length.", "LENGTH", 400)
            if path not in ("/api/sql", "/api/events", "/api/transfers", "/api/diagnostics", "/api/relationships/close"):
                raise DomainError("Unknown path.", "NOT_FOUND", 404)
            self.payload = super()._body()
            if path == "/api/sql" and str(self.payload.get("sql", "")).strip() not in QUERIES:
                raise DomainError("Choose a built-in query on this public demo.", "LAB_ONLY", 403)
        self.database, sid = workspace(env, method == "POST" and path != "/api/sql")
        if env.get("new_session") and path in ("/", "/index.html", "/nexus.html"):
            self.sid = sid
        if path == "/api/health":
            with db.connect(self.database) as con:
                count = con.execute("SELECT count(*) FROM Asset").fetchone()[0]
            con.close()
            return self._json(200, {"ok":True,"assets":count,"database":"SQLite","synthetic_data":True})
        if method == "POST":
            self._post()
            if path != "/api/sql" and 200<=self.response[0]<300:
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
        ttl = max(0, int(request.sid[:10]) + LIFE - int(time.time()))
        flags = "" if os.environ.get("BT_ORIGIN", "").startswith("http://127.0.0.1:") else "; Secure"
        headers.append(("Set-Cookie", f"bt_lab={cookie_value(request.sid)}; Max-Age={ttl}; Path=/; SameSite=Lax; HttpOnly{flags}"))
    start_response(f"{status} {HTTPStatus(status).phrase}", headers)
    return [] if environ["REQUEST_METHOD"] == "HEAD" else [data]
