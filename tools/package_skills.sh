#!/usr/bin/env bash
# Build one .skill (zip) per skill into dist/, for upload to Claude apps (Settings > Capabilities > Skills).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$HERE/dist"
cd "$HERE/skills" && for d in */; do n=${d%/}; rm -f "$HERE/dist/$n.skill"; zip -qr "$HERE/dist/$n.skill" "$n" -x "*/node_modules/*" "*/build/*" "*/__pycache__/*"; echo "dist/$n.skill"; done
