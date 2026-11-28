"""Install the build-tracker skill for Claude Code on this computer.

    python scripts/install_skill.py

Copies skill/SKILL.md to ~/.claude/skills/build-tracker/SKILL.md (on Windows, %USERPROFILE%\\.claude\\skills),
with this folder's path written in, so Claude Code knows the tracker when anyone asks for it. Run it again
after pulling a new version of this repo.
"""
import os

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(HOME, "skill", "SKILL.md"), encoding="utf-8").read()
head, sep, body = src.partition("\n---\n")
note = f"\n**On this computer `<home>`, the build-tracker folder, is `{HOME}`.**\n"
dest_dir = os.path.join(os.path.expanduser("~"), ".claude", "skills", "build-tracker")
os.makedirs(dest_dir, exist_ok=True)
dest = os.path.join(dest_dir, "SKILL.md")
with open(dest, "w", encoding="utf-8", newline="\n") as f:
    f.write(head + sep + note + body)
print(f"Installed the build-tracker skill at {dest}")
