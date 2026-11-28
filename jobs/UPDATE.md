# The update job

Bring one project's build tracker up to date from the project's own history. A Claude app scheduled task runs
these steps on the schedule the user picked, Update now on the page opens a session with the same steps, and
`jobs/run_update.py` runs them for Codex and other AI builders from the computer's timer. The lines under
"This run" at the bottom are filled in by whoever starts the job.

## What you need

- The project folder, named under "This run".
- The tracker page's address, named under "This run".
- A way to read and write the page's shared data. In Claude Code that is the **ArtifactData** tool. If you have
  no such tool, skip to "Without the shared data".

## Steps

0. **Apply what other AI builders left.** If `tracker/pending-updates.json` exists in the project folder, apply
   its writes with ArtifactData (read each item first and pass its `if_version`; skip a write whose item has
   changed in a way that conflicts, and say so), then delete the file.
1. **Read the tracker.** ArtifactData `get` on `control/status` (it may not exist yet), then `list` on `items`
   with limit 100, and keep each item's version.
2. **Read what happened.** If the history is already given under "This run", use it. Otherwise run
   `git fetch --quiet` when the project has a remote, then read the commits after `control/status.last_commit`:
   `git log --name-only --format="%h %ad %s" --date=short <last_commit>..origin/HEAD`. Use `main` in place of
   `origin/HEAD` when the project has no remote, and read the last 50 commits when there is no last commit. If
   `gh` is installed and signed in, also run `gh pr list --state merged --limit 30` and `gh pr list --state open`.
   If the project has `docs/ROADMAP.md`, read it.
3. **Match the work to the items.**
   - An item whose work has merged: `update` it with `status: "done"`, `done_on` (today, YYYY-MM-DD), and `pr`
     (the pull request numbers, comma separated) when there is one. Match by the files the commits touched
     against the item's `files`, and by the words of the commit or pull request against the item's title and
     `done_when`. When you are not sure, add a note instead of closing it: `{on, who: "update", text}`.
   - An item with an open pull request: leave its status and add a note that names the pull request.
   - New work the history or roadmap shows that no item covers: `set` a new item with id `n` plus a time code
     (for example `n` and the current time in base 36), `lane: "ready"`, `status: "todo"`, `rank: 99`, and
     `why`, `done_when`, `files`, `needs`, `waits_on` written so a fresh session could act on it alone.
   - Keep every open item's `files`, `needs` and `waits_on` true whenever you touch it.
   - Never delete an item. One that will not be built gets `status: "done"`, `done_on`, and `retired` with the
     reason.
   - Every write to an existing item carries the `if_version` you read. Send several changes as one `batch`.
4. **Write what you did.** `set` `control/status` with `last_run` (now, ISO time with offset), `last_commit`
   (the newest commit id you read), `summary` (one plain sentence: what changed, or "Nothing new since the last
   update."), `by` (`"schedule"` or `"update now"`), and `changed` (the item ids you changed). Then `set`
   `control/schedule` with `text` and `next_run` from "This run" when they are given.
5. **Log it.** `set` one document in `activity`, with an id of your choosing:
   `{at: now, by: "", who: "", item: "", title: "Update", action: <your summary>}`.
6. **Reply** with the item ids you changed and why, in two or three plain sentences.

## Rules

- Change only the tracker's shared data. Do not edit, commit or push anything in the project, except
  `tracker/pending-updates.json` as this job describes.
- Do not run the project's code or tests. Reading git history and files is enough.
- Plain words in every note and title. No dashes as punctuation.
- If the page cannot be reached and you are not on the "Without the shared data" path, stop and say so.

## Without the shared data

Codex and other AI builders cannot reach a claude.ai page. Do steps 2 and 3 on paper instead: write the changes
you would make to `tracker/pending-updates.json` in the project folder, as a JSON list of writes, and stop.

```json
[
  {"op": "update", "collection": "items", "doc_id": "p2", "data": {"status": "done", "done_on": "2026-12-01", "pr": "14"}},
  {"op": "set", "collection": "items", "doc_id": "nmj3k9a", "data": {"title": "...", "lane": "ready", "status": "todo", "rank": 99, "why": "...", "done_when": "...", "files": "...", "needs": [], "waits_on": ""}},
  {"op": "note", "collection": "items", "doc_id": "p3", "data": {"on": "2026-12-01", "who": "update", "text": "..."}}
]
```

Add a last entry `{"op": "status", "data": {"last_commit": "<newest commit id>", "summary": "..."}}`. If the file
already exists, add to its list rather than replacing it. You cannot see the items, so match by the item ids
and titles the history names, and say so in a note when you are guessing. The next Claude run applies the file
in step 0 and deletes it.

## This run
