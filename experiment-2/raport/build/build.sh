#!/bin/sh
# Construieste raportul experimentului 2 (sablonul din repo-ul test-sintaxa-prompt; pandoc + xelatex, font Tinos).
# Ruleaza din experiment-2/raport/build:  sh build.sh
set -e
pandoc ../raport_experiment_2.md -f markdown+autolink_bare_uris+raw_tex --shift-heading-level-by=-1 --template=template.tex -o report.tex
xelatex -interaction=nonstopmode report.tex >/dev/null 2>&1 || true
xelatex -interaction=nonstopmode report.tex > build.log 2>&1 || true
grep -E "Overfull|Error|Missing character|Undefined" report.log | head -20 || true
pdfinfo report.pdf | grep -E "Pages|Page size"
cp report.pdf ../../rezultate/raport_experiment_2.pdf
