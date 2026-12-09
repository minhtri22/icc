"""Build a bounded read-only no-model Python image for LC01 isolation fixtures.

Only newly created files within the ICC diagnostics allocation are modified.
No Python installation, OS directory, service, account or system ACL changes.
The restricting SID matches the previously observed token experiment. This
image is a dummy qualification image, not an admitted scientific runtime.
"""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import zipfile

CAP=60<<20
BASE=("python.exe","python312.dll","python3.dll","vcruntime140.dll","vcruntime140_1.dll")

def digest(data):
    return hashlib.sha256(data).hexdigest()

def ordinary(p):
    st=p.lstat()
    if getattr(st,"st_file_attributes",0)&stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise RuntimeError("reparse point forbidden: "+str(p))
    return st

def source_files(root):
    for directory,dirs,files in os.walk(root,followlinks=False):
        d=Path(directory)
        ordinary(d)
        dirs[:]=sorted(x for x in dirs if x not in ("__pycache__","site-packages"))
        for name in dirs:ordinary(d/name)
        for name in sorted(files):
            p=d/name
            if stat.S_ISREG(ordinary(p).st_mode) and p.suffix not in (".pyc",".pyo"):
                yield p

def build(root):
    root=Path(root)
    if root.exists():raise FileExistsError(root)
    root.mkdir()
    image=root/"runtime";image.mkdir()
    source=Path(sys.executable).parent
    if sys.version_info[:3]!=(3,12,10):
        raise RuntimeError("unexpected Python version")
    if digest(Path(sys.executable).read_bytes())!="4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a":
        raise RuntimeError("interpreter mismatch")
    sources=[];members=[]
    def put(rel,raw):
        path=image/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f:
            f.write(raw);f.flush();os.fsync(f.fileno())
        if path.read_bytes()!=raw:raise RuntimeError("image readback mismatch")
        members.append({"path":rel,"bytes":len(raw),"sha256":digest(raw)})
    for name in BASE:
        p=source/name
        ordinary(p);raw=p.read_bytes()
        sources.append({"path":name,"bytes":len(raw),"sha256":digest(raw)})
        put(name,raw)
    for p in source_files(source/"DLLs"):
        rel=p.relative_to(source).as_posix()
        raw=p.read_bytes()
        sources.append({"path":rel,"bytes":len(raw),"sha256":digest(raw)})
        put(rel,raw)
    zpath=image/"python312.zip"
    # Deterministic source-only standard library, no site-packages.
    with zipfile.ZipFile(zpath,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in source_files(source/"Lib"):
            rel=p.relative_to(source/"Lib").as_posix()
            raw=p.read_bytes()
            sources.append({"path":"Lib/"+rel,"bytes":len(raw),"sha256":digest(raw)})
            entry=zipfile.ZipInfo(rel,date_time=(1980,1,1,0,0,0))
            entry.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(entry,raw)
            if zpath.stat().st_size+sum(m["bytes"] for m in members)>CAP:
                raise RuntimeError("image allocation exceeded")
    with zipfile.ZipFile(zpath) as z:
        for entry in (x for x in sources if x["path"].startswith("Lib/")):
            if digest(z.read(entry["path"][4:]))!=entry["sha256"]:raise RuntimeError("stdlib zip readback")
    members.append({"path":"python312.zip","bytes":zpath.stat().st_size,"sha256":digest(zpath.read_bytes())})
    put("python312._pth",b"python312.zip\nDLLs\n.\n")
    manifest={"schema":"icc-lc01/dummy-runtime-image/1","fixture_only":True,"source_python":"3.12.10",
              "scientific_runtime":False,"site_packages":False,"source_files":sources,
              "image_members":members,"image_bytes":sum(m["bytes"] for m in members)}
    raw=(json.dumps(manifest,sort_keys=True,separators=(",",":"))+"\n").encode("ascii")
    if manifest["image_bytes"]+len(raw)>CAP:raise RuntimeError("manifest and image exceed allocation")
    p=root/"manifest.json"
    with p.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    if p.read_bytes()!=raw:raise RuntimeError("manifest readback")
    return {"fixture_only":True,"image":str(image),"manifest_sha256":digest(raw),
            "image_bytes":manifest["image_bytes"],"manifest_bytes":len(raw),
            "source_files":len(sources),"image_files":len(members),"scientific_runtime":False}
