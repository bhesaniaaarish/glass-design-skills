#!/usr/bin/env bash
# Install every skill for Claude Code (or any agent that reads a skills folder), plus the runtime.
# Usage: ./install.sh [target_dir] [--no-deps]
# Default target: ~/.claude/skills. System tools used by some skills: node 18+, python 3.10+, LibreOffice (soffice),
# poppler-utils (pdftoppm, pdfinfo), ImageMagick (convert, identify).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
TARGET="${1:-$HOME/.claude/skills}"; [[ "$TARGET" == --* ]] && TARGET="$HOME/.claude/skills"
mkdir -p "$TARGET"
for d in "$HERE"/skills/*/; do n=$(basename "$d"); rm -rf "$TARGET/$n"; cp -r "$d" "$TARGET/$n"; echo "skill  $n"; done
mkdir -p "$HOME/.local/share/fonts/carlito" && cp "$HERE"/fonts/carlito/*.ttf "$HOME/.local/share/fonts/carlito/" && (command -v fc-cache >/dev/null && fc-cache -f >/dev/null 2>&1 || true)
if [[ " $* " != *" --no-deps "* ]]; then
  (cp "$HERE/package.json" "$TARGET/package.json" && cd "$TARGET" && npm install --no-audit --no-fund --silent) && echo "node runtime in $TARGET/node_modules"
  python3 -m pip install -q -r "$HERE/requirements.txt" 2>/dev/null || python3 -m pip install -q --break-system-packages -r "$HERE/requirements.txt" || echo "pip install skipped: install requirements.txt yourself"
fi
cat > "$TARGET/skills.env" <<ENV
export SKILLS_PUBLIC="$TARGET"
export CARLITO_DIR="$HOME/.local/share/fonts/carlito"
export NODE_PATH="$TARGET/node_modules\${NODE_PATH:+:\$NODE_PATH}"
ENV
echo; echo "Installed to $TARGET. Add to your shell profile:  source $TARGET/skills.env"
