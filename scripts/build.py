#!/usr/bin/env python3
"""Build dist/<skill>.zip for every skill, plus dist/all-skills.zip that holds them all."""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"

shutil.rmtree(DIST, ignore_errors=True)
DIST.mkdir()
built = []
for skill in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
    target = DIST / f"{skill.name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(f for f in skill.rglob("*") if f.is_file() and not f.name.startswith(".") and f.suffix != ".pyc"):
            archive.write(file, file.relative_to(skill.parent))
        archive.write(ROOT / "LICENSE", f"{skill.name}/LICENSE")
    built.append(target)
with zipfile.ZipFile(DIST / "all-skills.zip", "w", zipfile.ZIP_DEFLATED) as archive:
    for file in built:
        archive.write(file, file.name)
print(f"Built {len(built)} skills in {DIST}")
