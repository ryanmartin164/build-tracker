"""The build tracker's tests. Run from anywhere: python tests/test_build.py

Builds the starter page, checks its text, tests the schedule parser and the update job's prompts, and scans
the repo for private details. Prints ALL PASSED or SOMETHING FAILED, and exits 0 or 1.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, "jobs"))
sys.path.insert(0, os.path.join(HOME, "scripts"))
import schedule  # noqa: E402
import check_text  # noqa: E402

FAILS = []


def check(name, ok, detail=""):
    print(("ok    " if ok else "FAIL  ") + name + (f": {detail}" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def test_build():
    out = tempfile.mkdtemp()
    page, test = os.path.join(out, "tracker.html"), os.path.join(out, "test.html")
    r = subprocess.run([sys.executable, os.path.join(HOME, "scripts", "build.py"), os.path.join(HOME, "examples", "starter"),
                        "--out", page, "--test", test], capture_output=True, text=True)
    check("starter page builds", r.returncode == 0, r.stderr[-300:])
    if r.returncode:
        return
    html = open(page, encoding="utf-8").read()
    check("every placeholder filled", "@@" not in html, re.findall(r".{20}@@.{20}", html)[:2])
    check("page has its title", "<title>Project Build Tracker</title>" in html)
    for el in ('id="updateBtn"', 'id="tbSchedule"', 'id="lastSummary"', 'function updateBrief', 'control/refresh'):
        check(f"page has {el}", el in html)
    check("page under 16 MB", len(html.encode()) < 16_000_000)
    srcs = re.findall(r'(?:src|href)="(https?://[^"]+)"', html)
    allowed = ("https://cdn.jsdelivr.net/npm/", "https://fonts.googleapis.com", "https://fonts.gstatic.com", "https://tldraw.dev")
    check("only allowed outside hosts", all(s.startswith(allowed) for s in srcs), [s for s in srcs if not s.startswith(allowed)][:3])


def test_text():
    fails, _ = check_text.check("\n".join(check_text.collect(os.path.join(HOME, "examples", "starter"))))
    check("starter text has no dashes as punctuation", not fails, fails[:2])
    f, _ = check_text.check("A plain line — with a dash.")
    check("text check catches an em dash", bool(f))


def test_schedule():
    sat = dt.datetime(2026, 11, 28, 9, 30).astimezone()
    cases = {
        "off": None,
        "hourly": (2026, 11, 28, 10, 0),
        "every 4 hours": (2026, 11, 28, 12, 0),
        "daily 7:00": (2026, 11, 29, 7, 0),
        "Daily at 18:15": (2026, 11, 28, 18, 15),
        "weekdays 7:00": (2026, 11, 30, 7, 0),
        "weekly friday 16:30": (2026, 12, 4, 16, 30),
    }
    for text, want in cases.items():
        got = schedule.next_run(schedule.parse(text), sat)
        got = got and (got.year, got.month, got.day, got.hour, got.minute)
        check(f"schedule '{text}'", got == want, f"got {got}, want {want}")
    for bad in ("sometimes", "daily 25:00", "every 30 hours"):
        try:
            schedule.parse(bad)
            check(f"schedule refuses '{bad}'", False)
        except ValueError:
            check(f"schedule refuses '{bad}'", True)


def test_job_prompts():
    import run_update
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
        open(os.path.join(d, "a.txt"), "w").write("x")
        subprocess.run(["git", "-C", d, "add", "."], check=True)
        subprocess.run(["git", "-C", d, "-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-q", "-m", "Add the zebra widget"], check=True)
        proj = {"name": "T", "folder": d, "artifact_url": "https://claude.ai/artifact/example"}
        p = run_update.prompt_for(proj, {"schedule": "daily 7:00"})
        check("timer prompt carries the git history", "zebra widget" in p and "a.txt" in p)
        check("timer prompt sends the AI to the pending file", "pending-updates.json" in p)
        t = run_update.prompt_for(proj, {"schedule": "daily 7:00"}, for_claude_task=True)
        check("app task prompt names the page and schedule", "claude.ai/artifact/example" in t and "daily 7:00" in t)
        check("app task prompt has no frozen history", "zebra widget" not in t)


PRIVATE = [r"jordantrotter", r"tractlogic", r"\bavid\b", r"ryanmartin164@", r"5martinashley", r"\bWil\b", r"\bWaters\b",
           r"Site Planner", r"\bAiken\b", r"Creighton", r"gho_[A-Za-z0-9]", r"sk-ant-", r"NctR8yHU", r"RZD3foo9"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
EMAIL_OK = ("example.com", "noreply@anthropic.com")


def test_private():
    files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=HOME,
                           capture_output=True, text=True).stdout.split()
    hits = []
    for f in files:
        if f.startswith("tests/") or f.endswith((".png", ".jpg", ".css")):
            continue
        text = open(os.path.join(HOME, f), encoding="utf-8", errors="ignore").read()
        for pat in PRIVATE:
            if re.search(pat, text, 0 if re.search("[A-Z]", pat) else re.I):
                hits.append(f"{f}: {pat}")
        for m in EMAIL.findall(text):
            if not m.endswith(EMAIL_OK) and "@" in m and not re.match(r"^[\w.-]+@\d", m):
                hits.append(f"{f}: {m}")
    check("no private details in the repo", not hits, hits[:5])


if __name__ == "__main__":
    for t in (test_build, test_text, test_schedule, test_job_prompts, test_private):
        try:
            t()
        except Exception as e:  # a test that crashes is a failure, not a stop
            check(t.__name__, False, repr(e))
    print("ALL PASSED" if not FAILS else f"SOMETHING FAILED ({len(FAILS)})")
    sys.exit(1 if FAILS else 0)
