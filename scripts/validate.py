#!/usr/bin/env python3
"""Check every skill, the plugin files and the README. Exits 1 if anything is wrong."""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
errors = []


def fail(path, message):
    errors.append(f"{path.relative_to(ROOT)}: {message}")


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        fail(path, f"cannot read: {exc}")
        return {}


plugin_file = ROOT / ".claude-plugin/plugin.json"
market_file = ROOT / ".claude-plugin/marketplace.json"
plugin, market = load_json(plugin_file), load_json(market_file)
version = plugin.get("version")
if plugin.get("name") not in [p.get("name") for p in market.get("plugins", [])]:
    fail(market_file, "does not list the plugin in plugin.json")
if f"## [{version}]" not in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"):
    fail(ROOT / "CHANGELOG.md", f"has no entry for {version}")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
skills = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
for skill in skills:
    path = skill / "SKILL.md"
    if not path.exists():
        fail(skill, "has no SKILL.md")
        continue
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        fail(path, "has no frontmatter")
        continue
    try:
        meta = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        fail(path, f"bad frontmatter: {exc}")
        continue
    name, description = str(meta.get("name", "")), str(meta.get("description", ""))
    if name != skill.name:
        fail(path, f"name '{name}' does not match the folder")
    if len(name) > 64 or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        fail(path, "name must be lowercase letters, numbers and single hyphens, up to 64")
    if not 1 <= len(description) <= 1024:
        fail(path, f"description has {len(description)} characters, allowed 1 to 1024")
    if "Use when" not in description:
        fail(path, "description must say when to use it ('Use when')")
    if meta.get("metadata", {}).get("version") != version:
        fail(path, f"version differs from plugin.json ({version})")
    if len(text.splitlines()) > 200:
        fail(path, "is over 200 lines")
    if "## Check before you deliver" not in text:
        fail(path, "has no 'Check before you deliver' section")
    for ref in set(re.findall(r"(?:`|python3 )((?:references|scripts)/[\w.-]+)", text)):
        if not (skill / ref).exists():
            fail(path, f"points to missing {ref}")
    for ref in skill.glob("references/*"):
        if f"references/{ref.name}" not in text:
            fail(ref, "is never mentioned in SKILL.md")
    if f"(skills/{skill.name})" not in readme:
        fail(ROOT / "README.md", f"does not list {skill.name}")

if f"{len(skills)} free skills" not in readme:
    fail(ROOT / "README.md", f"skill count is not {len(skills)}")

for path in ROOT.rglob("*.md"):
    text = path.read_text(encoding="utf-8")
    if re.search("[\u2013\u2014]", text):
        fail(path, "contains a long dash")
    links = re.findall(r"\]\((?!https?://|#|mailto:)([^)#]+)", text)
    links += re.findall(r'(?:src|href)="(?!https?://|#|mailto:)([^"#]+)"', text)
    for link in links:
        if not (path.parent / link).exists():
            fail(path, f"broken link {link}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"{len(skills)} skills OK, version {version}")
