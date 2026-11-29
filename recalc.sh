#!/usr/bin/env bash
# Recalculate output/Flynas_IPO_Case.xlsx with headless LibreOffice so every formula's value is cached
# in the file (openpyxl writes formulas only). tests/ read those cached values with data_only=True.
set -euo pipefail
cd "$(dirname "$0")"
SOFFICE="${SOFFICE:-$(command -v soffice || command -v libreoffice || echo "/c/Program Files/LibreOffice/program/soffice.exe")}"
TMP="$(mktemp -d)"
"$SOFFICE" --headless --norestore --calc --convert-to xlsx:"Calc MS Excel 2007 XML" --outdir "$TMP" output/Flynas_IPO_Case.xlsx >/dev/null
mv -f "$TMP/Flynas_IPO_Case.xlsx" output/Flynas_IPO_Case.xlsx
rm -rf "$TMP"
echo "recalculated output/Flynas_IPO_Case.xlsx"
