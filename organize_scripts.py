"""Moves the one-off data/maintenance scripts into a `scripts/` folder.

Run ONCE from the project root (the folder that contains app.py):
    python organize_scripts.py

It keeps everything the website and the README instructions need in the root
(app.py, config.py, create_admins.py, apply_pending_migrations.py,
sync_riyadh_events.py, ScrpRiyadiSite_v2.py ...). The moved scripts get a
2-line header so `from app import ...` / `from config import ...` still work.
"""
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(ROOT, "scripts")

FILES = [
    "apply_reviewed_event_images.py",
    "audit_events_db.py",
    "cache_event_images.py",
    "cache_event_images_v2.py",
    "finalize_event_images.py",
    "fix_event_links.py",
    "recover_missing_event_images.py",
]

HEADER = (
    "import os, sys\n"
    "sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # project root\n"
)

BASE_OLD = "BASE_DIR = os.path.dirname(\n    os.path.abspath(__file__)\n)"
BASE_NEW = "BASE_DIR = os.path.dirname(\n    os.path.dirname(os.path.abspath(__file__))\n)"

os.makedirs(TARGET, exist_ok=True)
use_git = os.path.isdir(os.path.join(ROOT, ".git"))

for name in FILES:
    src = os.path.join(ROOT, name)
    dst = os.path.join(TARGET, name)
    if not os.path.exists(src):
        print("skip (not found):", name)
        continue
    if use_git:
        subprocess.run(["git", "mv", name, os.path.join("scripts", name)], cwd=ROOT, check=True)
    else:
        shutil.move(src, dst)
    with open(dst, "r", encoding="utf-8") as f:
        text = f.read()
    if "project root" not in text:
        text = text.replace(BASE_OLD, BASE_NEW)
        text = HEADER + text
        with open(dst, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    print("moved:", name)

with open(os.path.join(TARGET, "README.md"), "w", encoding="utf-8") as f:
    f.write(
        "# scripts/\n\nOne-off data and maintenance scripts used while preparing the event data "
        "(image caching, link fixing, audits). They are not needed to run the website.\n\n"
        "Run them from the project root, for example:\n\n"
        "    python scripts/audit_events_db.py\n"
    )
print("Done. You can delete organize_scripts.py now.")
