# Bringing in teammates

Each teammate works in their own copy of the project, on their own computer, with their own Claude. The tracker
shows the whole team who is on what. Four steps for the owner, then one prompt for the teammate.

## The owner

1. **Add them to the GitHub repo.** On GitHub, open the repo, then Settings, Collaborators, Add people, and
   enter their GitHub username or email. Or ask Claude: "Invite <their GitHub username> to this repo with write
   access." (`gh api -X PUT repos/<owner>/<repo>/collaborators/<username> -f permission=push`). They get an email
   and must accept it.
2. **Add them to the roster.** Ask Claude: "Add <name> to the build tracker's roster. Their role is <what they
   own>." Claude adds them to `tracker/project.json`, rebuilds and republishes the page.
3. **Share the page.** Open the tracker on claude.ai, press Share, add their email, and pick **Editor**. Only an
   Editor can start, move and finish items. Do not turn on a public link.
4. **Send them the prompt below,** with your repo's name and the tracker's address filled in.

Give each teammate their own area of the project, such as one department's automations, and put their items on
the board with them as owner. Work comes back as pull requests: you review and merge, and the next update closes
the items.

## The teammate's prompt

```text
I am joining a project that uses a build tracker. Please set me up, one step at a time, and wait for me after each step. I am new to this, so explain what each step does in plain words.

1. Check this computer for Git, Node.js, Python 3 and the GitHub CLI. Install whatever is missing (winget on Windows, Homebrew on a Mac), then sign me in to GitHub with gh auth login and set my Git name and email.
2. Accept my invitation to the repo <OWNER/REPO> if I have not, then clone it into a folder I pick.
3. Clone https://github.com/ryanmartin164/build-tracker into my home folder and run python scripts/install_skill.py in it.
4. Open the tracker at <TRACKER ADDRESS> and show me how to set my name and my repo folder on it, how Start works, and how to see what is mine.
5. Explain how my work gets back to the team: a branch, a pull request, and the owner's review.
```
