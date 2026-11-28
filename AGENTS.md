# Instructions for AI builders

This repo is the build tracker: a claude.ai page for a project's team, the scripts that build and seed it, and
the job that keeps it up to date. Any AI builder can work on this repo. Only Claude Code can write to a live
tracker page, because the page lives on claude.ai and its data is reached through Claude Code's `ArtifactData`
tool.

## What to read

- [skill/SKILL.md](skill/SKILL.md): how to make a tracker for a project and how to update one. Claude Code gets
  it as a skill after `python scripts/install_skill.py`. Other builders read it directly.
- [jobs/UPDATE.md](jobs/UPDATE.md): the update job, step by step. Builders without `ArtifactData` follow its
  "Without the shared data" section.
- [docs/SCHEDULE.md](docs/SCHEDULE.md): the three ways the job runs.
- [reference/data-model.md](reference/data-model.md): every field the page stores.

## Layout

| Path | What it is |
|---|---|
| `template/tracker.html` | The page. Placeholders the build fills: `@@TITLE@@`, `/*@@IMPORTMAP@@*/`, `/*@@TLDRAW_CSS@@*/`, `/*@@CONFIG@@*/null`, `/*@@MAP@@*/null`, `/*@@FONTS@@*/{}` |
| `scripts/` | `build.py`, `seed.py`, `check_text.py`, `crawl_esm.py`, `install_skill.py` |
| `jobs/` | `UPDATE.md`, `run_update.py` (the computer timer path), `schedule.py` (registers it) |
| `examples/starter/` | A blank project's `tracker/` folder, also the demo |
| `tests/` | `python tests/test_build.py` runs them all |

## Rules for changes

- Run `python tests/test_build.py` before you send a change. It builds the starter page, checks its text, tests
  the schedule parser, and scans the repo for private details.
- Plain words on the page and in every brief. No dashes as punctuation.
- Never put a real person's email, a real project's data, keys or tokens in this repo.
- Keep the page working inside claude.ai's rules: scripts only from the allowed CDNs, stylesheets only from Google
  Fonts, everything else inline.
