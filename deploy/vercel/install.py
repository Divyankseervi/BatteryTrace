"""Fetch pinned Linux binaries at Vercel build time. No database credentials."""
from pathlib import Path
import hashlib, tarfile, tempfile, shutil, subprocess

def fetch(url, expected, folder, select):
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp)/"bundle.tgz"
        subprocess.run(["curl","-fsSL","--retry","3",url,"-o",str(archive)],check=True)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:
            raise RuntimeError("Unexpected distribution checksum for "+folder)
        with tarfile.open(archive) as bundle:
            for item in bundle:
                rel=item.name.partition("/")[2]
                if not item.isfile() or not select(rel):
                    continue
                dest=Path("runtime")/folder/rel
                dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open("wb") as out:
                    shutil.copyfileobj(bundle.extractfile(item),out)
                dest.chmod(item.mode & 0o777)
fetch("https://cdn.azul.com/zulu/bin/zulu17.70.201-ca-jre17.0.21.1-linux_x64.tar.gz",
      "1e4637d81dabcca728cf8a2dd94bd081eb232fe941b4773ddddea2893fbd163a","java",lambda p:True)
fetch("https://dist.neo4j.org/neo4j-community-5.26.0-unix.tar.gz",
      "ad8ac3398606145502b8f489530bbd39333707ae4668156af16b6086b5b037d7","neo",lambda p:(p.startswith("lib/") and not p.startswith(("lib/neo4j-browser","lib/parquet-","lib/arrow-","lib/snappy-","lib/proto-google-"))) or p.startswith(("LICENSE","NOTICE")))
subprocess.run(["runtime/java/bin/java","-version"],check=True)

with tarfile.open("runtime/java.tgz","w:gz",compresslevel=4) as tar:
    tar.add("runtime/java",arcname="java")
shutil.rmtree("runtime/java")
