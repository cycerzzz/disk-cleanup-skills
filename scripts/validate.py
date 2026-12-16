#!/usr/bin/env python3
"""Validate plugin manifests, SKILL.md frontmatter, and README links."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []
checks = 0


def ok(condition, message):
    global checks
    checks += 1
    if not condition:
        errors.append(message)


for path in sorted(ROOT.rglob("*.json")):
    rel = path.relative_to(ROOT)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{rel}: invalid JSON: {exc}")
        continue
    checks += 1

    def walk(value):
        if isinstance(value, dict):
            for key, val in value.items():
                if key == "skills":
                    refs = val if isinstance(val, list) else [val]
                    for ref in refs:
                        if not isinstance(ref, str):
                            continue
                        target = (ROOT / ref).resolve()
                        inside = target == ROOT or ROOT in target.parents
                        ok(inside, f"{rel}: skills path outside repo: {ref}")
                        ok(target.exists(), f"{rel}: skills path missing: {ref}")
                walk(val)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(data)
    if path.name == "gemini-extension.json":
        context = data.get("contextFileName")
        if isinstance(context, str):
            ok((ROOT / context).exists(), f"{rel}: contextFileName missing: {context}")

skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
ok(len(skills) == 2, "expected 2 skills at skills/*/SKILL.md")
for path in skills:
    rel = path.relative_to(ROOT)
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        errors.append(f"{rel}: missing YAML frontmatter")
        checks += 1
        continue
    front = match.group(1)
    name_match = re.search(r"^name:\s*(.+)$", front, re.M)
    desc_match = re.search(r"^description:\s*(.+)$", front, re.M)
    name = name_match.group(1).strip() if name_match else ""
    desc = desc_match.group(1).strip() if desc_match else ""
    ok(name == path.parent.name, f"{rel}: name '{name}' != directory '{path.parent.name}'")
    ok(desc.startswith("Use when"), f"{rel}: description must start with 'Use when'")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", readme)
links += re.findall(r'(?:src|href)="([^"]+)"', readme)
for link in links:
    if link.startswith(("http://", "https://", "mailto:", "#")):
        continue
    target = link.split("#", 1)[0].split("?", 1)[0]
    if target:
        ok((ROOT / target).exists(), f"README.md: missing link target: {link}")

if errors:
    print("FAILED:")
    for error in errors:
        print(f" - {error}")
    sys.exit(1)

print(f"OK: {checks} checks passed")
