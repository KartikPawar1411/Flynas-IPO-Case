"""Write output/Flynas_IPO_Case.xlsx and output/cell_map.json.

Every input cell gets a workbook name equal to its CSV field; every calculation cell gets a name equal
to its token. Formulas are the expressions from src/flynas_case.py written verbatim, so no formula
contains a hand-typed cell address and rows can move freely. Run recalc.sh afterwards to cache values.
"""
import json
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.workbook.defined_name import DefinedName

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import flynas_case as m  # noqa: E402

OUT = ROOT / "output"
XLSX = OUT / "Flynas_IPO_Case.xlsx"
NAVY = "1F2A44"
TITLE = Font(size=14, bold=True, color=NAVY)
HEAD = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
INPUT_FONT, INPUT_FILL = Font(color="0000FF"), PatternFill("solid", fgColor="FFF2CC")
BLANK_FILL = PatternFill("solid", fgColor="D9D9D9")
BOLD, NOTE = Font(bold=True), Font(size=9, italic=True, color="595959")
FMT = {"shares": "#,##0", "shares mn": "#,##0.000", "investors": "#,##0", "SAR mn": "#,##0.0;(#,##0.0)",
       "USD mn": "#,##0.0;(#,##0.0)", "SAR": "#,##0.00", "pct": "0.00%;(0.00%)", "fraction": "0.0%",
       "x": "0.00\"x\"", "SAR/share": "#,##0.00", "AED/share": "#,##0.00", "SAR/USD": "0.00",
       "shares/investor": "#,##0", "aircraft": "#,##0", "years": "0"}


def xl(expr):
    return "=" + expr.replace("**", "^")  # the only operator Python and Excel spell differently

wb = Workbook()
wb.remove(wb.active)
cell_map = {"calcs": {}, "checks": {}}


def name(token, ws, row, col="B"):
    assert not re.fullmatch(r"[A-Za-z]{1,3}\d+", token), f"{token} looks like a cell reference"
    wb.defined_names[token] = DefinedName(token, attr_text=f"'{ws.title}'!${col}${row}")


def sheet(title, heading, sub, headers, widths):
    ws = wb.create_sheet(title)
    ws["A1"], ws["A1"].font = heading, TITLE
    ws["A2"], ws["A2"].font = sub, NOTE
    for i, (h, w) in enumerate(zip(headers, widths), start=1):
        c = ws.cell(row=4, column=i, value=h)
        c.font, c.fill, c.alignment = HEAD, HEAD_FILL, Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[c.column_letter].width = w
    ws.freeze_panes = "A5"
    ws.sheet_view.showGridLines = False
    return ws


# Inputs: one row per CSV row, value highlighted, source alongside.
ws = sheet("Inputs", "flynas IPO case - inputs", "Yellow/blue = input typed from the cited source. Grey = could not be verified, left blank (see notes).",
           ["Field (workbook name)", "Value", "Unit", "Source URL", "Source date", "Notes"], [34, 16, 14, 60, 12, 90])
r = 5
for fname in m.FILES:
    ws.cell(row=r, column=1, value=f"data/{fname}").font = BOLD
    r += 1
    for row in m.read(fname):
        ws.cell(row=r, column=1, value=row["field"])
        v = ws.cell(row=r, column=2)
        if row["value"].strip():
            v.value, v.font, v.fill = float(row["value"]), INPUT_FONT, INPUT_FILL
            v.number_format = FMT.get(row["unit"], "General")
            name(row["field"], ws, r)
        else:
            v.fill = BLANK_FILL
        for col, key in enumerate(["unit", "source_url", "source_date", "notes"], start=3):
            ws.cell(row=r, column=col, value=row[key]).font = NOTE if key == "notes" else Font()
        r += 1
    r += 1


def calc_sheet(title, heading, sub):
    ws = sheet(title, heading, sub, ["Item", "Value", "Unit", "Token (workbook name)", "Formula"], [52, 16, 10, 34, 70])
    r, section = 5, None
    for sh, sec, token, expr, unit, label in m.CALCS:
        if sh != title:
            continue
        if sec != section:
            r += section is not None
            ws.cell(row=r, column=1, value=sec).font = BOLD
            section, r = sec, r + 1
        ws.cell(row=r, column=1, value=label)
        c = ws.cell(row=r, column=2, value=xl(expr))
        c.number_format = FMT.get(unit, "General")
        ws.cell(row=r, column=3, value=unit)
        ws.cell(row=r, column=4, value=token).font = NOTE
        ws.cell(row=r, column=5, value=expr).font = NOTE
        name(token, ws, r)
        cell_map["calcs"][token] = f"{title}!B{r}"
        r += 1


calc_sheet("Calc", "flynas IPO case - calculations", "Every value is a live formula over named inputs. SAR million unless stated; USD at the SAMA peg.")
calc_sheet("PricePath", "flynas IPO case - price path vs SAR 80 offer",
           "Post-listing prices are aggregator quotes (Yahoo, StockAnalysis, Investing.com) at irregular dates, except day one (Zawya/Argaam).")
calc_sheet(m.AF, "flynas asset finance - operating lease vs finance lease vs sale and leaseback under IFRS 16",
           "Illustrative block of new A320neo at IBA market value and rent; FY2025 balance sheet from an aggregator, reconciled to the company's 1.3x. Pro forma at delivery, FY2025 EBITDA held constant."),

# Checks: computed vs reported within a stated tolerance.
ws = sheet("Checks", "flynas IPO case - reconciliation checks", "Each row compares a model value with the reported figure. Tolerances reflect the rounding of the reported figure.",
           ["Check", "Computed", "Reported", "Difference", "Tolerance", "Result", "Why this tolerance"], [50, 16, 16, 14, 11, 10, 36])
first = r = 5
for label, comp, rep, tol, why in m.CHECKS:
    ws.cell(row=r, column=1, value=label)
    ws.cell(row=r, column=2, value=xl(comp)).number_format = "#,##0.0000"
    ws.cell(row=r, column=3, value=xl(rep)).number_format = "#,##0.0000"
    ws.cell(row=r, column=4, value=f"=B{r}-C{r}").number_format = "0.0000"
    ws.cell(row=r, column=5, value=tol)
    ws.cell(row=r, column=6, value=f'=IF(ABS(D{r})<=E{r},"PASS","FAIL")').font = BOLD
    ws.cell(row=r, column=7, value=why).font = NOTE
    cell_map["checks"][label] = f"Checks!F{r}"
    r += 1
ws.cell(row=r + 1, column=1, value="Summary").font = BOLD
ws.cell(row=r + 1, column=6, value=f'=IF(COUNTIF(F{first}:F{r - 1},"PASS")={len(m.CHECKS)},"ALL PASS","FAIL")').font = BOLD
cell_map["summary"] = f"Checks!F{r + 1}"

OUT.mkdir(exist_ok=True)
wb.save(XLSX)
(OUT / "cell_map.json").write_text(json.dumps(cell_map, indent=2) + "\n", encoding="utf-8")
print(f"wrote {XLSX.relative_to(ROOT)} ({len(cell_map['calcs'])} calcs, {len(cell_map['checks'])} checks)")
