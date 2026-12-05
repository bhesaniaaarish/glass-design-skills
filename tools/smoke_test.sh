#!/usr/bin/env bash
# Quick check that the engines run: theme list, glass art, deck, sequence diagram, workbook styling, Word kit build, spec gate.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"; T="$(mktemp -d)"; G="${GF_ENGINE:-$HERE/skills/glass-design/glass-family/engine}"
export CARLITO_DIR="${CARLITO_DIR:-$HERE/fonts/carlito}"
node "$G/gf.js" list | head -3
node "$G/gf.js" render swatch --theme pearl --comp network --out "$T/swatch.jpg"
python3 "$HERE/skills/glass-deck/engine/pptx_glass.py" --demo "$T/deck.pptx" --theme sapphire-ice
printf '%s' '{"actors":[{"id":"a","name":"Client","icon":"MdPhoneIphone","tone":"a1"},{"id":"b","name":"Server","icon":"MdHub","tone":"a2"}],"steps":[{"from":"a","to":"b","label":"Request","kind":"req"},{"from":"b","to":"a","label":"Response","kind":"resp"}]}' > "$T/seq.json"
node "$G/seq.js" "$T/seq.json" "$T/seq.png" --theme emerald-mist
python3 -c "import openpyxl;wb=openpyxl.Workbook();ws=wb.active;ws.append(['ID','Status']);ws.append(['1','Pass']);wb.save('$T/w.xlsx')"
python3 "$G/xlsx_glass.py" "$T/w.xlsx" "$T/w2.xlsx" --theme pearl --status-col Status
python3 "$HERE/skills/tech-doc-author/scripts/spec_forge.py" check "$HERE/skills/tech-doc-author/scripts/forge_example/example_spec.json"
if command -v soffice >/dev/null; then K="$T/kit"; cp -r "$HERE/skills/glass-docs/kit" "$K"; (cd "$K/eng" && bash ../tools/build.sh blank once >/dev/null 2>&1 && ls ../build/blank/qa/doc.pdf); fi
echo "SMOKE TEST PASSED ($T)"
