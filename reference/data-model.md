# Tracker data model

## Shared data (the artifact's `db`)

Default access rules: everyone the artifact is shared with reads; Contributors and up write. Each viewer's
`data/users/<id>/` subtree is private to them.

### `items/<id>`

| Field | Type | Meaning |
|---|---|---|
| `title` | string | What needs doing, in a few words |
| `lane` | `priority` / `ready` / `later` / `done` | Which list it sits in. A `done` status always shows under Done |
| `rank` | number | Order inside its lane, 1 first. 99 for new items |
| `status` | `todo` / `doing` / `blocked` / `done` / `parked` | `doing` puts it under Working now |
| `owner` | roster key or `""` | Whose it is (such as `owner`, `sam`) |
| `help` | string | Roster keys, comma separated, who weigh in |
| `milestone` | string | Roadmap milestone, e.g. `M2` |
| `area` | map box id or `""` | Which box on the map it belongs to |
| `why` | string | The task, written so a fresh session can act on it |
| `done_when` | string | How anyone can tell it is finished |
| `files` | string | The repo files the work touches, comma separated, each from the repo root (`src/app/main.py`). A folder ends in `/` and covers every file under it. A bare name with no folder matches that name in any folder. The labels are worked out from this list, so keep it true |
| `pr` | string | Pull request numbers once done |
| `done_on` | YYYY-MM-DD | Set when marked done |
| `started_at`, `started_by` | ISO time, user id | Set by Start |
| `notes` | list of `{on, who, text}` | Last 20 notes |
| `needs` | list of item ids | Items that must be done before this one can start. Empty when none |
| `waits_on` | string | The person or thing it waits for, in plain words, such as "Sam's price list" or "the supplier's reply". Empty when none |
| `retired` | string | Set only on an item closed without being built: the reason. It goes with `status: "done"` and `done_on`, and the page shows it as Retired. Items are never deleted |
| `updated_at`, `updated_by`, `created_at`, `created_by`, `seeded_at` | | Housekeeping |

The three labels are never stored. The page works one out for every open item on each load and each change:

- **Waits** when `waits_on` is set, when an item in `needs` is not done, or when the status is `blocked`. The card names who or what.
- **Connected** otherwise, when a file in `files` is also in another open item's list (done and parked items do not count), or touches one of the project's `core_files`. The card names the files and the items it shares them with, and its brief tells the session to check those items first.
- **Stands alone** otherwise.

The board's switch, Show only what can start now, keeps the items with status `todo` whose label is not Waits.

Item ids: `p` priority, `r` ready, `l` later, `d` done when seeded; `n` plus a time code when added on the page.

### `activity/<auto id>`

`{at, by, who, item, title, action}`: one row per start, status change, owner change, note or added item.
The page shows the newest 20. Prune old rows if the database ever nears its 25,000 document cap.

### `control/status`, `control/schedule`, `control/refresh`

Written by the update job (`jobs/UPDATE.md`) and the Update now button. The page shows them in its header.

| Document | Fields |
|---|---|
| `control/status` | `last_run` (ISO time), `last_commit` (the newest commit the job read), `summary` (one plain sentence), `by` (`schedule` or `update now`), `changed` (item ids) |
| `control/schedule` | `text` (the schedule in plain words), `next_run` (ISO time) |
| `control/refresh` | `requested_at`, `by` (user id), `who` (roster key): set when someone presses Update now |

### `data/users/<id>/prefs`

`{key, folder}`: the viewer's roster key and the folder of their copy of the repo. Private to them.

## Project folder

### `project.json`

`slug`, `name`, `title` (the page title, two to four words), `description`, `repo` (`owner/name`),
`repo_folder_name`, `artifact_url`, `updated`, `roster` (list of `{key, name, full, role, folder, match}`;
`match` lists lowercase words found in the person's profile name), `mission` (`purpose`, `now`, `not`,
`good` as `[label, text]` pairs, `done_bar`, `product`), `decisions` (`[date, text]` pairs, newest first),
`brief_rules` (the house rules pasted into every brief), `core_files` (repo paths of the project's shared core:
an open item that touches one is Connected), `core_rule` (optional: the line a brief adds when an item touches
the core), `tracker_home` (optional: where the build-tracker folder is, named in the Update now brief).

Optional wording for the page: `brief_first` (the "First read" line of a brief),
`map_intro` (the text beside the map), `start_help` (the "How Start works" text), `start_manual` (the end of the
Start dialog's "Nothing happened?" hint). An empty `repo` means the app is not on GitHub yet: the header says so,
the terminal link and the Worktree hint are hidden, and the brief names `repo_folder_name` as the project folder.

### `map.json`

`box` (`{w, h}` for every box), `zones` (`{id, label, x, y, w, h}`; keep labels short, they are cut to
the frame's width), `nodes` (`{id, zone, x, y, label, sub, status, what}`; x and y are absolute page
coordinates; status `built`, `partial`, `planned` or `parked`), `edges` (`[from, to]` or
`[from, to, "dashed"]` for planned links). The build stops if an edge or zone name does not exist.

### `items.json`

A list of items in the shape above plus `id`. Used once to seed a new tracker, or with
`seed.py --only` to add new items.
