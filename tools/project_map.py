"""Refresh the effort table in PROJECTS.md from the game projects' git history.

Reads each project folder on E: (git log for dates and commits, tracked plus untracked-but-not-ignored
source files for size) and replaces everything between the effort:start and effort:end markers.
Standard library only; needs git on PATH. Run it before using the map for a decision:

    python tools/project_map.py

Add a new project to PROJECTS below, and its hand-written row to the tables in PROJECTS.md.
"""
from __future__ import annotations

import datetime as dt
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "PROJECTS.md"
FACTORY = "E:/GodotPrototypeFactory"

# (name, repo folder, sub-path inside the repo or None, git author filter or None)
PROJECTS = [
    ("Mo Mentum Mo Problems", "E:/DexSpace", None, None),
    ("Slot Theory", "E:/SlotTheory", None, None),
    ("Meldkin", "E:/Meldkin", None, None),
    ("Ant Delve", "E:/AntDelve", None, None),
    ("Murderbox", "E:/MurderBox", None, None),
    ("Hellgrinder", "E:/Hellgrinder", None, None),
    ("Rot Garden Romance", "E:/RotGardenRomance", None, None),
    ("Squabblobs", "E:/Bopl", None, None),
    ("7 Ants Underground", "E:/Oreil/OreilChaos", None, None),
    ("Orpob", "E:/Orpob", None, None),
    ("AnthroWorld", "E:/AnthroWorld", None, None),
    ("Mazacre TD", "E:/EntropyRemake", None, None),
    ("ShpinkyDinky", "E:/ShpinkyDinky", None, None),
    ("Sobriety Kills", "E:/SobrietyKills", None, None),
    ("Card Scalper", "E:/CardScalper", None, None),
    ("Goblin Ballistics", "E:/GoblinBallistics", None, None),
    ("BlorpBrawl", "E:/BlorpBrawl", None, None),
    ("Gurk", "E:/Gurk", None, None),
    ("Goblin Janitor", "E:/GoblinJanitor", None, None),
    ("Collision Course", "E:/CollisionCourse", None, None),
    ("Patch Day Trader", "E:/PatchDayTrader", None, None),
    ("DexUO (own commits)", "E:/DexUO", None, "Dextrome|kenny"),
    ("Factory: Tower With Legs", FACTORY, "Prototypes/TowerWithLegs", None),
    ("Factory: Tiny Convoy", FACTORY, "Prototypes/TinyConvoy", None),
    ("Factory: Brick by Brick", FACTORY, "Prototypes/BrickByBrick", None),
    ("Factory: Corpse City", FACTORY, "Prototypes/CorpseCity", None),
    ("Factory: The Ossuary", FACTORY, "Prototypes/CorpseWorkshop", None),
    ("Factory: Bloodline World", FACTORY, "Prototypes/BloodlineWorld", None),
    ("Factory: Dungeon Janitor V1-V5, 3D", FACTORY, "Prototypes/Dungeon*", None),
    ("Factory: Carry-On Cryptids", FACTORY, "Prototypes/CarryOnCryptids", None),
    ("Factory: Good As Cursed", FACTORY, "Prototypes/GoodAsCursed", None),
    ("Factory: Whole Block Job", FACTORY, "Prototypes/WholeBlockJob", None),
    ("Factory: Collision Course", FACTORY, "Prototypes/CollisionCourse", None),
]

SOURCE = (".cs", ".gd", ".gdshader", ".cpp", ".c", ".h", ".hpp", ".js", ".jsx", ".ts", ".tsx", ".py")
VENDORED = ("external/", "original-files/", "addons/", "node_modules/", "ThirdParty/", "Plugins/", "Projects/UOContent/", "Projects/Server/")


def git(repo: str, *args: str) -> list[str]:
    out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [line for line in out.stdout.splitlines() if line.strip()]


def measure(repo: str, sub: str | None, author: str | None) -> list[str]:
    if not Path(repo).is_dir():
        return ["(folder missing)"] + [""] * 5
    log = ["log", "--format=%cs"]
    if author:
        log += [f"--author={a}" for a in author.split("|")]
    if sub:
        log += ["--", sub]
    dates = sorted(git(repo, *log))
    files = git(repo, "ls-files", "--cached", "--others", "--exclude-standard", *(["--", sub] if sub else []))
    lines = 0
    if not author:  # a fork's size says nothing about our effort
        for f in files:
            if f.endswith(SOURCE) and not any(f.startswith(v) or f"/{v}" in f for v in VENDORED):
                try:
                    lines += sum(1 for _ in open(Path(repo) / f, "rb"))
                except OSError:
                    pass
    if not dates:
        return ["uncommitted", "", "", "", "", f"{lines:,}" if lines else ""]
    first, last = dates[0], dates[-1]
    span = (dt.date.fromisoformat(last) - dt.date.fromisoformat(first)).days + 1
    return [first, last, str(span), str(len(set(dates))), f"{len(dates):,}", f"{lines:,}" if lines else "n/a"]


def main() -> int:
    rows = [
        "| Project | First commit | Last commit | Calendar days | Active days | Commits | Source lines |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for name, repo, sub, author in PROJECTS:
        rows.append("| " + " | ".join([name, *measure(repo, sub, author)]) + " |")
    block = "\n".join([f"_Measured {dt.date.today().isoformat()} by `python tools/project_map.py`._", "", *rows])
    text = MAP.read_text(encoding="utf-8")
    start, end = "<!-- effort:start -->", "<!-- effort:end -->"
    if start not in text or end not in text:
        print(f"{MAP.name} has no {start} ... {end} block", file=sys.stderr)
        return 1
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    MAP.write_text(f"{head}{start}\n{block}\n{end}{tail}", encoding="utf-8")
    print(block)
    return 0


if __name__ == "__main__":
    sys.exit(main())
