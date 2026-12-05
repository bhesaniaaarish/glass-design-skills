#!/bin/bash
# Usage: tools/finish.sh <doc> <OutputName> "<Title>" [label custom.xml] [--dotx]
# Sanitize, optional sensitivity label, char sweep, validate, render, PDF sanitize, TOC check, text sweep; writes to $OUT (default out/).
set -e
B=$(cd "$(dirname "$0")/.." && pwd); T=$B/tools; DOC=$1; NAME=$2; TITLE=$3; LABEL=${4:-}; BD=$B/build/$DOC; OUT=${OUT:-$B/out}
python3 $T/sanitize_docx.py $BD/fixed.docx $BD/san.docx --title "$TITLE" >/dev/null
rm -rf $BD/fin && mkdir -p $BD/fin && cd $BD/fin && unzip -q $BD/san.docx
if [ -n "$LABEL" ] && [ "$LABEL" != "--dotx" ] && [ -f "$LABEL" ]; then
  cp "$LABEL" docProps/custom.xml
  python3 - <<'PY'
import re
ct=open('[Content_Types].xml').read()
if '/docProps/custom.xml' not in ct:
    open('[Content_Types].xml','w').write(ct.replace('</Types>','<Override PartName="/docProps/custom.xml" ContentType="application/vnd.openxmlformats-officedocument.custom-properties+xml"/></Types>'))
r=open('_rels/.rels').read()
if 'custom-properties' not in r:
    n=max([int(x) for x in re.findall(r'Id="rId(\d+)"',r)]+[0])+1
    open('_rels/.rels','w').write(r.replace('</Relationships>',f'<Relationship Id="rId{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/custom-properties" Target="docProps/custom.xml"/></Relationships>'))
print('label restored')
PY
fi
python3 $T/char_sweep.py $BD/fin | tail -1
python3 $T/pack.py $BD/fin $BD/final.docx >/dev/null
V=${SKILLS_PUBLIC:-/mnt/skills/public}/docx/scripts/office/validate.py; [ -f $V ] && python3 $V $BD/final.docx | tail -2
rm -rf $BD/fq && mkdir -p $BD/fq && cp $BD/final.docx $BD/fq/$NAME.docx && (cd $BD/fq && timeout 300 soffice --headless --convert-to pdf $NAME.docx >/dev/null 2>&1)
python3 $T/pdf_sanitize.py $BD/fq/$NAME.pdf $BD/fq/${NAME}_s.pdf --title "$TITLE" | tail -1
python3 $T/pagemap.py $BD/fq/$NAME.pdf $BD/heads.json $BD/pagemap_final.json
python3 -c "import json,sys;a=json.load(open('$BD/pagemap.json'));b=json.load(open('$BD/pagemap_final.json'));print('TOC MATCHES FINAL RENDER' if a==b else 'TOC MISMATCH')"
python3 $T/sweep.py $BD/fq/${NAME}_s.pdf
pdfinfo $BD/fq/${NAME}_s.pdf | grep -E "^Pages"
mkdir -p $OUT && cp $BD/final.docx $OUT/$NAME.docx && cp $BD/fq/${NAME}_s.pdf $OUT/$NAME.pdf
if [[ " $* " == *" --dotx "* ]]; then
  rm -rf $BD/dotx && mkdir -p $BD/dotx && (cd $BD/dotx && unzip -q $BD/final.docx && sed -i 's#wordprocessingml.document.main+xml#wordprocessingml.template.main+xml#' '[Content_Types].xml')
  python3 $T/pack.py $BD/dotx $OUT/$NAME.dotx >/dev/null && echo "dotx written"
fi
ls -la $OUT/$NAME.*
