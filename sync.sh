#!/usr/bin/env bash
# Mirrors every skill in skills/ into each AI tool's personal skill directory.
# T3 Code has no skill dir of its own; it uses these through its providers.
# Run after editing any skill here; never edit the installed copies.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOOL_DIRS=(
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
  "$HOME/.cursor/skills"
  "$HOME/.config/opencode/skills"
  "$HOME/.gemini/skills"
)
"$ROOT/check.sh" >/dev/null

# Global instruction files that get the pastack pointer block (agents-pointer.md).
INSTRUCTION_FILES=(
  "$HOME/.claude/CLAUDE.md"
  "$HOME/.codex/AGENTS.md"
  "$HOME/.config/opencode/AGENTS.md"
  "$HOME/.gemini/GEMINI.md"
)

# Replaces the marked block in each file, or appends it; other content is untouched.
# Skipped when `git config pastack.pointer false` is set.
[ "$(git -C "$ROOT" config --bool pastack.pointer 2>/dev/null)" = "false" ] && INSTRUCTION_FILES=()
for file in ${INSTRUCTION_FILES[@]+"${INSTRUCTION_FILES[@]}"}; do
  # Skip tools that aren't installed (their config folder is missing).
  if [ ! -d "$(dirname "$file")" ]; then
    echo "skipped $file (tool not installed)"
    continue
  fi
  touch "$file"
  python3 - "$file" "$ROOT/agents-pointer.md" <<'PY'
import re, sys
path, pointer = sys.argv[1], sys.argv[2]
start, end = "<!-- pastack:start -->", "<!-- pastack:end -->"
block = f"{start}\n{open(pointer).read().strip()}\n{end}"
text = open(path).read()
pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
if pattern.search(text):
    text = pattern.sub(lambda _: block, text)
else:
    text = (text.rstrip("\n") + "\n\n" if text.strip() else "") + block + "\n"
open(path, "w").write(text)
PY
  echo "pointer -> $file"
done

for tool_dir in "${TOOL_DIRS[@]}"; do
  # Skip tools that aren't installed; create only the skills folder inside an existing tool folder.
  if [ ! -d "$(dirname "$tool_dir")" ]; then
    echo "skipped $tool_dir (tool not installed)"
    continue
  fi
  mkdir -p "$tool_dir"

  for skill in "$ROOT"/skills/*/; do
    name="$(basename "$skill")"
    rsync -a --delete "$skill" "$tool_dir/$name/"
    echo "synced $name -> $tool_dir"
  done

  # Drop pastack-* skills that no longer exist in this repo.
  for installed in "$tool_dir"/pastack-*/; do
    [ -d "$installed" ] || continue
    name="$(basename "$installed")"
    if [ ! -d "$ROOT/skills/$name" ]; then
      rm -rf "$installed"
      echo "removed stale $name from $tool_dir"
    fi
  done
done
