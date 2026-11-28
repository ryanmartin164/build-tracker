"""Turn a project's items.json into ArtifactData batch writes for the tracker's shared data.

    python seed.py <project folder> [--only p1,r3] [--out folder]

Writes one JSON file per item (default <project folder>/build/seed/) and prints the `writes` list for
one ArtifactData "batch" call per 50 items (collection "items", op "set"). Use it to seed a NEW tracker,
or with --only to add new items. Never re-seed items that already exist in the shared data: people
have changed them since. Read the live item and update it with if_version instead.
"""
import argparse
import json
import os

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--only")
ap.add_argument("--out")
a = ap.parse_args()

items = json.load(open(os.path.join(a.project, "items.json"), encoding="utf-8"))
if a.only:
    keep = {x.strip() for x in a.only.split(",")}
    items = [it for it in items if it["id"] in keep]
out = os.path.abspath(a.out or os.path.join(a.project, "build", "seed"))
os.makedirs(out, exist_ok=True)
writes = []
for it in items:
    body = {k: v for k, v in it.items() if k != "id"}
    for k in ("owner", "help", "milestone", "area", "why", "done_when", "files"):
        body.setdefault(k, "")
    path = os.path.join(out, it["id"] + ".json").replace(os.sep, "/")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    writes.append({"op": "set", "collection": "items", "doc_id": it["id"], "file_path": path})
for i in range(0, len(writes), 50):
    print(f"--- batch {i // 50 + 1}: {len(writes[i:i + 50])} writes")
    print(json.dumps(writes[i:i + 50]))
