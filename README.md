# Build tracker

A shared page that shows a project's team what is being built, by whom, and what comes next. It keeps itself up
to date from the project's history, and one click hands any task to an AI builder with the work already written
out.

The page has three sheets:

- **Board**: who is working on what right now, the priority line, what is ready, what is later, what is done,
  and recent activity. Each item carries a label: *Stands alone* (safe to start), *Connected* (shares files with
  other open work) or *Waits* (needs something first).
- **Map**: a drawing of how the project fits together. Click a box to see what it does and the open work there.
- **Mission**: what the project is for, what done looks like, and the decisions made along the way.

Two buttons do the work:

- **Start** on any item opens Claude Code on your own computer, in your copy of the project, with the task
  written out, and marks the item as yours so the team can see it.
- **Update now** at the top opens a session that reads the project's history, closes what merged, adds new work,
  and writes a one line summary at the top of the page. A schedule you pick runs the same update on its own.

## What you need

- A paid Claude plan (Pro, Max, Team or Enterprise) and the Claude desktop app. The page lives on claude.ai, so
  everyone who opens it needs a Claude account.
- Git, Python 3 and the GitHub CLI. Node.js is useful for most projects. The install guides check each one.
- Your project in a GitHub repo (private is fine).

## Install

The easy way: open Claude Code in the Claude desktop app and paste the prompt in
[ONBOARDING-PROMPT.md](ONBOARDING-PROMPT.md). It installs what is missing, sets up the tracker for your project,
and walks you through it.

By hand: [docs/INSTALL-WINDOWS.md](docs/INSTALL-WINDOWS.md) or [docs/INSTALL-MAC.md](docs/INSTALL-MAC.md).

## Keeping it up to date

[docs/SCHEDULE.md](docs/SCHEDULE.md). In short: Claude users set a scheduled task in the Claude desktop app.
Codex and other AI builders run on the computer's own timer and leave their changes in a file that the next
Claude run applies, because only Claude can write to a claude.ai page.

## Bringing in teammates

[docs/INVITE-TEAMMATES.md](docs/INVITE-TEAMMATES.md): add them to the GitHub repo, share the page with them as
Editors, add them to the roster, and send them one prompt to paste.

## For AI builders

Read [AGENTS.md](AGENTS.md). The skill Claude Code uses is [skill/SKILL.md](skill/SKILL.md), and every field the
page stores is in [reference/data-model.md](reference/data-model.md).

## License

MIT. The map uses [tldraw](https://tldraw.dev) 3.15.6 under its own license, which shows a small "Made with
tldraw" mark.
