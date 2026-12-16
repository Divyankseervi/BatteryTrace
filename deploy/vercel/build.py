from pathlib import Path
import shutil, sys
config=Path(__file__).resolve().parent
project=config.parents[1]
output=Path(sys.argv[1]).resolve()
root=output/"runtime"
for pat in ["*.py","*.html","static/*","sql/*","research/benchmark_results.json"]:
 for src in project.glob(pat):
  if src.is_file():
   dest=root/src.relative_to(project)
   dest.parent.mkdir(exist_ok=True)
   shutil.copyfile(src,dest)
def replace(file,old,new):
 p=root/file;s=p.read_text(encoding="utf8")
 assert old in s,old
 p.write_text(s.replace(old,new),encoding="utf8")
replace("server.py","db.connect()","db.connect(self.database)")
replace("server.py","sqlguard.run_query(str(self._body().get('sql', '')))","sqlguard.run_query(str(self._body().get('sql', '')), self.database)")
replace("index.html","Local prototype","Guest workspace · 7 days")
replace("index.html","Synthetic records · SQLite","Synthetic data only · SQLite")
replace("static/redesign.js","the local SQLite database","your SQLite workspace")
replace("static/app.js",'id="sqlbox"', 'id="sqlbox" readonly')
replace("static/app.js","Read-only sandbox","Hosted demo · built-in queries only")
replace("static/nexus.js","● SYNTHETIC DATASET","● GUEST DEMO · 7 DAYS")
replace("static/nexus.js","Demo roles are not authentication. Records are educational examples, not certified real-world measurements.","Your changes stay in this browser’s workspace. Synthetic records only.")
replace("static/workflows.js","through the local API","through the hosted API")
replace("static/nexus.js","Do not expose writable endpoints to the public Internet.","Use only synthetic data in your guest workspace.")

# Public lab dates use the VIT calendar on both sides of the API.
replace("domain.py","datetime.date.today()", "datetime.datetime.now(datetime.timezone(datetime.timedelta(minutes=330))).date()")
today="new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Kolkata'}).format(new Date())"
replace("static/app.js","new Date().toISOString().slice(0, 10)",today)
replace("static/redesign.js", '''    const d = new Date();
    const local = new Date(d.getTime() - d.getTimezoneOffset() * 60000);
    return local.toISOString().slice(0, 10);''', "    return "+today+";")
shutil.copytree(root/"static",output/"public/static",dirs_exist_ok=True)
(output/"api").mkdir(exist_ok=True)
shutil.copyfile(config/"index.py",output/"api/index.py")
shutil.copyfile(config/"hosted.py",root/"hosted.py")
for name in ("requirements.txt","vercel.json",".vercelignore"):
 shutil.copyfile(config/name,output/name)
