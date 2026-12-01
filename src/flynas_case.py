"""flynas (Tadawul: 4264) IPO case: reads data/*.csv, computes every figure, writes output/results.json.

Each calculation is one expression over named tokens (input fields or earlier calculations).
Python evaluates the expression here; build_workbook.py writes the identical string as an Excel
formula, with every token defined as a workbook name. One definition, two engines, compared in tests.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "output"
FILES = ["ipo_terms.csv", "financials.csv", "peers.csv", "day_one.csv", "price_path.csv", "asset_finance.csv"]
MN = "1000000"


def read(name):
    with open(DATA / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


# Dated prices: the day-one close plus every px_* row, labelled by its source date, so a new row adds itself.
PRICES = [(r["field"], r["source_date"]) for f in ("day_one.csv", "price_path.csv") for r in read(f)
          if r["field"] == "d1_close" or r["field"].startswith("px_")]

# (sheet, section, token, expression, unit, label). Expressions use only + - * / ( ) so they are valid in Python and Excel.
CALCS = [
    ("Calc", "1. Sizing", "offer_shares", "new_shares + existing_shares", "shares", "Offer shares (new + existing)"),
    ("Calc", "1. Sizing", "post_ipo_shares", "offer_shares / offer_pct_post_reported", "shares", "Post-IPO shares - DERIVED (offer / 30%)"),
    ("Calc", "1. Sizing", "pre_ipo_shares", "post_ipo_shares - new_shares", "shares", "Pre-IPO shares - DERIVED"),
    ("Calc", "1. Sizing", "offer_pct_of_reported_post", f"offer_shares / (post_ipo_shares_reported_mn * {MN})", "pct", "Offer as % of reported post-IPO shares (170.85m)"),
    ("Calc", "1. Sizing", "retail_share_of_offer", "retail_shares / offer_shares", "pct", "Retail tranche as % of offer"),
    ("Calc", "1. Sizing", "gross_proceeds_sar_mn", f"offer_shares * final_price / {MN}", "SAR mn", "Gross proceeds"),
    ("Calc", "1. Sizing", "gross_proceeds_usd_mn", "gross_proceeds_sar_mn / usd_peg", "USD mn", "Gross proceeds (USD at 3.75 peg)"),
    ("Calc", "1. Sizing", "primary_proceeds_sar_mn", f"new_shares * final_price / {MN}", "SAR mn", "Primary proceeds (new shares, to the company)"),
    ("Calc", "1. Sizing", "secondary_proceeds_sar_mn", f"existing_shares * final_price / {MN}", "SAR mn", "Secondary proceeds (existing shares, to sellers)"),
    ("Calc", "1. Sizing", "primary_share", "primary_proceeds_sar_mn / gross_proceeds_sar_mn", "pct", "Primary share of gross proceeds"),
    ("Calc", "1. Sizing", "dilution_new_shares", "new_shares / post_ipo_shares", "pct", "Dilution from new shares (% of post-IPO)"),
]
for s, p in [("76", "price_low"), ("80", "price_high"), ("final", "final_price")]:
    CALCS += [
        ("Calc", "2. Valuation", f"mcap_sar_mn_{s}", f"post_ipo_shares * {p} / {MN}", "SAR mn", f"Market cap at {p}"),
        ("Calc", "2. Valuation", f"mcap_usd_mn_{s}", f"mcap_sar_mn_{s} / usd_peg", "USD mn", f"Market cap (USD) at {p}"),
        ("Calc", "2. Valuation", f"pe_fy2024_{s}", f"mcap_sar_mn_{s} / net_profit_fy2024", "x", f"P/E on FY2024 net profit at {p}"),
        ("Calc", "2. Valuation", f"pe_fy2025adj_{s}", f"mcap_sar_mn_{s} / adj_net_profit_fy2025_reported", "x", f"P/E on FY2025 adjusted profit at {p} (HINDSIGHT)"),
        ("Calc", "2. Valuation", f"ps_fy2024_{s}", f"mcap_sar_mn_{s} / revenue_fy2024", "x", f"Price / FY2024 sales at {p}"),
        ("Calc", "2. Valuation", f"premium_to_air_arabia_{s}", f"pe_fy2024_{s} / air_arabia_pe - 1", "pct", f"Premium to Air Arabia P/E at {p}"),
    ]
CALCS += [
    ("Calc", "2. Valuation", "implied_price_at_air_arabia_pe", f"air_arabia_pe * net_profit_fy2024 * {MN} / post_ipo_shares", "SAR/share", "Implied price at Air Arabia's 10.7x on FY2024"),
    ("Calc", "3. Demand", "inst_coverage_full_offer", "inst_orders_sar_mn / gross_proceeds_sar_mn", "x", "Institutional coverage vs full offer"),
    ("Calc", "3. Demand", "inst_coverage_final_alloc", "inst_orders_sar_mn / (gross_proceeds_sar_mn * inst_alloc_pct)", "x", "Institutional coverage vs final 80% allocation"),
    ("Calc", "3. Demand", "retail_offer_value_sar_mn", f"retail_shares * final_price / {MN}", "SAR mn", "Retail tranche value"),
    ("Calc", "3. Demand", "retail_coverage", "retail_orders_sar_mn / retail_offer_value_sar_mn", "x", "Retail coverage (demand / tranche)"),
    ("Calc", "3. Demand", "retail_demand_shares", f"retail_orders_sar_mn * {MN} / final_price", "shares", "Retail demand in shares"),
    ("Calc", "3. Demand", "min_alloc_shares", "retail_investors * retail_min_alloc_shares", "shares", "Shares used by the 10-share minimum"),
    ("Calc", "3. Demand", "min_alloc_share_of_tranche", "min_alloc_shares / retail_shares", "pct", "Minimum allocation as % of retail tranche"),
    ("Calc", "3. Demand", "pro_rata_factor", "(retail_shares - min_alloc_shares) / (retail_demand_shares - min_alloc_shares)", "pct", "Pro-rata factor (recomputed)"),
    ("Calc", "3. Demand", "avg_retail_alloc_shares", "retail_shares / retail_investors", "shares", "Average retail allocation (shares)"),
    ("Calc", "3. Demand", "avg_retail_alloc_sar", "avg_retail_alloc_shares * final_price", "SAR", "Average retail allocation (SAR)"),
    ("Calc", "4. Aftermarket", "d1_open_return", "d1_open / final_price - 1", "pct", "Day-one open vs offer"),
    ("Calc", "4. Aftermarket", "d1_close_return", "d1_close / final_price - 1", "pct", "Day-one close vs offer"),
    ("Calc", "4. Aftermarket", "d1_high_return", "d1_high / final_price - 1", "pct", "Day-one high vs offer"),
    ("Calc", "4. Aftermarket", "d1_low_return", "d1_low / final_price - 1", "pct", "Day-one low vs offer"),
    ("Calc", "4. Aftermarket", "d1_turnover_pct_offer", "d1_volume_shares / offer_shares", "pct", "Day-one volume as % of offered shares"),
    ("Calc", "4. Aftermarket", "money_left_on_table_sar_mn", f"offer_shares * (d1_close - final_price) / {MN}", "SAR mn", "Money left on the table (negative = buyers lost)"),
]
for f, lab in PRICES:
    CALCS += [
        ("PricePath", lab, f"ret_{f}", f"{f} / final_price - 1", "pct", f"Return vs IPO price, {lab}"),
        ("PricePath", lab, f"mcap_sar_mn_{f}", f"post_ipo_shares * {f} / {MN}", "SAR mn", f"Market cap, {lab}"),
        ("PricePath", lab, f"ipo_buyers_pnl_sar_mn_{f}", f"offer_shares * ({f} - final_price) / {MN}", "SAR mn", f"IPO buyers' P&L on all offer shares, {lab}"),
    ]
CALCS += [
    ("Calc", "4. Aftermarket", "latest_pe_fy2025adj", "mcap_sar_mn_px_latest / adj_net_profit_fy2025_reported", "x", "Latest P/E on FY2025 adjusted profit"),
    ("Calc", "5. Earnings bridge", "ipo_items_fy2025", "sbp_fy2025 + ipo_fees_fy2025", "SAR mn", "FY2025 IPO items (share-based payment + fees)"),
    ("Calc", "5. Earnings bridge", "adj_net_profit_fy2025_calc", "net_profit_fy2025 + ipo_items_fy2025", "SAR mn", "FY2025 reported + IPO items"),
    ("Calc", "5. Earnings bridge", "sbp_pct_primary", "sbp_fy2025 / primary_proceeds_sar_mn", "pct", "Share-based payment as % of primary proceeds"),
    ("Calc", "5. Earnings bridge", "revenue_growth_fy2025", "revenue_fy2025 / revenue_fy2024 - 1", "pct", "FY2025 revenue growth"),
    ("Calc", "5. Earnings bridge", "net_profit_9m2026", "net_profit_1h2026 + net_profit_q3_2026", "SAR mn", "9M2026 net profit (1H2026 + Q3 2026)"),
    ("Calc", "6. Pricing alternative", "forgone_total_sar_mn", f"offer_shares * (price_high - price_low) / {MN}", "SAR mn", "Proceeds forgone at SAR 76 vs 80"),
    ("Calc", "6. Pricing alternative", "forgone_company_sar_mn", f"new_shares * (price_high - price_low) / {MN}", "SAR mn", "...of which the company"),
    ("Calc", "6. Pricing alternative", "forgone_sellers_sar_mn", f"existing_shares * (price_high - price_low) / {MN}", "SAR mn", "...of which the selling shareholders"),
    ("Calc", "6. Pricing alternative", "d1_return_if_76", "d1_close / price_low - 1", "pct", "Day-one return if priced at SAR 76"),
]

# Asset-finance extension: finance a block of new A320neo three ways and show IFRS 16 leverage.
# shortcut: annual rent in arrears, one rate for every structure, no maintenance reserves or tax; upgrade with lease-level terms.
AF = "AssetFinance"
LEASES = "(bs_lease_current_fy2025 + bs_lease_lt_fy2025)"
CALCS += [
    (AF, "7. FY2025 base (IFRS 16)", "debt_incl_leases_fy2025", f"bs_debt_current_fy2025 + bs_debt_lt_fy2025 + {LEASES}", "SAR mn", "Borrowings + lease liabilities, 31 Dec 2025"),
    (AF, "7. FY2025 base (IFRS 16)", "lease_share_of_debt_fy2025", f"{LEASES} / debt_incl_leases_fy2025", "pct", "Lease liabilities as % of total debt"),
    (AF, "7. FY2025 base (IFRS 16)", "net_debt_fy2025", "debt_incl_leases_fy2025 - bs_cash_fy2025 - bs_st_investments_fy2025", "SAR mn", "Net debt incl. leases"),
    (AF, "7. FY2025 base (IFRS 16)", "net_debt_ex_leases_fy2025", f"net_debt_fy2025 - {LEASES}", "SAR mn", "Net debt excl. leases (negative = net cash)"),
    (AF, "7. FY2025 base (IFRS 16)", "leverage_fy2025", "net_debt_fy2025 / adj_ebitda_fy2025", "x", "Net debt / adjusted EBITDA"),
    (AF, "7. FY2025 base (IFRS 16)", "net_debt_cut_fy2025", "1 - net_debt_fy2025 / bs_net_debt_fy2024", "pct", "Net debt reduction vs FY2024"),
    (AF, "7. FY2025 base (IFRS 16)", "af_rate", "finance_cost_fy2025 / ((bs_total_debt_fy2024 + debt_incl_leases_fy2025) / 2)", "pct", "Discount rate proxy: finance cost / average debt incl. leases"),
    (AF, "8. The block of aircraft", "af_fv_sar_mn", "af_aircraft * af_value_usd_mn * usd_peg", "SAR mn", "Market value of the block (sale price in the SLB)"),
    (AF, "8. The block of aircraft", "af_rent_sar_mn", "af_aircraft * af_rent_usd_mn_month * 12 * usd_peg", "SAR mn", "Annual market rent for the block"),
    (AF, "8. The block of aircraft", "af_annuity", "(1 - 1 / (1 + af_rate) ** af_term_years) / af_rate", "x", "Annuity factor over the lease term"),
    (AF, "8. The block of aircraft", "af_pv_rent_sar_mn", "af_rent_sar_mn * af_annuity", "SAR mn", "PV of rent = IFRS 16 lease liability"),
    (AF, "8. The block of aircraft", "af_pv_to_fv", "af_pv_rent_sar_mn / af_fv_sar_mn", "pct", "PV of rent / market value"),
    (AF, "8. The block of aircraft", "slb_gain_rec_per_ac", "slb_gain_2023 / slb_aircraft_2023", "SAR mn", "Recognised SLB gain per aircraft, 2023 (calibration)"),
    (AF, "8. The block of aircraft", "slb_gain_rec", "slb_gain_rec_per_ac * af_aircraft", "SAR mn", "Recognised SLB gain on the block"),
    (AF, "8. The block of aircraft", "slb_gain_total", "slb_gain_rec / (1 - af_pv_to_fv)", "SAR mn", "Full gain (market value - cost) implied by IFRS 16 para 100"),
    (AF, "8. The block of aircraft", "af_cost_sar_mn", "af_fv_sar_mn - slb_gain_total", "SAR mn", "Implied flynas purchase price from Airbus - DERIVED"),
    (AF, "8. The block of aircraft", "af_cost_discount", "slb_gain_total / af_fv_sar_mn", "pct", "Implied discount to market value"),
    (AF, "9a. Operating lease from a lessor", "ol_liability", "af_pv_rent_sar_mn", "SAR mn", "Lease liability (= right-of-use asset)"),
    (AF, "9a. Operating lease from a lessor", "ol_cost_y1", "ol_liability / af_term_years + ol_liability * af_rate", "SAR mn", "Year-1 P&L: depreciation + interest"),
    (AF, "9a. Operating lease from a lessor", "ol_net_debt", "net_debt_fy2025 + ol_liability", "SAR mn", "Pro forma net debt"),
    (AF, "9a. Operating lease from a lessor", "ol_leverage", "ol_net_debt / adj_ebitda_fy2025", "x", "Pro forma net debt / adjusted EBITDA"),
    (AF, "9b. Finance lease (full payout, title transfers)", "fl_liability", "af_cost_sar_mn", "SAR mn", "Lease liability = flynas purchase price, 100% financed"),
    (AF, "9b. Finance lease (full payout, title transfers)", "fl_payment", "fl_liability / af_annuity", "SAR mn", "Annual payment over the lease term"),
    (AF, "9b. Finance lease (full payout, title transfers)", "fl_cost_y1", "fl_liability / af_life_years + fl_liability * af_rate", "SAR mn", "Year-1 P&L: depreciation over useful life + interest"),
    (AF, "9b. Finance lease (full payout, title transfers)", "fl_net_debt", "net_debt_fy2025 + fl_liability", "SAR mn", "Pro forma net debt"),
    (AF, "9b. Finance lease (full payout, title transfers)", "fl_leverage", "fl_net_debt / adj_ebitda_fy2025", "x", "Pro forma net debt / adjusted EBITDA"),
    (AF, "9c. Buy from Airbus, then sale and leaseback", "slb_rou", "af_cost_sar_mn * af_pv_to_fv", "SAR mn", "Right-of-use asset = cost x PV / market value"),
    (AF, "9c. Buy from Airbus, then sale and leaseback", "slb_liability", "af_pv_rent_sar_mn", "SAR mn", "Lease liability"),
    (AF, "9c. Buy from Airbus, then sale and leaseback", "slb_cost_y1", "slb_rou / af_term_years + slb_liability * af_rate", "SAR mn", "Year-1 P&L: depreciation + interest (before the day-one gain)"),
    (AF, "9c. Buy from Airbus, then sale and leaseback", "slb_net_debt", "net_debt_fy2025 + slb_liability - slb_gain_total", "SAR mn", "Pro forma net debt (cash in = market value - cost)"),
    (AF, "9c. Buy from Airbus, then sale and leaseback", "slb_leverage", "slb_net_debt / adj_ebitda_fy2025", "x", "Pro forma net debt / adjusted EBITDA"),
]
for s in ("ol", "fl", "slb"):
    CALCS.append((AF, "10. Leverage added (turns of adjusted EBITDA)", f"{s}_leverage_added", f"{s}_leverage - leverage_fy2025", "x",
                  {"ol": "Operating lease", "fl": "Finance lease", "slb": "Sale and leaseback"}[s]))

# (label, computed expression, reported expression, tolerance, why that tolerance)
CHECKS = [
    ("Offer shares = new + existing", "offer_shares", "offer_shares_reported", 0, "exact share counts"),
    ("Offer = 30% of post-IPO shares (Argaam 170.85m)", "offer_pct_of_reported_post", "offer_pct_post_reported", 0.0005, "170.85m is rounded"),
    ("Derived post-IPO shares = 170.85m", f"post_ipo_shares / {MN}","post_ipo_shares_reported_mn", 0.005, "reported to 0.01m"),
    ("Retail tranche = 20% of offer", "retail_share_of_offer", "1 - inst_alloc_pct", 0.00001, "exact counts, rounded to whole shares"),
    ("Gross proceeds = SAR 4.1bn", "gross_proceeds_sar_mn", "gross_proceeds_reported_sar_mn", 50, "reported to SAR 0.1bn"),
    ("Primary share = 34%", "primary_share", "primary_share_reported", 0.005, "reported to 1pp, on net proceeds"),
    ("Market cap at SAR 80 = SAR 13.7bn", "mcap_sar_mn_80", "mcap_reported_sar_mn", 50, "reported to SAR 0.1bn"),
    ("Institutional coverage = ~100x (99.8x unverified)", "inst_coverage_full_offer", "inst_coverage_reported", 0.5, "reported as approximately 100x"),
    ("Retail coverage = 349.7%", "retail_coverage", "retail_coverage_reported", 0.0005, "reported to 0.1pp"),
    ("Pro-rata factor = 12.3%", "pro_rata_factor", "retail_factor_reported", 0.0005, "reported to 0.1pp"),
    ("Reported + IPO items = adjusted SAR 556m", "adj_net_profit_fy2025_calc", "adj_net_profit_fy2025_reported", 1, "reported to SAR 1m"),
    ("9M2026 = 1H2026 + Q3 2026", "net_profit_9m2026", "net_profit_9m2026_reported", 0.01, "reported to SAR 0.01m"),
    ("Latest market cap = quoted market cap", "mcap_sar_mn_px_latest", "mcap_latest_quoted_sar_mn", 0.5, "quote uses 170.85m shares"),
    ("FY2025 borrowings + leases = quoted total debt", "debt_incl_leases_fy2025", "bs_total_debt_fy2025_quoted", 1, "quoted to SAR 1m"),
    ("FY2025 net debt / adj. EBITDA = 1.3x (company)", "leverage_fy2025", "leverage_reported_fy2025", 0.05, "reported to 0.1x"),
    ("FY2025 net debt cut = 27% (company)", "net_debt_cut_fy2025", "net_debt_cut_reported_fy2025", 0.005, "reported to 1pp"),
    ("SLB journal balances (IFRS 16 para 100)", "af_fv_sar_mn + slb_rou - af_cost_sar_mn - slb_liability - slb_gain_rec", "0", 1e-6,
     "cash + ROU = aircraft + liability + gain"),
]


def inputs():
    """field -> float for every CSV row with a value; blank (unverified) rows are left out."""
    out = {}
    for name in FILES:
        for row in read(name):
            if row["value"].strip():
                assert row["field"] not in out, f"duplicate field {row['field']}"
                out[row["field"]] = float(row["value"])
    return out


def _eval(expr, ns):
    assert re.fullmatch(r"[\w\s+\-*/()]+", expr), expr  # only arithmetic over tokens, never anything else
    return eval(expr, {"__builtins__": {}}, ns)


def compute():
    inp = inputs()
    ns, calcs = dict(inp), {}
    for _, _, token, expr, _, _ in CALCS:
        assert token not in ns, f"token clash {token}"
        ns[token] = calcs[token] = _eval(expr, ns)
    checks = []
    for label, comp, rep, tol, why in CHECKS:
        c, r = _eval(comp, ns), _eval(rep, ns)
        checks.append({"label": label, "computed": c, "reported": r, "diff": c - r, "tolerance": tol,
                       "pass": abs(c - r) <= tol, "why": why})
    return {"inputs": inp, "calcs": calcs, "checks": checks, "all_pass": all(ch["pass"] for ch in checks)}


def main():
    res = compute()
    OUT.mkdir(exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    for ch in res["checks"]:
        print(f"{'PASS' if ch['pass'] else 'FAIL'}  {ch['label']}: computed {ch['computed']:,.4f} vs reported {ch['reported']:,.4f}")
    print("ALL PASS" if res["all_pass"] else "FAILURES")


if __name__ == "__main__":
    main()
