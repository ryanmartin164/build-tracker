# Install on Windows

The easy way is to paste [ONBOARDING-PROMPT.md](../ONBOARDING-PROMPT.md) into Claude Code and let it do these
steps with you. This page is the same steps by hand. Run the commands in PowerShell.

## 1. The software

Check what is there first. Each line prints a version when it is installed:

```powershell
git --version; node --version; python --version; gh --version; claude --version
```

Install what is missing with winget (it comes with Windows 10 and 11):

```powershell
winget install --id Git.Git -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Python.Python.3.12 -e
winget install --id GitHub.cli -e
```

Close PowerShell and open it again so it finds the new programs. Claude Code itself comes with the Claude
desktop app (the Code tab). For Claude Code in a terminal as well: `irm https://claude.ai/install.ps1 | iex`.

Tell Git who you are, and sign in to GitHub (it opens your browser):

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
gh auth login --web --git-protocol https
```

## 2. The tracker

```powershell
git clone https://github.com/ryanmartin164/build-tracker "$HOME\build-tracker"
cd "$HOME\build-tracker"
python scripts\install_skill.py
```

## 3. Your project

Open Claude Code in the Claude desktop app, in your project's folder, and say:

> Make a build tracker for this project with the build-tracker skill.

Claude interviews you about the project, writes `tracker\project.json`, `map.json` and `items.json`, publishes the
page and fills it. Then set the schedule as [SCHEDULE.md](SCHEDULE.md) says.

## Updating the tracker itself

```powershell
cd "$HOME\build-tracker"; git pull; python scripts\install_skill.py
```
