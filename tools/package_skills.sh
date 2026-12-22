#!/usr/bin/env bash
# Build one .skill (zip) per skill into dist/, for upload to Claude, ChatGPT and other apps that take skills.
# A saved skill may hold 200 files, so opaline-studio.skill leaves engine/wheels out and fetches what is missing once.
# opaline-studio-offline.zip carries every package, for a computer without a connection or for another agent to port.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; rm -rf "$HERE/dist"; mkdir -p "$HERE/dist"
cp -r "$HERE/skills/." "$T/"; find "$T" -name __pycache__ -type d -prune -exec rm -rf {} +
cd "$T"; zip -qr9 "$HERE/dist/opaline-studio-offline.zip" opaline-studio -x "*/.art/*"; rm -rf "$T/opaline-studio/engine/wheels" "$T/opaline-studio/examples/ready"
for d in */; do n=${d%/}; zip -qr9 "$HERE/dist/$n.skill" "$n" -x "*/node_modules/*" "*/build/*" "*/.art/*"; echo "dist/$n.skill"; done
rm -rf "$T"
mkdir -p "$HERE/download"; cp "$HERE/dist/opaline-studio.skill" "$HERE/download/"
