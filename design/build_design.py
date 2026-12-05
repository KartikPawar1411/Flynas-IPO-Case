"""Build the web slide deck and the one-pager / dashboard canvas from output/results.json.

    python design/build_design.py        (from the repository root, after src/flynas_case.py)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "design"))

import corp_kit as K  # noqa: E402

R = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))
assert R["all_pass"], "run src/flynas_case.py: a reconciliation check fails"
I, C = R["inputs"], R["calcs"]
n_checks = len(R["checks"])
m = lambda v, d=0: f"{v:,.{d}f}"  # noqa: E731
pc = lambda v, d=1: f"{v * 100:+.{d}f}%".replace("-", "−")  # noqa: E731
x = lambda v, d=1: f"{v:.{d}f}x"  # noqa: E731
FOOT = "Company, Argaam, Zawya, FAB Securities and SAMA · prices after day one are aggregator quotes · not investment advice"

after = [("Offer, 21 May 2025", I["final_price"], 0.0, C["mcap_sar_mn_final"], 0.0),
         ("Day-one close, 18 Jun 2025", I["d1_close"], C["ret_d1_close"], C["mcap_sar_mn_d1_close"], C["ipo_buyers_pnl_sar_mn_d1_close"]),
         ("One week, 25 Jun 2025", I["px_week1"], C["ret_px_week1"], C["mcap_sar_mn_px_week1"], C["ipo_buyers_pnl_sar_mn_px_week1"]),
         ("26 Nov 2026", I["px_2026_11_26"], C["ret_px_2026_11_26"], C["mcap_sar_mn_px_2026_11_26"], C["ipo_buyers_pnl_sar_mn_px_2026_11_26"]),
         ("Latest, 29 Nov 2026", I["px_latest"], C["ret_px_latest"], C["mcap_sar_mn_px_latest"], C["ipo_buyers_pnl_sar_mn_px_latest"])]
after_rows = [[d, f"{p:.2f}", "–" if i == 0 else pc(r), m(mc), "–" if i == 0 else m(pnl, 1)] for i, (d, p, r, mc, pnl) in enumerate(after)]
pe_bars = [("flynas at SAR 80, FY2024", C["pe_fy2024_80"], x(C["pe_fy2024_80"]), "navy"),
           ("flynas at SAR 76, FY2024", C["pe_fy2024_76"], x(C["pe_fy2024_76"]), "blue"),
           ("flynas at SAR 40.06, FY2025 adj.", C["latest_pe_fy2025adj"], x(C["latest_pe_fy2025adj"]), "blue"),
           ("Air Arabia (FAB, 16 May 2025)", I["air_arabia_pe"], x(I["air_arabia_pe"]), "amber")]
val_rows = [["Market cap (SAR m)", m(C["mcap_sar_mn_76"]), m(C["mcap_sar_mn_80"])],
            ["Market cap (USD m)", m(C["mcap_usd_mn_76"]), m(C["mcap_usd_mn_80"])],
            ["P / E FY2024", x(C["pe_fy2024_76"]), x(C["pe_fy2024_80"])],
            ["P / E FY2025 adjusted (hindsight)", x(C["pe_fy2025adj_76"]), x(C["pe_fy2025adj_80"])],
            ["Price / FY2024 sales", x(C["ps_fy2024_76"], 2), x(C["ps_fy2024_80"], 2)],
            ["Premium to Air Arabia P / E", pc(C["premium_to_air_arabia_76"]), pc(C["premium_to_air_arabia_80"])]]
bridge_rows = [["Reported net profit", m(I["net_profit_fy2025"], 1)], ["+ IPO share-based payment", m(I["sbp_fy2025"], 1)],
               ["+ IPO fees", m(I["ipo_fees_fy2025"], 1)], ["= Adjusted net profit (company: 556)", m(C["adj_net_profit_fy2025_calc"], 1)]]
af_rows = [["Liability added (IFRS 16)", m(C["ol_liability"], 1), m(C["fl_liability"], 1), m(C["slb_liability"], 1)],
           ["Cash in at delivery", "–", "–", m(C["slb_gain_total"], 1)],
           ["Net debt added", m(C["ol_liability"], 1), m(C["fl_liability"], 1), m(C["slb_net_debt"] - C["net_debt_fy2025"], 1)],
           ["Day-one gain in P&L", "–", "–", m(C["slb_gain_rec"], 1)],
           ["Year-1 depreciation + interest", m(C["ol_cost_y1"], 1), m(C["fl_cost_y1"], 1), m(C["slb_cost_y1"], 1)],
           ["Net debt / adj. EBITDA", f"{x(C['ol_leverage'], 2)} (+{C['ol_leverage_added']:.2f}x)", f"{x(C['fl_leverage'], 2)} (+{C['fl_leverage_added']:.2f}x)",
            f"{x(C['slb_leverage'], 2)} (+{C['slb_leverage_added']:.2f}x)"]]

slides = [
    {"type": "cover", "id": "cover", "eyebrow": "ECM case study · Tadawul: 4264",
     "title": ["flynas IPO", "Tadawul, 2025"],
     "lede": f"SAR {m(C['gross_proceeds_sar_mn'])}m (USD {m(C['gross_proceeds_usd_mn'])}m) raised at SAR 80, the top of the SAR 76–80 range",
     "tag": f"Reconstructed from public sources · {n_checks}/{n_checks} reported figures reconcile"},
    {"type": "kpi", "id": "summary", "eyebrow": "The deal in brief", "title": "Priced at the top of the range on a ~100x book, then fell 3.4% on day one",
     "cards": [("Gross proceeds", f"SAR {m(C['gross_proceeds_sar_mn'])}m", f"{C['primary_share']:.0%} primary, {1 - C['primary_share']:.0%} secondary"),
               ("Offer price", "SAR 80", f"P / E {x(C['pe_fy2024_80'])} FY2024"),
               ("Institutional cover", x(C["inst_coverage_full_offer"]), "of the full offer"),
               ("Latest, 29 Nov 2026", pc(C["ret_px_latest"]), f"SAR {I['px_latest']:.2f}")],
     "points": [f"Offer of {m(C['offer_shares'])} shares: {m(I['new_shares'])} new and {m(I['existing_shares'])} existing, {C['offer_pct_of_reported_post']:.1%} of post-IPO capital.",
                f"Market cap at the offer price was SAR {m(C['mcap_sar_mn_80'])}m (USD {m(C['mcap_usd_mn_80'])}m).",
                "Goldman Sachs Saudi Arabia, Morgan Stanley Saudi Arabia and BSF Capital were joint financial advisors and underwriters; BSF Capital was lead manager."]},
    {"type": "table", "id": "valuation", "eyebrow": "Valuation at the range", "title": f"SAR 80 meant {x(C['pe_fy2024_80'])} FY2024 earnings, a {C['premium_to_air_arabia_80']:.0%} premium to Air Arabia",
     "header": ["", "SAR 76", "SAR 80"], "widths": [50, 25, 25], "hl": 2, "rows": val_rows,
     "points": [f"At Air Arabia's {x(I['air_arabia_pe'])}, FY2024 profit of SAR {m(I['net_profit_fy2024'])}m implies SAR {C['implied_price_at_air_arabia_pe']:.2f} a share.",
                "FAB's 10.7x is trailing twelve months to 1Q25; on FY2024 the same note shows 11.2x."]},
    {"type": "bars", "id": "peer", "eyebrow": "Peer multiple", "title": "The only listed regional low-cost peer traded at about a third of the multiple",
     "rows": pe_bars, "note": "P / E. flynas at SAR 40.06 is on FY2025 profit adjusted for IPO items."},
    {"type": "kpi", "id": "demand", "eyebrow": "Demand and allocation", "title": "Institutions drove the book; the retail minimum used most of the retail tranche",
     "cards": [("Institutional orders", f"SAR {m(I['inst_orders_sar_mn'] / 1000)}bn", f"{x(C['inst_coverage_final_alloc'])} the final 80% allocation"),
               ("Retail coverage", f"{C['retail_coverage']:.1%}", f"{m(I['retail_investors'])} investors"),
               ("10-share minimum", f"{C['min_alloc_share_of_tranche']:.1%}", "of the retail tranche"),
               ("Average retail fill", f"{C['avg_retail_alloc_shares']:.1f} shares", f"SAR {m(C['avg_retail_alloc_sar'])}")],
     "points": [f"After the minimum, the rest went pro rata at {C['pro_rata_factor']:.1%}, matching the reported 12.3%.",
                "Saudi books are allocated to institutions first and scaled back, so orders tend to be inflated."]},
    {"type": "table", "id": "aftermarket", "eyebrow": "Aftermarket", "title": f"IPO buyers lost SAR {m(-C['money_left_on_table_sar_mn'])}m on day one and SAR {m(-C['ipo_buyers_pnl_sar_mn_px_latest'])}m by November 2026",
     "header": ["Date", "Price (SAR)", "vs offer", "Market cap (SAR m)", "IPO buyers' P&L (SAR m)"], "widths": [30, 15, 15, 20, 20], "hl": 1, "rows": after_rows,
     "points": [f"Day one: open {pc(C['d1_open_return'])}, low {pc(C['d1_low_return'])}, high {pc(C['d1_high_return'])}; turnover {C['d1_turnover_pct_offer']:.1%} of the offer.",
                "Prices after day one are aggregator quotes (Yahoo, StockAnalysis, Investing.com)."]},
    {"type": "split", "id": "earnings", "eyebrow": "Earnings after the IPO", "title": "FY2025 was a loss only because of IPO items",
     "header": ["FY2025, SAR m", "Value"], "widths": [70, 30], "hl": 3, "rows": bridge_rows,
     "side_cards": [("Share-based payment vs primary proceeds", f"{C['sbp_pct_primary']:.1%}"), ("FY2025 revenue growth", pc(C["revenue_growth_fy2025"])),
                    ("9M2026 net profit", f"SAR {m(C['net_profit_9m2026'], 1)}m"), ("P / E at SAR 40.06, FY2025 adj.", x(C["latest_pe_fy2025adj"]))]},
    {"type": "kpi", "id": "leverage", "eyebrow": "Asset finance · starting point, 31 Dec 2025", "title": f"Leverage of {x(C['leverage_fy2025'], 2)} is almost all aircraft leases",
     "cards": [("Net debt incl. leases", f"SAR {m(C['net_debt_fy2025'])}m", f"{x(C['leverage_fy2025'], 2)} adjusted EBITDA"),
               ("Leases share of debt", f"{C['lease_share_of_debt_fy2025']:.1%}", f"of SAR {m(C['debt_incl_leases_fy2025'])}m"),
               ("Net cash ex leases", f"SAR {m(-C['net_debt_ex_leases_fy2025'])}m", "borrowings less cash"),
               ("Discount rate", f"{C['af_rate']:.1%}", "finance cost / average debt")],
     "points": [f"Illustrative block of 10 new A320neo: SAR {m(C['af_fv_sar_mn'], 1)}m market value, SAR {m(C['af_rent_sar_mn'], 1)}m rent a year (IBA).",
                f"The 2023 sale and leaseback gain implies flynas buys {C['af_cost_discount']:.1%} below market value."]},
    {"type": "table", "id": "assetfinance", "eyebrow": "Asset finance · 10 aircraft, SAR m", "title": "Sale and leaseback adds the least leverage under IFRS 16",
     "header": ["", "Operating lease", "Finance lease", "Buy, then sale and leaseback"], "widths": [34, 20, 20, 26], "hl": 5, "rows": af_rows,
     "points": ["Illustrative: block size, IBA values, 20-year life, one 8.6% rate, annual rent in arrears, FY2025 EBITDA held constant.",
                f"Only SAR {m(C['slb_gain_rec'], 1)}m of the SAR {m(C['slb_gain_total'], 1)}m sale-and-leaseback gain is booked on day one (IFRS 16 para 100)."]},
    {"type": "recs", "id": "view", "eyebrow": "Analyst view · judgement, not reconstruction", "title": "SAR 80 was defensible; allocation mattered more than the last SAR 4",
     "boxes": [("The cost of SAR 76", [f"SAR {m(C['forgone_total_sar_mn'], 1)}m less proceeds: SAR {m(C['forgone_company_sar_mn'], 1)}m company, SAR {m(C['forgone_sellers_sar_mn'], 1)}m sellers.",
                                        f"Day one would have closed {pc(C['d1_return_if_76'])} instead of {pc(C['ret_d1_close'])}.",
                                        "The Israel–Iran escalation came after pricing; at SAR 76 buyers would still be down about 47%."]),
               ("What I would have done", ["Price at SAR 80 on a ~100x book for the first Saudi airline listing.",
                                           "Push harder on allocation to long-only accounts over inflated orders.",
                                           "Fund part of the Airbus order by finance lease, not all by sale and leaseback."])]},
    {"type": "points", "id": "method", "dark": True, "eyebrow": "Methodology", "title": "Rebuilt from public sources, checked two ways",
     "points": ["Every input is a dated public figure with its source URL in data/*.csv.",
                "Python computes every figure; an Excel workbook computes the same figures with live formulas.",
                f"{n_checks} reported figures reconcile to the computed values within stated tolerances.",
                "The tests require the Python and Excel values to match.",
                "The analyst view is the only judgement in the case and is labelled as such."]},
]
K.deck(ROOT / "design" / "slides", "flynas IPO - ECM case study", slides, FOOT,
       [("The deal", "cover"), ("Valuation and demand", "valuation"), ("After the IPO", "aftermarket"), ("Asset finance and view", "leverage")])

kp = [("Gross proceeds", f"SAR {m(C['gross_proceeds_sar_mn'])}m", f"USD {m(C['gross_proceeds_usd_mn'])}m"), ("Offer price", "SAR 80", "top of SAR 76–80"),
      ("P / E FY2024", x(C["pe_fy2024_80"]), f"Air Arabia {x(I['air_arabia_pe'])}"), ("Day one", pc(C["ret_d1_close"]), f"close SAR {I['d1_close']:.2f}"),
      ("29 Nov 2026", pc(C["ret_px_latest"]), f"SAR {I['px_latest']:.2f}")]
onepager = {"page_title": "flynas IPO summary", "h": 1140, "board": "Deal one-pager", "eyebrow": "ECM case study · Tadawul: 4264",
            "title": "flynas IPO: top of the range, then a weak aftermarket",
            "subline": "Priced 21 May 2025 · first trade 18 June 2025 · SAR unless stated · reconstructed from public sources",
            "rec_title": "Analyst view (judgement)", "rec_lines": [("SAR 80:", "defensible on a ~100x book"), ("Better lever:", "allocation quality, not price")],
            "kpis": kp,
            "left": [{"title": "Offer structure", "stack": [("Primary", C["primary_share"] * 100, K.NAVY), ("Secondary", (1 - C["primary_share"]) * 100, K.BLUE)],
                      "table": (["", "SAR m"], [["Primary (new shares)", m(C["primary_proceeds_sar_mn"], 1)], ["Secondary (existing)", m(C["secondary_proceeds_sar_mn"], 1)],
                                                ["Gross proceeds", m(C["gross_proceeds_sar_mn"], 1)]]), "total": True},
                     {"title": "Demand", "table": (["", "Value"], [["Institutional cover, full offer", x(C["inst_coverage_full_offer"])], ["Retail coverage", f"{C['retail_coverage']:.1%}"],
                                                                 ["Retail pro-rata factor", f"{C['pro_rata_factor']:.1%}"]])}],
            "right": [{"title": "P / E vs the only listed peer", "bars": [(lab, v, d) for lab, v, d, _ in pe_bars]},
                      {"title": "Aftermarket", "table": (["Date", "Price", "vs offer"], [r[:3] for r in after_rows[1:]])}],
            "risks_title": "Funding 10 A320neo: net debt / adj. EBITDA",
            "risks": [("Operating lease", x(C["ol_leverage"], 2), f"+{C['ol_leverage_added']:.2f}x"), ("Finance lease", x(C["fl_leverage"], 2), f"+{C['fl_leverage_added']:.2f}x"),
                      ("Sale and leaseback", x(C["slb_leverage"], 2), f"+{C['slb_leverage_added']:.2f}x"), ("Today, 31 Dec 2025", x(C["leverage_fy2025"], 2), "80% leases")],
            "boxes": [("Sources", "Company, Argaam, Zawya, EnterpriseAM, FAB Securities, SAMA; later prices are aggregator quotes"),
                      ("Illustrative", "The aircraft block, IBA values and single discount rate are assumptions; the analyst view is judgement")],
            "foot": FOOT}
dash = {"page_title": "flynas IPO dashboard concept", "h": 1400, "board": "Deal dashboard concept", "brand": "ECM case · flynas (4264)", "tag": "Public sources",
        "toggles": ["SAR 80", "SAR 76"], "toggle_label": "Offer price",
        "nav": ["Overview", "Offer terms", "Valuation", "Demand", "Allocation", "Aftermarket", "Earnings", "Asset finance", "Checks"],
        "side_note": ("Reconciliation", f"{n_checks} of {n_checks} reported figures", "Python and Excel compute the same values"),
        "title": "Overview", "subline": "flynas Company · Saudi Exchange Main Market · priced 21 May 2025",
        "alert": ("Priced at the top, traded below.", f"Day one {pc(C['ret_d1_close'])}; {pc(C['ret_px_latest'])} by 29 Nov 2026."),
        "kpis": [("Gross proceeds", m(C["gross_proceeds_sar_mn"]), f"SAR m · {C['primary_share']:.0%} primary"),
                 ("Market cap at offer", m(C["mcap_sar_mn_80"]), f"SAR m · USD {m(C['mcap_usd_mn_80'])}m"),
                 ("P / E FY2024", x(C["pe_fy2024_80"]), f"{C['premium_to_air_arabia_80']:.0%} premium"),
                 ("Institutional cover", x(C["inst_coverage_full_offer"]), "full offer"), ("Retail cover", f"{C['retail_coverage']:.0%}", "of tranche"),
                 ("IPO buyers' P&L", m(C["ipo_buyers_pnl_sar_mn_px_latest"]).replace("-", "−"), "SAR m at SAR 40.06")],
        "chart": {"title": "Market cap at each dated close", "sub": f"SAR m · from {m(C['mcap_sar_mn_final'])} at the offer to {m(C['mcap_sar_mn_px_latest'])}",
                  "labels": [a[0] for a in after], "ticks": ["Offer", "Day one", "Week one", "26 Nov 2026", "29 Nov 2026"],
                  "series": [("Market cap", [a[3] for a in after], K.BLUE)]},
        "rows": [[{"title": "Valuation at the range", "table": (["", "SAR 76", "SAR 80"], val_rows[:5])},
                  {"title": "P / E vs peer", "bars": [(lab, v, d) for lab, v, d, _ in pe_bars]}],
                 [{"title": "FY2025 earnings bridge", "table": (["SAR m", "Value"], bridge_rows)},
                  {"title": "Funding 10 A320neo", "table": (["Structure", "ND / EBITDA"], [["Operating lease", x(C["ol_leverage"], 2)], ["Finance lease", x(C["fl_leverage"], 2)],
                                                                                         ["Sale and leaseback", x(C["slb_leverage"], 2)]])}]],
        "foot": FOOT}
K.canvas(ROOT / "design" / "canvas", "flynas IPO - Deal One-Pager and Dashboard Design", onepager, dash)
print("built")
