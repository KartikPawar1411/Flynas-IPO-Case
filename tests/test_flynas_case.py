import json
import math
import re
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import flynas_case as m  # noqa: E402

XLSX = ROOT / "output" / "Flynas_IPO_Case.xlsx"
CELL_MAP = json.loads((ROOT / "output" / "cell_map.json").read_text(encoding="utf-8"))
RESULTS = m.compute()
ROWS = [(f, row) for f in m.FILES for row in m.read(f)]


def _cell(wb, ref):
    sheet, addr = ref.split("!")
    return wb[sheet][addr]


@pytest.mark.parametrize("fname,row", ROWS, ids=[f"{f}:{r['field']}" for f, r in ROWS])
def test_every_row_is_sourced(fname, row):
    assert row["source_url"].startswith("https://"), row["source_url"]
    assert row["unit"] and row["notes"] and re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["source_date"])
    if not row["value"].strip():
        assert "NOT VERIFIED" in row["notes"], "a blank value must say why in notes"


@pytest.mark.parametrize("check", RESULTS["checks"], ids=[c["label"] for c in RESULTS["checks"]])
def test_reported_figure_reconciles(check):
    assert check["pass"], f"{check['computed']} vs {check['reported']} (tolerance {check['tolerance']})"


def test_excel_matches_python():
    wb = load_workbook(XLSX, data_only=True)
    assert set(CELL_MAP["calcs"]) == set(RESULTS["calcs"])
    for token, ref in CELL_MAP["calcs"].items():
        got, want = _cell(wb, ref).value, RESULTS["calcs"][token]
        assert got is not None, f"{token} at {ref} has no cached value: run recalc.sh"
        assert math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-9), f"{token}: Excel {got} vs Python {want}"


def test_checks_sheet_reads_all_pass():
    wb = load_workbook(XLSX, data_only=True)
    assert all(_cell(wb, ref).value == "PASS" for ref in CELL_MAP["checks"].values())
    assert _cell(wb, CELL_MAP["summary"]).value == "ALL PASS"


def test_outputs_are_formulas_over_names_only():
    wb = load_workbook(XLSX)
    for token, ref in CELL_MAP["calcs"].items():
        f = _cell(wb, ref).value
        assert isinstance(f, str) and f.startswith("="), f"{token} is hard-coded: {f!r}"
        assert not re.search(r"(?<!\w)\$?[A-Za-z]{1,3}\$?\d+(?!\w)", f[1:]), f"{token} uses a cell address: {f}"


def test_results_json_is_fresh():
    saved = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))
    assert saved == json.loads(json.dumps(RESULTS))


def test_readme_headline_figures_are_current():
    c, i = RESULTS["calcs"], RESULTS["inputs"]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    n = sum(ch["pass"] for ch in RESULTS["checks"])
    for s in [f"SAR {i['px_latest']:.2f}", f"−{abs(c['ret_px_latest']) * 100:.1f}%", f"{c['pe_fy2024_80']:.1f}x",
              f"{c['premium_to_air_arabia_80'] * 100:.0f}%", f"SAR {c['implied_price_at_air_arabia_pe']:.2f}",
              f"{c['latest_pe_fy2025adj']:.1f}x", f"SAR {c['forgone_total_sar_mn']:.0f}m", f"{n}%2F{len(RESULTS['checks'])}",
              *(f"**{c[k + '_leverage']:.2f}x (+{c[k + '_leverage_added']:.2f}x)**" for k in ("ol", "fl", "slb")),
              f"{c['leverage_fy2025']:.2f}x adjusted EBITDA", f"**{c['af_cost_discount'] * 100:.1f}% below market value**"]:
        assert s in readme, f"README is out of date: {s!r} not found"
