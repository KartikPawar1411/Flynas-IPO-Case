"""Build output/Flynas_IPO_Tearsheet.pdf (one page) and docs/img/tearsheet.png from output/results.json.

Every number is read from results.json; run `python src/flynas_case.py` first. Only the "My call" box is judgement.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

import pymupdf
from reportlab.graphics.charts.barcharts import HorizontalBarChart, VerticalBarChart
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import flynas_case as m  # noqa: E402

R = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))
C, I = R["calcs"], R["inputs"]
PDF, PNG = ROOT / "output" / "Flynas_IPO_Tearsheet.pdf", ROOT / "docs" / "img" / "tearsheet.png"

NAVY, TEAL, RED, SLATE, LIGHT, RULE = (colors.HexColor(h) for h in ("#0A2540", "#1F5AA6", "#B42318", "#A9C1E0", "#EEF2F7", "#D0D7E1"))
base = ParagraphStyle("b", fontName="Helvetica", fontSize=8.5, leading=10.6, textColor=colors.HexColor("#0A2540"))
small = ParagraphStyle("s", parent=base, fontSize=7, leading=8.6, textColor=colors.HexColor("#5E6878"))
head = ParagraphStyle("h", parent=base, fontName="Helvetica-Bold", fontSize=9.6, leading=12, textColor=colors.white, backColor=NAVY, borderPadding=(2, 3, 2, 3), spaceBefore=6, spaceAfter=5)

HDR_BG = NAVY
_NEG = re.compile(r"^[−-]\s?((?:US\$|SAR |INR |Rs |₹|\$)?[\d,]*\.?\d+(?:\s?(?:%|x|bp|pp|cr|mn|bn|m))?)$")
_BLANK = {"", "–", "—", "-", "n/a", "n.a.", "n.m."}


def _isnum(s):
    s = re.sub(r"<[^>]+>", "", str(s)).strip()
    return bool(s) and len(s) < 22 and (s[0].isdigit() or s[0] in "-−+($₹~" or s.startswith(("US$", "SAR", "INR", "Rs", "USD")))


def cells(rows, bold_cols=(0,), bold_rows=(), style=None):
    """Banking table cells: white bold header on navy, figure columns right-aligned, bare negatives in brackets."""
    st = style or base
    ncol = max(len(r) for r in rows)
    body = rows[1:] or rows
    numc = []
    for j in range(ncol):
        col = [r[j] for r in body if j < len(r) and re.sub(r"<[^>]+>", "", str(r[j])).strip().lower() not in _BLANK]
        numc.append(j > 0 and bool(col) and sum(_isnum(c) for c in col) * 2 >= len(col))
    out = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            txt = str(c)
            if i and _NEG.match(txt.strip()):
                txt = _NEG.sub(r"(\1)", txt.strip())
            if i == 0 or j in bold_cols or i in bold_rows:
                txt = f"<b>{txt}</b>"
            line.append(Paragraph(txt, ParagraphStyle(f"c{i}{j}", parent=st, alignment=2 if numc[j] else 0,
                                                      textColor=colors.white if i == 0 else st.textColor)))
        out.append(line)
    return out
W, H = landscape(letter)
M, GAP = 0.4 * inch, 0.22 * inch
COLW = (W - 2 * M - 2 * GAP) / 3

mn = lambda x: f"{'-' if x < 0 else ''}SAR {abs(x):,.0f}m"  # noqa: E731
pc = lambda x: f"{x * 100:+.1f}%"  # noqa: E731
pp = lambda x: f"{x * 100:.1f}%"  # noqa: E731
xx = lambda x: f"{x:.1f}x"  # noqa: E731
day = lambda d: date.fromisoformat(d).strftime("%d %b %Y").lstrip("0")  # noqa: E731
STYLE = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE),
         ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
         ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5)]


def kv(rows, w0=1.05 * inch):
    t = Table([[Paragraph(f"<b>{a}</b>", base), Paragraph(b, base)] for a, b in rows], colWidths=[w0, COLW - w0])
    t.setStyle(TableStyle(STYLE))
    return t


def grid(rows, w0=1.55 * inch):
    n = len(rows[0]) - 1
    t = Table(cells(rows),
              colWidths=[w0] + [(COLW - w0) / n] * n)
    t.setStyle(TableStyle(STYLE + [("BACKGROUND", (0, 0), (-1, 0), HDR_BG), ("ALIGN", (1, 0), (-1, -1), "RIGHT")]))
    return t


def bars(labels, values, fills, title, fmt, vertical=False, height=1.75 * inch):
    d = Drawing(COLW, height)
    ch = VerticalBarChart() if vertical else HorizontalBarChart()
    ch.x, ch.y = (22, 22) if vertical else (92, 6)
    ch.width, ch.height = COLW - ch.x - 8, height - ch.y - 18
    ch.data, ch.barSpacing = [values], 2
    ch.categoryAxis.categoryNames = labels
    ch.categoryAxis.labels.fontName = ch.valueAxis.labels.fontName = "Helvetica"
    ch.categoryAxis.labels.fontSize = ch.valueAxis.labels.fontSize = 6.4
    ch.valueAxis.visibleGrid, ch.valueAxis.gridStrokeColor, ch.valueAxis.strokeColor = True, RULE, RULE
    span = max(max(values), 0) - min(min(values), 0)
    ch.valueAxis.valueMin = min(min(values), 0) - (0.12 * span if min(values) < 0 else 0)
    ch.valueAxis.valueMax = max(max(values), 0) + 0.15 * span
    ch.valueAxis.visible = vertical  # horizontal bars carry their own value labels
    ch.categoryAxis.reverseDirection = not vertical
    ch.barLabelFormat, ch.barLabels.fontName, ch.barLabels.fontSize = fmt, "Helvetica-Bold", 6.6
    ch.barLabels.boxAnchor = "s" if vertical else "w"
    if vertical:
        ch.barLabels.dy = 2
        ch.categoryAxis.labelAxisMode = "low"
    for i, f in enumerate(fills):
        ch.bars[(0, i)].fillColor = f
    ch.bars.strokeColor = None
    d.add(ch)
    d.add(String(0, height - 9, title, fontName="Helvetica-Bold", fontSize=7.4, fillColor=NAVY))
    return d


def header(canvas, _doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, H - 0.78 * inch, W, 0.78 * inch, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor("#1F5AA6"))
    canvas.rect(0, H - 0.78 * inch - 2.5, W, 2.5, stroke=0, fill=1)
    canvas.setFont("Helvetica", 5.8)
    canvas.setFillColor(colors.HexColor("#A9C1E0"))
    canvas.drawRightString(W - M, H - 0.16 * inch, "STRICTLY PRIVATE AND CONFIDENTIAL  |  FOR DISCUSSION PURPOSES ONLY")
    canvas.setStrokeColor(colors.HexColor("#D0D7E1"))
    canvas.setLineWidth(0.5)
    canvas.line(M, 0.37 * inch, W - M, 0.37 * inch)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 17)
    canvas.drawString(M, H - 0.42 * inch, "flynas IPO  |  Tadawul: 4264  |  ECM case study")
    canvas.setFont("Helvetica", 8.4)
    canvas.drawRightString(W - M, H - 0.42 * inch, "github.com/KartikPawar1411/Flynas-IPO-Case")
    canvas.drawString(M, H - 0.62 * inch, f"SAR {C['gross_proceeds_sar_mn'] / 1000:.1f}bn (USD {C['gross_proceeds_usd_mn'] / 1000:.2f}bn) raised at "
                      f"SAR {I['final_price']:.0f}, the top of the SAR {I['price_low']:.0f}-{I['price_high']:.0f} range. Priced 21 May 2025, "
                      f"first trade 18 Jun 2025. Reconstructed from public sources; {sum(c['pass'] for c in R['checks'])}/{len(R['checks'])} "
                      "reported figures reconcile.")
    canvas.setFillColor(colors.HexColor("#5E6878"))
    canvas.setFont("Helvetica", 6.2)
    canvas.drawString(M, 0.24 * inch, "Sources: flynas.com, Argaam, Zawya, EnterpriseAM, FAB Securities, SAMA; prices after day one are aggregator quotes "
                      "(Yahoo, StockAnalysis, Investing.com). Post-IPO share count derived (offer / 30%). Peer set of one. Not investment advice.")
    canvas.restoreState()


def col1():
    return [
        Paragraph("Offer terms", head), kv([
            ("Issuer", "flynas Company, Saudi low-cost airline; first airline listed on the Saudi Exchange"),
            ("Offer", f"{C['offer_shares']:,.0f} shares: {I['new_shares']:,.0f} new + {I['existing_shares']:,.0f} existing; "
                      f"{pp(C['offer_shares'] / C['post_ipo_shares'])} of post-IPO capital"),
            ("Range / price", f"SAR {I['price_low']:.0f}-{I['price_high']:.0f} / <b>SAR {I['final_price']:.0f}</b> (top)"),
            ("Gross proceeds", f"{mn(C['gross_proceeds_sar_mn'])} (USD {C['gross_proceeds_usd_mn']:,.0f}m at 3.75)"),
            ("Primary / secondary", f"{mn(C['primary_proceeds_sar_mn'])} ({pp(C['primary_share'])}) / {mn(C['secondary_proceeds_sar_mn'])}"),
            ("Market cap at offer", f"{mn(C['mcap_sar_mn_final'])} (USD {C['mcap_usd_mn_final']:,.0f}m)"),
            ("Dilution", f"{pp(C['dilution_new_shares'])} from new shares"),
            ("Advisors", "Goldman Sachs Saudi Arabia, Morgan Stanley Saudi Arabia, BSF Capital (lead manager): joint financial advisors and underwriters"),
        ]),
        # Dates from the source notes in data/ipo_terms.csv (Argaam 1810533, 1812608, 1815703, 1818735; Zawya retail release).
        Paragraph("Timeline (2025)", head), kv([
            ("5 May", "Intention to float and prospectus"), ("12-18 May", "Price range SAR 76-80; institutional book-building"),
            ("21 May", "Priced at SAR 80"), ("28 May-1 Jun", "Retail subscription"), ("2 Jun", "Final allocation announced"),
            ("18 Jun", "First trade on the Main Market"),
        ], w0=0.8 * inch),
        Paragraph("Demand and allocation", head), kv([
            ("Institutional", f"Orders above SAR {I['inst_orders_sar_mn'] / 1000:,.0f}bn: <b>{xx(C['inst_coverage_full_offer'])}</b> the offer, "
                              f"{xx(C['inst_coverage_final_alloc'])} the final {I['inst_alloc_pct']:.0%} allocation"),
            ("Retail", f"{I['retail_investors']:,.0f} investors, {mn(I['retail_orders_sar_mn'])}: <b>{pp(C['retail_coverage'])}</b> covered"),
            ("Allocation", f"{I['retail_min_alloc_shares']:.0f}-share minimum uses {C['min_alloc_shares'] / 1e6:.2f}m shares "
                           f"({pp(C['min_alloc_share_of_tranche'])} of tranche); rest pro rata at {pp(C['pro_rata_factor'])}"),
            ("Average fill", f"{C['avg_retail_alloc_shares']:.1f} shares (SAR {C['avg_retail_alloc_sar']:,.0f}) per retail investor"),
        ]),
    ]


def col2():
    rows = [["", "SAR 76", "SAR 80"]] + [[lab] + [f.format(C[f"{k}_{p}"]) if isinstance(f, str) else f(C[f"{k}_{p}"]) for p in ("76", "80")]
                                          for lab, k, f in [
        ("Market cap (SAR m)", "mcap_sar_mn", "{:,.0f}"), ("Market cap (USD m)", "mcap_usd_mn", "{:,.0f}"),
        ("P/E FY2024", "pe_fy2024", "{:.1f}x"), ("P/E FY2025 adj. (hindsight)", "pe_fy2025adj", "{:.1f}x"),
        ("Price / FY2024 sales", "ps_fy2024", "{:.2f}x"), ("Premium to Air Arabia", "premium_to_air_arabia", pc)]]
    bridge = [["FY2025 earnings bridge", "SAR m"], ["Reported net profit", f"{I['net_profit_fy2025']:,.1f}"],
              ["+ IPO share-based payment", f"{I['sbp_fy2025']:,.1f}"], ["+ IPO fees", f"{I['ipo_fees_fy2025']:,.1f}"],
              ["= Adjusted (company: 556)", f"<b>{C['adj_net_profit_fy2025_calc']:,.1f}</b>"]]
    return [
        Paragraph("Valuation at the range", head), grid(rows),
        Spacer(1, 6),
        bars(["flynas at SAR 80", "flynas at SAR 76", "Air Arabia (FAB, 16 May 2025)", "flynas at SAR 40.06, FY25 adj."],
             [C["pe_fy2024_80"], C["pe_fy2024_76"], I["air_arabia_pe"], C["latest_pe_fy2025adj"]],
             [NAVY, colors.HexColor("#7F9CC2"), TEAL, SLATE], "P/E (x): flynas on FY2024 vs the only listed peer", "%.1fx"),
        Paragraph(f"At Air Arabia's {I['air_arabia_pe']:.1f}x, FY2024 profit of {mn(I['net_profit_fy2024'])} implies "
                  f"<b>SAR {C['implied_price_at_air_arabia_pe']:.2f}</b> a share. FAB's 10.7x is trailing twelve months; on FY2024 the same note shows 11.2x.", small),
        Paragraph("Earnings after the IPO", head), grid(bridge, w0=COLW * 0.62),
        Paragraph(f"The share-based payment equals {pp(C['sbp_pct_primary'])} of primary proceeds. FY2025 revenue {pc(C['revenue_growth_fy2025'])}. "
                  f"9M2026 net profit {mn(C['net_profit_9m2026'])} (1H {I['net_profit_1h2026']:,.1f}, Q3 +{I['net_profit_q3_2026']:,.1f}).", small),
    ]


def col3():
    labs = [day(d) for _, d in m.PRICES]
    rets = [C[f"ret_{f}"] for f, _ in m.PRICES]
    last_f, last_d = m.PRICES[-1]
    return [
        Paragraph("Aftermarket vs the SAR 80 offer", head),
        bars(labs, [r * 100 for r in rets], [TEAL if r >= 0 else RED for r in rets], "Return vs offer price at each dated close (%)", "%+.1f",
             vertical=True, height=1.9 * inch),
        kv([
            ("Day one", f"Open {pc(C['d1_open_return'])}, low {pc(C['d1_low_return'])}, high {pc(C['d1_high_return'])}, "
                        f"close <b>{pc(C['d1_close_return'])}</b> at SAR {I['d1_close']:.2f}"),
            ("Turnover", f"{I['d1_volume_shares'] / 1e6:.2f}m shares, {pp(C['d1_turnover_pct_offer'])} of the offer"),
            ("Left on table", f"{mn(C['money_left_on_table_sar_mn'])}: IPO buyers lost money on day one"),
            (f"Latest ({day(last_d)})", f"SAR {I[last_f]:.2f}, <b>{pc(C[f'ret_{last_f}'])}</b>; market cap {mn(C[f'mcap_sar_mn_{last_f}'])}; "
                                         f"{xx(C['latest_pe_fy2025adj'])} FY2025 adj."),
            ("IPO buyers' P&amp;L", f"{mn(C[f'ipo_buyers_pnl_sar_mn_{last_f}'])} on all offer shares"),
        ]),
        Paragraph("My call (judgement, not reconstruction)", head),
        Table([[Paragraph(
            f"SAR 80 was defensible. Pricing at SAR 76 would have given up {mn(C['forgone_total_sar_mn'])} "
            f"({mn(C['forgone_company_sar_mn'])} company, {mn(C['forgone_sellers_sar_mn'])} sellers) to turn a "
            f"{pc(C['d1_close_return'])} day one into {pc(C['d1_return_if_76'])}. The Israel-Iran escalation came after pricing, and the "
            f"2026 losses came after listing; neither was in the offer price. I would have spent the effort on allocation quality, "
            f"not on the last SAR 4.", base)]], colWidths=[COLW],
            style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E4ECF6")), ("BOX", (0, 0), (-1, -1), 0.6, TEAL),
                              ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                              ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)])),
    ]


doc = SimpleDocTemplate(str(PDF), pagesize=landscape(letter), leftMargin=M, rightMargin=M, topMargin=0.9 * inch, bottomMargin=0.42 * inch,
                        title="flynas IPO tearsheet", author="Kartik Pawar", subject="ECM case study: flynas (Tadawul 4264) IPO")
layout = Table([[col1(), col2(), col3()]], colWidths=[COLW, COLW + GAP, COLW + GAP])  # the gap is the left padding of columns 2 and 3
layout.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("LEFTPADDING", (1, 0), (2, 0), GAP)]))
doc.build([layout], onFirstPage=header)
assert len(pymupdf.open(PDF)) == 1, "tearsheet must fit on one page"
PNG.parent.mkdir(parents=True, exist_ok=True)
pymupdf.open(PDF)[0].get_pixmap(dpi=120).save(PNG)
print(f"wrote {PDF.relative_to(ROOT)} and {PNG.relative_to(ROOT)}")
