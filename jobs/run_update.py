"""Run the update job from the computer's own timer, for Codex and other AI builders.

    python jobs/run_update.py              every project in tracker.config.json
    python jobs/run_update.py "My Project"    one project, by its name in the config
    python jobs/run_update.py --dry-run    print the prompt and command, run nothing
    python jobs/run_update.py --task-prompt "My Project"   print the prompt for a Claude app scheduled task

The tracker page lives on claude.ai and only Claude can write to it. So this job has the AI read the git
history and write the changes it would make to tracker/pending-updates.json in the project. The next Claude
run (the Claude app's scheduled task, or Update now on the page) applies that file and deletes it.

Claude users do not need this script: they schedule a Claude app task (docs/SCHEDULE.md), which writes the page
directly. Claude Code turns its page tools off when the computer's timer starts it, so a timer run of Claude
could not reach the page anyway. jobs/schedule.py registers this script with the computer's timer.
"""
import datetime as dt
import os
import shutil
import subprocess
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, "jobs"))
import schedule  # noqa: E402

LOGS = os.path.join(HOME, "jobs", "logs")


def find(cmd):
    """The AI command, found even when the timer starts with a short PATH."""
    hit = shutil.which(cmd)
    if hit:
        return hit
    home = os.path.expanduser("~")
    for p in (os.path.join(home, ".local", "bin", cmd), os.path.join(home, ".local", "bin", cmd + ".exe"),
              os.path.join(home, "AppData", "Roaming", "npm", cmd + ".cmd"), "/opt/homebrew/bin/" + cmd,
              "/usr/local/bin/" + cmd):
        if os.path.exists(p):
            return p
    return None


def sh(args, cwd):
    try:
        r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=120, encoding="utf-8", errors="replace")
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def history(folder):
    """The last 100 commits on the main line with the files each touched, and pull requests when gh is signed in."""
    if sh(["git", "remote"], folder):
        sh(["git", "fetch", "--quiet"], folder)
    ref = "origin/HEAD" if sh(["git", "rev-parse", "--verify", "--quiet", "origin/HEAD"], folder) else "HEAD"
    log = sh(["git", "log", ref, "-n", "100", "--name-only", "--date=short", "--format=@@ %h %ad %s"], folder)
    out = ["### Git history, newest first (" + ref + ")", log or "(no commits, or not a git folder)"]
    if shutil.which("gh") and sh(["git", "remote"], folder):
        merged = sh(["gh", "pr", "list", "--state", "merged", "--limit", "30", "--json", "number,title,mergedAt,files",
                     "--jq", '.[] | "#\\(.number) merged \\(.mergedAt[:10]) \\(.title) | " + ([.files[].path] | join(", "))'], folder)
        opened = sh(["gh", "pr", "list", "--state", "open", "--limit", "30", "--json", "number,title",
                     "--jq", '.[] | "#\\(.number) open \\(.title)"'], folder)
        out += ["", "### Pull requests", merged or "(none merged)", opened or "(none open)"]
    return "\n".join(out)


def prompt_for(project, cfg, for_claude_task=False):
    job = open(os.path.join(HOME, "jobs", "UPDATE.md"), encoding="utf-8").read()
    lines = [
        f"- Project: {project['name']}",
        f"- Project folder: {project['folder']}",
        f"- Tracker page: {project.get('artifact_url', '')}",
        "- by: schedule",
    ]
    if for_claude_task:
        lines += [
            f"- Schedule text: {project.get('schedule') or cfg.get('schedule', 'off')}",
            "- next_run: work it out from the schedule text and the clock, as an ISO time with offset.",
            "- Now: read the clock at the start of the run (date on a Mac, Get-Date on Windows).",
            "- Use the shell only for git, gh and the clock. The only file you may change is",
            "  tracker/pending-updates.json, which you delete after applying it.",
        ]
    else:
        lines += [
            f"- Now: {dt.datetime.now().astimezone().isoformat(timespec='seconds')}",
            "- You cannot reach the tracker page from here. Follow \"Without the shared data\": write",
            "  tracker/pending-updates.json in the project folder and change nothing else.",
            "",
            "The history below was read for you. When tracker/pending-updates.json already exists, add to it",
            "rather than starting over.",
            "",
            history(project["folder"]),
        ]
    return job.rstrip() + "\n\n" + "\n".join(lines) + "\n"


def command_for(ai, prompt):
    if ai == "codex":
        exe = find("codex")
        return exe and [exe, "exec", "--sandbox", "workspace-write", prompt]
    return None


def log(path, text):
    print(text)
    with open(path, "a", encoding="utf-8") as f:
        f.write(text + "\n")


def main(argv):
    dry = "--dry-run" in argv
    task = "--task-prompt" in argv
    names = [a for a in argv[1:] if not a.startswith("--")]
    cfg = schedule.load_config()
    ai = cfg.get("ai", "claude")
    os.makedirs(LOGS, exist_ok=True)
    log_path = os.path.join(LOGS, dt.date.today().isoformat() + ".log")
    worst = 0
    for project in cfg.get("projects", []):
        if names and project["name"] not in names:
            continue
        stamp = dt.datetime.now().strftime("%H:%M")
        if task:
            print(prompt_for(project, cfg, for_claude_task=True))
            continue
        if ai == "claude":
            log(log_path, f"{stamp} {project['name']}: Claude users schedule a Claude app task instead of this "
                          "script. See docs/SCHEDULE.md.")
            continue
        if not os.path.isdir(project.get("folder", "")):
            log(log_path, f"{stamp} {project['name']}: skipped, the config needs the project's folder")
            continue
        prompt = prompt_for(project, cfg)
        cmd = command_for(ai, prompt)
        if not cmd:
            log(log_path, f"{stamp} {project['name']}: the {ai} command is not on this computer, or is not supported yet")
            worst = 1
            continue
        if dry:
            print(prompt)
            print("command:", cmd[0], *cmd[1:-1], "<the prompt above>")
            continue
        r = subprocess.run(cmd, cwd=project["folder"], capture_output=True, text=True, timeout=1800,
                           encoding="utf-8", errors="replace")
        log(log_path, f"{stamp} {project['name']}: exit {r.returncode}\n{r.stdout.strip()[-3000:]}\n"
                      f"{r.stderr.strip()[-1000:]}\n")
        worst = max(worst, r.returncode)
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv))
