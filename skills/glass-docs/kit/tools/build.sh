#!/bin/bash
# Usage: tools/build.sh <doc> [once]
# Builds eng/<doc>.js into build/<doc>/fixed.docx; three passes so the Contents page numbers equal the render.
set -e
B=$(cd "$(dirname "$0")/.." && pwd); T=$B/tools; DOC=$1; BD=$B/build/$DOC
pass() {
  (cd $B/eng && node $DOC.js)
  rm -rf $BD/unz && mkdir -p $BD/unz && (cd $BD/unz && unzip -q $BD/raw.docx)
  python3 $T/postfix.py $BD/unz --toc
  python3 $T/pack.py $BD/unz $BD/fixed.docx >/dev/null
  rm -rf $BD/qa && mkdir -p $BD/qa && cp $BD/fixed.docx $BD/qa/doc.docx && (cd $BD/qa && timeout 300 soffice --headless --convert-to pdf doc.docx >/dev/null 2>&1)
  python3 $T/pagemap.py $BD/qa/doc.pdf $BD/heads.json $BD/pagemap.json
}
if [ "$2" == "once" ]; then pass; exit 0; fi
rm -f $BD/pagemap.json; pass; pass; cp $BD/pagemap.json $BD/pagemap_prev.json; pass
cmp -s $BD/pagemap.json $BD/pagemap_prev.json && echo "PAGEMAP STABLE" || echo "PAGEMAP CHANGED"
