"""Recheck Gate 1: verify the project setup.

Run from anywhere:  python scripts/verify_setup.py
It never prints the value of any key.
"""
import csv
import importlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PATHS = [
    "data/raw/cities.csv", "data/raw/source_log.csv", "data/processed",
    "notebooks/01_data_collection.ipynb", "notebooks/02_data_cleaning.ipynb",
    "notebooks/03_exploratory_analysis.ipynb", "gee/green_cover_analysis.js",
    "visualisations/charts", "visualisations/city_maps", "tableau", "reports",
    ".env.example", ".gitignore", "README.md", "requirements.txt",
]
PACKAGES = ["pandas", "numpy", "matplotlib", "seaborn", "geopandas",
            "osmnx", "folium", "ee", "dotenv"]
# Google API keys, private keys, and long values assigned to KEY/TOKEN/SECRET names
SECRET = re.compile(
    r"AIza[0-9A-Za-z_\-]{35}|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"(?i:key|token|secret)[\"']?\s*[:=]\s*[\"']?[0-9A-Za-z_\-]{32,}")

failures = 0


def report(ok, label, hint=""):
    global failures
    failures += not ok
    print(f"[{'PASS' if ok else 'FAIL'}] {label}" + (f"  -> {hint}" if hint and not ok else ""))


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


# 1. Folders and files
missing = [p for p in PATHS if not (ROOT / p).exists()]
report(not missing, "Folder structure", f"missing: {missing}")

# 2. City list
cities_file = ROOT / "data/raw/cities.csv"
if cities_file.exists():
    with open(cities_file, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    names = {r["city"] for r in rows}
    tiers = [sum(r["tier_group"] == t for r in rows)
             for t in ("Metropolitan", "Growth Hub", "Regional Emerging")]
    report(len(rows) == len(names) == 20 and tiers == [7, 7, 6],
           "20 unique cities (7 / 7 / 6)", f"found {len(names)} unique, tiers {tiers}")

# 3. Packages
broken = []
for name in PACKAGES:
    try:
        importlib.import_module(name)
    except Exception as exc:
        broken.append(f"{name} ({type(exc).__name__})")
report(not broken, "Python packages import",
       f"{broken}; run: python -m pip install -r requirements.txt")

# 4. Git and secrets
try:
    is_repo = git("rev-parse", "--is-inside-work-tree").returncode == 0
except FileNotFoundError:
    is_repo = False
report(is_repo, "Git repository found", "install Git and clone the repo first")
if is_repo:
    report(git("check-ignore", "-q", "--no-index", ".env").returncode == 0,
           ".env is ignored by Git", "check .gitignore")
    report(not git("ls-files", "--", ".env").stdout.strip(), ".env is not tracked by Git",
           "run: git rm --cached .env")
    # Everything that is, or could be, committed
    files = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").stdout.split("\0")
    hits = []
    for name in filter(None, files):
        path = ROOT / name
        if path.is_file() and path.stat().st_size < 20_000_000:
            if SECRET.search(path.read_text(encoding="utf-8", errors="ignore")):
                hits.append(name)
    report(not hits, "No key-like text in committable files", f"inspect: {hits}")

print("\nGATE 1 (local part):", "PASS" if failures == 0 else f"{failures} check(s) failed")
sys.exit(1 if failures else 0)
