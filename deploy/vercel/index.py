import sys
from pathlib import Path
from urllib.parse import parse_qsl,urlencode
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"runtime"))
from hosted import application

def app(environ,start_response):
    pairs=parse_qsl(environ.get("QUERY_STRING",""),keep_blank_values=True)
    if environ.get("PATH_INFO") in ("/api/index","/api/index.py"):
        environ["PATH_INFO"]=dict(pairs).get("btpath","/")
    environ["QUERY_STRING"]=urlencode([(k,v) for k,v in pairs if k!="btpath"])
    return application(environ,start_response)
