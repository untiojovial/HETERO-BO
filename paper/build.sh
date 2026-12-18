#!/usr/bin/env bash
# Build main.pdf and supplement.pdf (cross-references between them via xr). Run from paper/.
set -euo pipefail
cd "$(dirname "$0")"
for i in 1 2; do
  pdflatex -interaction=nonstopmode -halt-on-error supplement.tex >/dev/null; bibtex supplement >/dev/null || true
  pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null; bibtex main >/dev/null || true
done
pdflatex -interaction=nonstopmode -halt-on-error supplement.tex >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
grep -h "undefined\|Undefined" main.log supplement.log || echo "no undefined references"
