"""Set, change, show or remove the computer-timer schedule for Codex and other AI builders.

Claude users do not need this: they schedule a Claude app task (docs/SCHEDULE.md). This registers
jobs/run_update.py with the computer's own timer, for an AI builder that cannot reach the tracker page.

    python jobs/schedule.py show           what is set, and when it runs next
    python jobs/schedule.py set "weekdays 7:00"
    python jobs/schedule.py install        register the schedule in tracker.config.json with the computer
    python jobs/schedule.py remove         take it off the computer
    python jobs/schedule.py next           print the next run as an ISO time (used by run_update.py)

The schedule is plain words, kept in tracker.config.json:

    off                    no scheduled updates, only Update now
    hourly                 every hour, on the hour
    every 4 hours          every N hours, N from 2 to 23
    daily 7:00             every day at that time (24 hour clock)
    weekdays 7:00          Monday to Friday at that time
    weekly monday 7:00     once a week

Windows: a Task Scheduler task named "Build tracker update", made with schtasks.
Mac: a launchd job, ~/Library/LaunchAgents/com.buildtracker.update.plist.
Linux: a line in your crontab marked "# build-tracker".
The computer has to be on and signed in at that time. A missed run is not made up; the next one catches up.
"""
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(HOME, "tracker.config.json")
TASK = "Build tracker update"
LABEL = "com.buildtracker.update"
PLIST = os.path.expanduser(f"~/Library/LaunchAgents/{LABEL}.plist")
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def load_config():
    if not os.path.exists(CONFIG):
        sys.exit(f"No tracker.config.json yet. Copy tracker.config.example.json to {CONFIG} and fill it in.")
    return json.load(open(CONFIG, encoding="utf-8"))


def save_config(cfg):
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
        f.write("\n")


def parse(text):
    """Plain words to a rule: ("off",), ("hours", n), ("daily", h, m), ("weekdays", h, m), ("weekly", day, h, m)."""
    t = " ".join(str(text or "off").lower().replace(" at ", " ").split())
    if t in ("off", "none", "never", ""):
        return ("off",)
    if t == "hourly":
        return ("hours", 1)
    m = re.fullmatch(r"every (\d+) hours?", t)
    if m and 1 <= int(m.group(1)) <= 23:
        return ("hours", int(m.group(1)))
    m = re.fullmatch(r"(daily|weekdays) (\d{1,2}):(\d{2})", t)
    if m and int(m.group(2)) < 24 and int(m.group(3)) < 60:
        return (m.group(1), int(m.group(2)), int(m.group(3)))
    m = re.fullmatch(r"weekly (\w+) (\d{1,2}):(\d{2})", t)
    if m and m.group(1) in DAYS and int(m.group(2)) < 24 and int(m.group(3)) < 60:
        return ("weekly", DAYS.index(m.group(1)), int(m.group(2)), int(m.group(3)))
    raise ValueError(f'"{text}" is not a schedule I know. Try off, hourly, "every 4 hours", '
                     '"daily 7:00", "weekdays 7:00" or "weekly monday 7:00".')


def next_run(rule, now=None):
    now = now or dt.datetime.now().astimezone()
    if rule[0] == "off":
        return None
    if rule[0] == "hours":
        n = rule[1]
        t = now.replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1)
        while t.hour % n:
            t += dt.timedelta(hours=1)
        return t
    h, m = rule[-2], rule[-1]
    t = now.replace(hour=h, minute=m, second=0, microsecond=0)
    if t <= now:
        t += dt.timedelta(days=1)
    for _ in range(8):
        if rule[0] == "daily" or (rule[0] == "weekdays" and t.weekday() < 5) or (rule[0] == "weekly" and t.weekday() == rule[1]):
            return t
        t += dt.timedelta(days=1)
    return t


def runner():
    """The command the computer runs: this Python, run_update.py."""
    py = sys.executable
    if os.name == "nt":
        w = os.path.join(os.path.dirname(py), "pythonw.exe")  # no console window flashing up
        if os.path.exists(w):
            py = w
    return py, os.path.join(HOME, "jobs", "run_update.py")


def install(rule):
    remove(quiet=True)
    if rule[0] == "off":
        print("Schedule is off. Only Update now runs the update.")
        return
    py, script = runner()
    if os.name == "nt":
        cmd = ["schtasks", "/Create", "/F", "/TN", TASK, "/TR", f'"{py}" "{script}"']
        if rule[0] == "hours":
            cmd += ["/SC", "HOURLY", "/MO", str(rule[1]), "/ST", "00:00"]
        elif rule[0] == "daily":
            cmd += ["/SC", "DAILY", "/ST", f"{rule[1]:02d}:{rule[2]:02d}"]
        elif rule[0] == "weekdays":
            cmd += ["/SC", "WEEKLY", "/D", "MON,TUE,WED,THU,FRI", "/ST", f"{rule[1]:02d}:{rule[2]:02d}"]
        else:
            cmd += ["/SC", "WEEKLY", "/D", DAYS[rule[1]][:3].upper(), "/ST", f"{rule[2]:02d}:{rule[3]:02d}"]
        subprocess.run(cmd, check=True)
    elif sys.platform == "darwin":
        if rule[0] == "hours":
            times = [{"Hour": h, "Minute": 0} for h in range(0, 24, rule[1])]
        elif rule[0] == "daily":
            times = [{"Hour": rule[1], "Minute": rule[2]}]
        elif rule[0] == "weekdays":
            times = [{"Weekday": d, "Hour": rule[1], "Minute": rule[2]} for d in range(1, 6)]
        else:
            times = [{"Weekday": (rule[1] + 1) % 7, "Hour": rule[2], "Minute": rule[3]}]
        os.makedirs(os.path.dirname(PLIST), exist_ok=True)
        with open(PLIST, "w", encoding="utf-8") as f:
            f.write(plist(py, script, times))
        subprocess.run(["launchctl", "load", PLIST], check=True)
    else:
        if rule[0] == "hours":
            spec = f"0 */{rule[1]} * * *"
        elif rule[0] == "daily":
            spec = f"{rule[2]} {rule[1]} * * *"
        elif rule[0] == "weekdays":
            spec = f"{rule[2]} {rule[1]} * * 1-5"
        else:
            spec = f"{rule[3]} {rule[2]} * * {(rule[1] + 1) % 7}"
        old = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
        lines = [l for l in old.splitlines() if "# build-tracker" not in l]
        lines.append(f'{spec} "{py}" "{script}" # build-tracker')
        subprocess.run(["crontab", "-"], input="\n".join(lines) + "\n", text=True, check=True)
    print(f"Scheduled. Next update: {next_run(rule):%a %b %d, %I:%M %p}.")


def plist(py, script, times):
    def d(t):
        return "<dict>" + "".join(f"<key>{k}</key><integer>{v}</integer>" for k, v in t.items()) + "</dict>"
    path = os.environ.get("PATH", "/usr/bin:/bin")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>{LABEL}</string>
<key>ProgramArguments</key><array><string>{py}</string><string>{script}</string></array>
<key>EnvironmentVariables</key><dict><key>PATH</key><string>{path}</string></dict>
<key>StartCalendarInterval</key><array>{''.join(d(t) for t in times)}</array>
<key>StandardOutPath</key><string>{os.path.join(HOME, 'jobs', 'logs', 'launchd.log')}</string>
<key>StandardErrorPath</key><string>{os.path.join(HOME, 'jobs', 'logs', 'launchd.log')}</string>
</dict></plist>
"""


def remove(quiet=False):
    if os.name == "nt":
        subprocess.run(["schtasks", "/Delete", "/F", "/TN", TASK], capture_output=True)
    elif sys.platform == "darwin":
        if os.path.exists(PLIST):
            subprocess.run(["launchctl", "unload", PLIST], capture_output=True)
            os.remove(PLIST)
    else:
        old = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
        if "# build-tracker" in old:
            keep = [l for l in old.splitlines() if "# build-tracker" not in l]
            subprocess.run(["crontab", "-"], input="\n".join(keep) + "\n", text=True)
    if not quiet:
        print("Removed the scheduled update from this computer.")


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "show"
    if cmd == "set":
        if len(argv) < 3:
            sys.exit('Say the schedule, for example: python jobs/schedule.py set "weekdays 7:00"')
        text = " ".join(argv[2:])
        rule = parse(text)
        cfg = load_config()
        cfg["schedule"] = text
        save_config(cfg)
        install(rule)
    elif cmd == "install":
        install(parse(load_config().get("schedule", "off")))
    elif cmd == "remove":
        remove()
    elif cmd == "next":
        t = next_run(parse(load_config().get("schedule", "off")))
        print(t.isoformat(timespec="minutes") if t else "")
    else:
        text = load_config().get("schedule", "off")
        t = next_run(parse(text))
        print(f"Schedule: {text}." + (f" Next update: {t:%a %b %d, %I:%M %p}." if t else ""))
    if cmd in ("set", "install"):
        ai = load_config().get("ai", "claude")
        if ai == "claude":
            print("Note: the config says ai is claude. Claude users schedule a Claude app task instead (docs/SCHEDULE.md).")
        elif shutil.which(ai) is None:
            print(f"Note: the {ai} command is not on this computer's PATH yet, so the update would not run.")


if __name__ == "__main__":
    try:
        main(sys.argv)
    except ValueError as e:
        sys.exit(str(e))
