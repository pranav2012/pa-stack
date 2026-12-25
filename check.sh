#!/usr/bin/env bash
# Validates every skill before it's committed or synced. Exits 1 with a list of problems.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 - "$ROOT" <<'PY'
import ast, json, re, sys
from pathlib import Path

root = Path(sys.argv[1])
skills_dir = root / "skills"
names = {p.name for p in skills_dir.iterdir() if p.is_dir()}
problems = []

for skill in sorted(skills_dir.iterdir()):
    if not skill.is_dir():
        continue
    md = skill / "SKILL.md"
    if not md.exists():
        problems.append(f"{skill.name}: missing SKILL.md")
        continue
    text = md.read_text()
    front = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not front:
        problems.append(f"{skill.name}: missing frontmatter")
        continue
    fm = front.group(1)
    name = re.search(r"^name:\s*(.+)$", fm, re.M)
    if not name or name.group(1).strip() != skill.name:
        problems.append(f"{skill.name}: frontmatter name doesn't match folder")
    if not re.search(r"^description:\s*\S", fm, re.M):
        problems.append(f"{skill.name}: missing description")

    claude_manual = re.search(r"^disable-model-invocation:\s*true$", fm, re.M) is not None
    yaml = skill / "agents" / "openai.yaml"
    codex_manual = yaml.exists() and "allow_implicit_invocation: false" in yaml.read_text()
    if claude_manual != codex_manual:
        problems.append(f"{skill.name}: manual-only in Claude={claude_manual}, Codex={codex_manual}")

    for ref in set(re.findall(r"`(pastack-[a-z0-9-]+)`", text)):
        if ref not in names:
            problems.append(f"{skill.name}: mentions unknown skill {ref}")
    for ref in set(re.findall(r"\.\./(pastack-[a-z0-9-]+)/SKILL\.md", text)):
        if ref not in names:
            problems.append(f"{skill.name}: links to missing ../{ref}/SKILL.md")
    for ref in set(re.findall(r"`((?:references|scripts)/[\w./-]+)`", text)):
        if not (skill / ref).exists():
            problems.append(f"{skill.name}: references missing file {ref}")

    for py in list(skill.rglob("*.py")) + [p for p in skill.rglob("*") if p.is_file() and p.read_bytes()[:30].startswith(b"#!/usr/bin/env python3")]:
        try:
            ast.parse(py.read_text())
        except SyntaxError as e:
            problems.append(f"{skill.name}: syntax error in {py.relative_to(skill)}: {e}")

manifest = json.loads((root / "upstream.json").read_text())
for skill, refs in manifest["skills"].items():
    if skill not in names:
        problems.append(f"upstream.json: unknown skill {skill}")
    for src, _ in refs:
        if src not in manifest["sources"]:
            problems.append(f"upstream.json: {skill} uses unknown source {src}")

if problems:
    print("pastack check failed:", *problems, sep="\n  ", file=sys.stderr)
    sys.exit(1)
print(f"pastack check ok ({len(names)} skills)")
PY
