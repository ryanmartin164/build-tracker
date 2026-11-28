# Install on a Mac

The easy way is to paste [ONBOARDING-PROMPT.md](../ONBOARDING-PROMPT.md) into Claude Code and let it do these
steps with you. This page is the same steps by hand, in Terminal.

## 1. The software

Check what is there first:

```bash
git --version; node --version; python3 --version; gh --version; claude --version
```

Install what is missing with Homebrew (install Homebrew first from https://brew.sh if `brew` is not found):

```bash
brew install git node python gh
```

Claude Code comes with the Claude desktop app (the Code tab). For Claude Code in a terminal as well:
`curl -fsSL https://claude.ai/install.sh | bash`.

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
gh auth login --web --git-protocol https
```

## 2. The tracker

```bash
git clone https://github.com/ryanmartin164/build-tracker ~/build-tracker
cd ~/build-tracker && python3 scripts/install_skill.py
```

## 3. Your project

Open Claude Code in your project's folder and say:

> Make a build tracker for this project with the build-tracker skill.

Then set the schedule as [SCHEDULE.md](SCHEDULE.md) says.

## Updating the tracker itself

```bash
cd ~/build-tracker && git pull && python3 scripts/install_skill.py
```
