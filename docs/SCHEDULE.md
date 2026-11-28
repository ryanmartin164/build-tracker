# Keeping the tracker up to date

The tracker updates itself in three ways. All three follow the same steps, in `jobs/UPDATE.md`: read the
project's git history since the last update, close the items whose work merged, add new items for new work, and
write a one line summary that shows at the top of the page.

| Way | Who it suits | Writes the page directly |
|---|---|---|
| A scheduled task in the Claude desktop app | Claude users. The main way | Yes |
| **Update now** on the page | Anyone, any time | Yes, through a Claude Code session |
| The computer's own timer with `jobs/run_update.py` | Codex and other AI builders | No. It leaves a file the next Claude run applies |

## 1. A Claude app scheduled task (Claude users)

The tracker page lives on claude.ai, and Claude Code only lets a run edit a claude.ai page when it runs inside
the Claude app. So the schedule lives in the Claude desktop app, not in Windows Task Scheduler or cron.

Ask Claude Code in the desktop app:

> Set up the build tracker's scheduled update for <project name>, <how often, for example weekdays at 7 am>.
> Make the prompt with `python jobs/run_update.py --task-prompt "<project name>"` from the build-tracker folder.

Claude makes a scheduled task with that prompt. Then:

1. Open **Scheduled** in the Claude app's sidebar, open the task, and press **Run now** once.
2. Answer each permission question with **Always allow**: reading the git history, and writing to the tracker's
   data. The app stores those answers on the task, so later runs go through on their own.
3. The page's header shows "Updated just now", the summary, and the schedule with the next run.

Change the schedule by asking Claude, or edit the task in the app. The app has to be open for a run to happen.
A run that comes due while it is closed happens the next time it opens.

## 2. Update now

The **Update now** button at the top of the page opens a Claude Code session with the same steps written out.
Pick the folder of your copy of the project when the app asks, then send. The page shows "asked for an update"
until the session finishes, then the new summary.

## 3. The computer's timer (Codex and other AI builders)

Codex cannot reach a claude.ai page. So on a timer it reads the history and writes what it would change to
`tracker/pending-updates.json` in the project folder. The next Claude run on the same computer (the scheduled
task, or Update now) applies that file first and deletes it.

1. Copy `tracker.config.example.json` to `tracker.config.json` in the build-tracker folder, set `"ai": "codex"`,
   and fill in each project's `name`, `folder` and `artifact_url`.
2. Pick the schedule: `python jobs/schedule.py set "weekdays 7:00"`. It understands `off`, `hourly`,
   `every 4 hours`, `daily 7:00`, `weekdays 7:00` and `weekly monday 7:00`.
3. Check it with `python jobs/schedule.py show`, try one run with `python jobs/run_update.py`, and take it off
   with `python jobs/schedule.py remove`.

On Windows it makes a Task Scheduler task called "Build tracker update". On a Mac it makes a launchd job. On
Linux it adds a line to your crontab. The computer has to be on at that time. Logs go to `jobs/logs/`.

Add `tracker/pending-updates.json` and `tracker/build/` to the project's `.gitignore`.
