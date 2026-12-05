#!/usr/bin/env bash
# deliver.sh: finalize an already-edited unpacked DOCX directory into a
# validated, AV-clean deliverable in one command. Every gate runs on a working
# copy and the file reaches the outputs directory only after all gates pass, so
# a document never ships half-checked.
#
# Order: char_sweep -> [apply_house_style, --house-style only] -> pack ->
#        sanitize_docx (keeps an MSIP sensitivity label) -> validate ->
#        doc_gate -> QA render (page count, source comparison) ->
#        [--pdf] pdf_sanitize -> doc_gate on the PDF -> copy to outputs
#
# Usage:
#   deliver.sh <unpacked_dir> <output_name.docx> "<Document Title>" [options]
#
#   <unpacked_dir>     directory already edited (post merge_runs and XML edits)
#   <output_name.docx> final filename, convention Name_VX.Y_DDMonYYYY.docx
#   "<Document Title>" title written into metadata (core.xml, PDF Info/XMP)
#
# Options:
#   --pdf              also deliver a sanitized PDF, not just the QA render
#   --house-style      run apply_house_style.py. Only for documents built from
#                      the TSD skeleton or plain documents. Refused with
#                      --source; never use it on designed documents (glass-docs, glass themes)
#   --source FILE      original file of a patch: styles.xml must stay byte
#                      identical, the MSIP label must survive, page counts of
#                      source and output are compared
#   --brand NAME  brand rules in doc_gate.py (header text,
#                      Source column)
#   --api              API sample gate in doc_gate.py (parse, correlation,
#                      canon tokens)
#   --allow "PHRASE"   pass an allow phrase to doc_gate.py (repeatable)
#
# QA renders stay in <unpacked_dir>_qa/ for page review; they are not
# deliverables. Env overrides: DOCX_SKILL (validate.py and soffice.py home),
# OUTDIR (default /mnt/user-data/outputs when present, else ./outputs).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCX_SKILL="${DOCX_SKILL:-${SKILLS_PUBLIC:-/mnt/skills/public}/docx/scripts/office}"
if [ -z "${OUTDIR:-}" ]; then
  if [ -d /mnt/user-data/outputs ]; then OUTDIR=/mnt/user-data/outputs; else OUTDIR="$PWD/outputs"; fi
fi

if [ "$#" -lt 3 ]; then
  sed -n '2,38p' "$0"; exit 2
fi
SRC="${1%/}"; OUT="$2"; TITLE="$3"; shift 3
PDF=0; HOUSE=0; SOURCE=""; GATE=()
while [ "$#" -gt 0 ]; do
  case "$1" in
    --pdf) PDF=1 ;;
    --house-style) HOUSE=1 ;;
    --source) SOURCE="$2"; shift ;;
    --brand) GATE+=(--brand "$2"); shift ;;
    --api) GATE+=(--api) ;;
    --allow) GATE+=(--allow "$2"); shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
[ -d "$SRC" ] || { echo "not a directory: $SRC" >&2; exit 2; }
if [ "$HOUSE" = 1 ] && [ -n "$SOURCE" ]; then
  echo "refused: --house-style on a patch rewrites styles.xml; drop one of the two" >&2; exit 2
fi
[ -z "$SOURCE" ] || [ -f "$SOURCE" ] || { echo "source not found: $SOURCE" >&2; exit 2; }

mkdir -p "$OUTDIR"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
QA="${SRC}_qa"; mkdir -p "$QA"
PACKED="$WORK/packed.docx"
STAGED="$WORK/$OUT"
PDFNAME="${OUT%.docx}.pdf"

echo "[1/9] char_sweep"
python3 "$HERE/char_sweep.py" "$SRC"

if [ "$HOUSE" = 1 ]; then
  echo "[2/9] apply_house_style (skeleton or plain document)"
  python3 "$HERE/apply_house_style.py" "$SRC"
else
  echo "[2/9] apply_house_style skipped (default; designed documents and patches keep their styles.xml)"
fi

echo "[3/9] pack"
python3 "$HERE/pack.py" "$SRC" "$PACKED"

echo "[4/9] sanitize_docx"
python3 "$HERE/sanitize_docx.py" "$PACKED" "$STAGED" --title "$TITLE"

echo "[5/9] validate"
if [ -n "$SOURCE" ]; then
  python3 "$DOCX_SKILL/validate.py" "$STAGED" --original "$SOURCE"
else
  python3 "$DOCX_SKILL/validate.py" "$STAGED"
fi

echo "[6/9] doc_gate"
GATE_DOCX=(${GATE[@]+"${GATE[@]}"})
[ -n "$SOURCE" ] && GATE_DOCX+=(--source "$SOURCE")
[ "$HOUSE" = 1 ] && GATE_DOCX+=(--house-style)
python3 "$HERE/doc_gate.py" "$STAGED" ${GATE_DOCX[@]+"${GATE_DOCX[@]}"}

echo "[7/9] QA render"
python3 "$DOCX_SKILL/soffice.py" --headless --convert-to pdf --outdir "$QA" "$STAGED" >/dev/null 2>&1 || true
[ -s "$QA/$PDFNAME" ] || { echo "QA render failed: no PDF produced" >&2; exit 1; }
PAGES="$(pdfinfo "$QA/$PDFNAME" 2>/dev/null | awk '/^Pages:/{print $2}')"
echo "rendered $QA/$PDFNAME (${PAGES:-?} pages)"
if [ -n "$SOURCE" ]; then
  mkdir -p "$QA/source"
  cp "$SOURCE" "$QA/source/"
  python3 "$DOCX_SKILL/soffice.py" --headless --convert-to pdf --outdir "$QA/source" "$QA/source/$(basename "$SOURCE")" >/dev/null 2>&1 || true
  SPDF="$QA/source/$(basename "${SOURCE%.*}").pdf"
  SPAGES="$(pdfinfo "$SPDF" 2>/dev/null | awk '/^Pages:/{print $2}')"
  echo "pages: source ${SPAGES:-?}, output ${PAGES:-?}"
  [ "${SPAGES:-x}" = "${PAGES:-y}" ] || echo "WARN: page count changed; confirm the change is the intended scope"
fi

if [ "$PDF" = 1 ]; then
  echo "[8/9] pdf_sanitize and PDF gate"
  python3 "$HERE/pdf_sanitize.py" "$QA/$PDFNAME" "$WORK/$PDFNAME" --title "$TITLE"
  python3 "$HERE/doc_gate.py" "$WORK/$PDFNAME" ${GATE[@]+"${GATE[@]}"} --quiet
else
  echo "[8/9] skipped (docx-only delivery; pass --pdf to also ship a PDF)"
fi

echo "[9/9] deliver"
cp "$STAGED" "$OUTDIR/$OUT"
echo "DELIVERED: $OUTDIR/$OUT"
if [ "$PDF" = 1 ]; then
  cp "$WORK/$PDFNAME" "$OUTDIR/$PDFNAME"
  echo "DELIVERED: $OUTDIR/$PDFNAME"
fi
echo "Review every changed page in $QA before sending."
