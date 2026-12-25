#!/usr/bin/env bash
# Removes everything sync.sh installed: the pastack-* skills and the marked block in each instruction file.
set -euo pipefail

for dir in "$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.cursor/skills" "$HOME/.config/opencode/skills" "$HOME/.gemini/skills"; do
  for skill in "$dir"/pastack-*/; do
    [ -d "$skill" ] || continue
    rm -rf "$skill"
    echo "removed $skill"
  done
done

for file in "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md" "$HOME/.config/opencode/AGENTS.md" "$HOME/.gemini/GEMINI.md"; do
  [ -f "$file" ] || continue
  python3 - "$file" <<'PY'
import re, sys
path = sys.argv[1]
text = open(path).read()
cleaned = re.sub(r"\n*<!-- pastack:start -->.*?<!-- pastack:end -->\n?", "\n", text, flags=re.S)
if cleaned != text:
    open(path, "w").write(cleaned.lstrip("\n"))
    print(f"cleaned {path}")
PY
done
