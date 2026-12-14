#!/usr/bin/env python3
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def load(p): return json.loads((root/p).read_text(encoding="utf-8"))
def check(ok,msg):
    if not ok: raise SystemExit("FAIL: "+msg)
h,m,i=map(load,["HEAD.json","manifest.json","PUBLIC/INDEX.json"])
n=h["last_chapter"]
check(h["project"]==m["project"]==i["project"]=="UNKNOWN/001","project")
check(n==m["last_chapter"]==i["last_chapter"],"counters")
paths=m["paths"]
check(len(paths)==len(set(paths)),"duplicates")
for p in paths: check(not Path(p).is_absolute() and ".." not in Path(p).parts and (root/p).is_file(),"path "+p)
actual={str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and not {".git","__pycache__"}.intersection(p.relative_to(root).parts)}
check(actual==set(paths),"manifest inventory")
check(len(i["chapters"])==n,"chapter count")
for j,c in enumerate(i["chapters"],1):
    path=f"CHAPTERS/CH-{j:04}.md"
    check(c["number"]==j and c["path"]==path and path in paths and (root/path).stat().st_size>0,"chapter sequence")
cp=load(h["latest_checkpoint"])
check(cp["project"]==h["project"] and cp["last_chapter"]==n,"checkpoint")
check(cp["checkpoint"]==f"UNKNOWN-SAVE-{n:04}" and h["latest_checkpoint"]==f"CHECKPOINTS/SAVE-{n:04}.json","checkpoint ID")
check(cp["audit"]==h["latest_audit"]==f"AUDIT/AUDIT-{n:04}.md" and cp["audit"] in paths,"audit")
check(cp["chapter_path"]==(f"CHAPTERS/CH-{n:04}.md" if n else None),"chapter path")
check({str(p.relative_to(root)) for p in (root/"CHAPTERS").glob("CH-*.md")}=={c["path"] for c in i["chapters"]},"chapter inventory")
print(f"PASS structural archive UNKNOWN/001 — chapter {n:04}")
