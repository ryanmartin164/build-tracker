"""Check every sentence a tracker shows people for the habits that make text hard to read.

    python check_text.py <tracker folder>

Pulls the readable text out of project.json, items.json, map.json and the page template, writes it to
<tracker folder>/build/text.txt, and checks it:

  FAIL  an em dash or en dash, or a spaced hyphen used as a dash
  WARN  a semicolon, or a sentence over 45 words

Exit code 0 when there is no FAIL, 1 otherwise. Fix the WARN lines a human editor would fix too.
To run your own checker instead, set BUILD_TRACKER_TEXT_CHECK to a command; it gets the text file's path
as its last argument and its exit code is used.
"""
import json
import os
import re
import shlex
import subprocess
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_KEYS = {"files", "sub", "id", "area", "folder", "match", "repo", "artifact_url", "slug", "tracker_home"}


def strings(o, out):
    if isinstance(o, str):
        if " " in o and not o.startswith(("C:", "http", "/", "~")):
            out.append(o)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in SKIP_KEYS:
                strings(v, out)
    elif isinstance(o, list):
        for v in o:
            strings(v, out)


def collect(proj):
    out = []
    for f in ("project.json", "items.json", "map.json"):
        path = os.path.join(proj, f)
        if os.path.exists(path):
            strings(json.load(open(path, encoding="utf-8")), out)
    page = open(os.path.join(HOME, "template", "tracker.html"), encoding="utf-8").read()
    html = re.sub(r"<(style|script)[^>]*>.*?</\1>", "", page, flags=re.S)
    out.append(re.sub(r"<[^>]+>", "\n", html))
    out += re.findall(r'"([A-Z][^"]{12,})"', page)
    return out


def check(text):
    fails, warns = [], []
    for n, line in enumerate(text.splitlines(), 1):
        if re.search("[–—]", line) or re.search(r"\w \- \w", line):
            fails.append(f"line {n}: a dash used as punctuation: {line.strip()[:90]}")
        if ";" in line and not re.search(r"&\w+;", line):
            warns.append(f"line {n}: a semicolon: {line.strip()[:90]}")
        for sentence in re.split(r"(?<=[.!?])\s+", line):
            if len(sentence.split()) > 45:
                warns.append(f"line {n}: a sentence of {len(sentence.split())} words: {sentence[:70]}")
    return fails, warns


def main(proj):
    os.makedirs(os.path.join(proj, "build"), exist_ok=True)
    path = os.path.join(proj, "build", "text.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(collect(proj)))
    own = os.environ.get("BUILD_TRACKER_TEXT_CHECK")
    if own:
        return subprocess.run(shlex.split(own) + [path]).returncode
    fails, warns = check(open(path, encoding="utf-8").read())
    for f in fails:
        print("FAIL", f)
    for w in warns:
        print("WARN", w)
    print(f"{len(fails)} to fix, {len(warns)} to look at")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
