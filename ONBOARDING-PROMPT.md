# The kick off prompt

Open the Claude desktop app, go to the Code tab, start a new session in your home folder (or any folder), and
paste everything in the box below. Fill in the line about your project first.

```text
Please set me up with the build tracker from https://github.com/ryanmartin164/build-tracker and tie it to my project. I am new to Claude Code, Git and GitHub, so go one step at a time, explain each step in plain words before you do it, and wait for me to say "next" before you move on. When you need me to click something or sign in, tell me exactly where.

My project: <one or two sentences: what you are building and for whom>

Step 1. Get the computer ready.
Find out whether this is Windows or a Mac. Check for Git, Node.js (the LTS version), Python 3 and the GitHub CLI, and show me what is installed and what is missing. Install only what is missing: with winget on Windows (Git.Git, OpenJS.NodeJS.LTS, Python.Python.3.12, GitHub.cli), with Homebrew on a Mac. Then set my Git name and email (ask me for them) and sign me in to GitHub with gh auth login --web. If I do not have a GitHub account yet, walk me through making one at github.com first.

Step 2. Download and install the build tracker.
Clone https://github.com/ryanmartin164/build-tracker into a folder called build-tracker in my home folder and run python scripts/install_skill.py inside it (python3 on a Mac). Read its README.md and AGENTS.md so you know how it works.

Step 3. Tie it to my project.
Ask me whether my project already has a folder. If it does, use it. If not, make one where I say. If the folder is not a Git repo on GitHub yet, make it one: git init, a short README.md, and a PRIVATE GitHub repo under my account with gh repo create --private. Then follow the build-tracker skill's "Make a tracker for a new project" steps. Read what is there, and interview me one question at a time: what the project is for, what done looks like, what to build first, and who will work on it. Write tracker/project.json, map.json and items.json, test the page, publish it, and fill it with the items. Add tracker/build/ and tracker/pending-updates.json to .gitignore, then commit and push. Give me the tracker's link.

Step 4. Keep it up to date.
Ask me how often the tracker should update itself (for example weekdays at 7 am). Set up a scheduled task in the Claude app as the build tracker's docs/SCHEDULE.md says. Then have me open the task under Scheduled in the sidebar, press Run now, and answer each permission question with Always allow, so later runs need nobody. Check the page shows "Updated just now".

Step 5. Show me how to use it.
Walk me through the tracker page one part at a time, and wait for me after each. Cover the Board and its three labels, the Map, and the Mission. Then show me how to set my name and folder, what Start does, how Update now works, how to mark an item done, and how to change the schedule later. Finish by having me press Start on the first item for real.

Step 6. Tell me how to bring in my team later.
Explain docs/INVITE-TEAMMATES.md in plain words: adding someone to the GitHub repo, adding them to the roster, sharing the tracker page with them as an Editor, and the prompt I send them. Do not invite anyone now.

Finish with a short list of what you set up and where each thing lives.
```
