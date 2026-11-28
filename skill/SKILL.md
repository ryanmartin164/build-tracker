---
name: build-tracker
description: Build or update a shared build tracker page for a project, a claude.ai page the whole team opens, showing who is working on what, what is left in priority order, what is done, a map of how the project fits together, Start buttons that open a Claude Code session with the task written out, and an Update now button that brings every item up to date from the project's history. Use when someone asks for a build tracker, project board, status page or project map, asks to add, reorder, assign or close items on a tracker, says work merged and the tracker should catch up, asks who is working on what, wants to set or change the tracker's update schedule, or wants to invite a teammate to a tracker.
---

# Build tracker

One page, three sheets. **Board**: who is working on what, the priority line, ready items, later and parked,
done, and recent activity. **Map**: a canvas of the project, boxes colored built, partly built, planned or
parked, each clickable for what it does, its files and the open work there. **Mission**: what the project is
for, what good looks like, the done bar, who does what, and dated decisions. The header shows when the tracker
last updated itself, what changed, the schedule, and the **Update now** button.

The build-tracker folder (this repo, cloned to the user's computer) holds the page and the scripts. Each project
keeps its own tracker files in a `tracker/` folder inside the project's repo, so the whole team shares them.
Below, `<home>` is the build-tracker folder and `<project>` is the project's folder.

## Where things live

- `<home>/template/tracker.html`: the page. Plain JS for the board, React and tldraw from jsDelivr for the map.
- `<project>/tracker/project.json`: name, repo, page address, roster, mission, decisions, house rules for briefs.
- `<project>/tracker/map.json`: zones, boxes (absolute x and y) and arrows.
- `<project>/tracker/items.json`: the starting list only. Once a tracker is seeded, its shared data is the truth.
- `<home>/scripts/build.py <project>/tracker`: assembles the page into `<project>/tracker/build/tracker.html`.
  `--test <file>` also writes a local copy with a stand in for the shared data.
- `<home>/scripts/seed.py <project>/tracker`: items.json to ArtifactData batch writes.
- `<home>/scripts/check_text.py <project>/tracker`: checks every sentence the page shows for dashes,
  semicolons and long sentences.
- `<home>/jobs/UPDATE.md`: the update job. `docs/SCHEDULE.md` says how to run it on a schedule.
- `<home>/reference/data-model.md`: every field of every document and file.
- `<home>/examples/starter/`: a blank project to copy into a new project's `tracker/` folder.

## The three labels

Every open item shows one label, worked out on each load and never stored.

- **Stands alone**: shares no file with other open work, touches none of `core_files` and waits on nobody.
- **Connected**: shares a file with other open work or touches a core file. The brief says to check those first.
- **Waits**: `waits_on` is set, an item in `needs` is not done, or the status is blocked.

## Update an existing tracker (the common case)

Items, owners, status and notes live in the page's shared data, collection `items`. Change them with the
`ArtifactData` tool, never by republishing the page.

1. Read first: `ArtifactData list` on `items` (limit 100). Every write to an existing item carries the
   `if_version` you just read.
2. Work merged: `update` the item with `status: "done"`, `done_on` (YYYY-MM-DD) and `pr`. New work: `set` a new
   item with the next free id (`p6`, `r11`, `l10`, or `n` plus a time code).
3. Several changes at once go in one `batch` (up to 50).
4. Catching up after a busy week: follow `jobs/UPDATE.md`.
5. Who is on what: items with `status == "doing"`. `owner` is the roster key, `started_at` the time.
6. Keep each open item's `files`, `needs` and `waits_on` true whenever you touch it.
7. Never delete an item. One that will not be built gets `status: "done"`, `done_on`, and `retired` with the
   reason.

Change the map, the mission, the roster or the page by editing the tracker folder, then run `build.py` and
`check_text.py`, and publish `<project>/tracker/build/tracker.html` with the Artifact tool and the page's
`url` (read it first with `Artifact action: read`). Leave `capabilities` out on a republish so the stored ones
stay.

## Make a tracker for a new project

1. Read the project's README, roadmap and recent history. Then interview the owner one question at a time:
   what it is for, what done looks like, what is built, what is left and in what order, who works on it, and
   where each person keeps their copy of the repo.
2. Copy `examples/starter/` to `<project>/tracker/` and write `project.json`, `map.json` and `items.json`. Give
   every open item `why`, `done_when` and `files`, written so a fresh session can act on it alone. Point each
   item's `area` at a map box. Set `tracker_home` to the build-tracker folder's path and `repo` to the GitHub
   repo (`owner/name`) once there is one.
3. `python <home>/scripts/build.py <project>/tracker --test <project>/tracker/build/test.html`, serve that build
   folder (`python -m http.server 8793 --bind 127.0.0.1`), and open `http://localhost:8793/test.html`. Check the
   board, the map, a box click, Start and Update now. Stop the server after.
4. `python <home>/scripts/check_text.py <project>/tracker` until it reports nothing to fix.
5. Publish `<project>/tracker/build/tracker.html` with `capabilities: {"db": {}, "user": {"scopes": ["profile"]}}`
   and `icon: "checklist"`. Put the address in `project.json` as `artifact_url`, rebuild, and publish the same
   file again so every brief names its tracker.
6. `python <home>/scripts/seed.py <project>/tracker` and send each printed list as one `ArtifactData batch`.
7. Set up the schedule as `docs/SCHEDULE.md` says, and run it once.
8. Add `tracker/build/` and `tracker/pending-updates.json` to the project's `.gitignore`, and commit the rest of
   `tracker/`.
9. Tell the owner the page is private until they share it: Share, add each teammate's email, pick **Editor**.
   Only an Editor can change items. Never turn on a public link.

## How Start and Update now work

Start opens a dialog with the brief, built from the item and `brief_rules`, and two links. Opening either link,
or copying the brief, marks the item `doing` under the viewer's name and logs it. Update now opens the same
dialog with the update job as the brief and records `control/refresh`.

- `claude://code/new?q=<brief>&folder=<path>` opens a new Code session in the Claude desktop app, in the
  viewer's own copy of the repo. The app asks the viewer to confirm the folder.
- `claude-cli://open?repo=<owner/name>&q=<brief>` opens Claude Code in a terminal, in a local clone of that
  repo. It works after Claude Code has run once in a terminal on that machine.
- Each viewer's name and folder are saved in their private `data/users/<id>/prefs`.
- These links can do nothing in Claude's pop out artifact window, so the dialog always shows the brief with a
  Copy button and a link to open the tracker in the browser.

## The map (tldraw inside a claude.ai page)

- tldraw 3.15.6, the last 3.x, which needs no license key. It shows a small "Made with tldraw" mark.
- Loaded as ES modules from jsDelivr's `+esm` builds. The import map in `build.py` sends every copy of React
  and ProseMirror to one version. Rerun `scripts/crawl_esm.py` after any version change.
- The page only allows stylesheets from Google Fonts, so `tldraw.css` is inlined, its fonts point at Google
  Fonts, and its icons are emptied.

## Rules

- Plain words on the page and in every brief. Run `check_text.py` before publishing.
- Never seed over live items: people have edited them. Read, then update with `if_version`.
- Never store a person's name in the shared data. Owners are roster keys, people are opaque ids.
- Keep passwords, keys and customer details out of items, notes and the map. The page is shared with the team.
