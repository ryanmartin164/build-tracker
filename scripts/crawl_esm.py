"""Crawl a jsDelivr +esm module graph and list packages that load in more than one version.

    python -I crawl_esm.py /npm/tldraw@3.15.6/+esm

In Git Bash set MSYS_NO_PATHCONV=1 first, or the leading slash is turned into a Windows path.
Every package it prints with two or more versions (and every react or react-dom line) belongs in
ONE_VERSION in build.py, so the import map loads a single copy. Two Reacts break tldraw's hooks.
Run it again whenever build.py's TLDRAW version changes.
"""
import collections
import re
import sys
import urllib.request

root = sys.argv[1]
seen, queue, total = set(), [root], 0
pat = re.compile(r'(?:from|import)\s*"(/npm/[^"]+)"')
vers = collections.defaultdict(set)
while queue:
    p = queue.pop()
    if p in seen:
        continue
    seen.add(p)
    try:
        body = urllib.request.urlopen("https://cdn.jsdelivr.net" + p, timeout=30).read().decode("utf-8", "replace")
    except Exception as e:
        print("ERR", p, e)
        continue
    total += len(body)
    for dep in pat.findall(body):
        m = re.match(r"/npm/((?:@[^/]+/)?[^@/]+)@([^/]+)", dep)
        if m:
            vers[m.group(1)].add(m.group(2))
        queue.append(dep)
print("modules", len(seen), "bytes", total)
for k in sorted(vers):
    if len(vers[k]) > 1 or k.startswith("react"):
        print(k, sorted(vers[k]))
