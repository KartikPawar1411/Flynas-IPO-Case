# flynas IPO | ECM case study

[![tests](https://github.com/KartikPawar1411/Flynas-IPO-Case/actions/workflows/tests.yml/badge.svg)](https://github.com/KartikPawar1411/Flynas-IPO-Case/actions/workflows/tests.yml)
![checks](https://img.shields.io/badge/reported_figures_reconciled-17%2F17-1F5AA6)
![market](https://img.shields.io/badge/Saudi_Exchange-4264-0A2540)

**How the Saudi Exchange's first airline IPO was priced, allocated and traded, rebuilt from public sources with every number checked twice.**

**Result.** flynas raised **SAR 4.1bn (USD 1.09bn)** at **SAR 80**, the top of its SAR 76–80 range, on an institutional book of about **100x**. At that price:
- The market cap was **SAR 13.7bn**, **31.5x FY2024 earnings**: a **195% premium** to Air Arabia's 10.7x.
- At Air Arabia's multiple, the price implies **SAR 27.15** a share.

Day one closed at **SAR 77.30 (−3.4%)**. On 29 November 2026 the stock was at **SAR 40.06 (−49.9%)**: IPO buyers have lost **SAR 2.0bn** on the shares offered. Pricing at SAR 76 would have cost the issuer and sellers **SAR 205m** (see [Analyst view](#analyst-view-how-i-would-have-priced-it)).

**Asset-finance extension.** Funding 10 new A320neo by sale and leaseback adds **0.36x** to net debt / EBITDA under IFRS 16, against **0.52x** for an operating lease and **0.66x** for a finance lease ([details](#asset-finance-extension-lease-finance-lease-or-sale-and-leaseback)).

[![Tearsheet](docs/img/tearsheet.png)](output/Flynas_IPO_Tearsheet.pdf)
<sub>One-page deal tearsheet, built from `results.json`. Click it for the PDF.</sub>

| Open | What it is |
|---|---|
| [**Tearsheet**](output/Flynas_IPO_Tearsheet.pdf) | One page: terms, timeline, demand, valuation vs peer, earnings bridge, aftermarket, my call |
| [**Workbook**](output/Flynas_IPO_Case.xlsx) | Inputs with sources, Calc, PricePath, AssetFinance, Checks. Every output is a live formula over named inputs; the Checks sheet reads ALL PASS |
| [**Inputs**](data/) | Six CSVs; every row carries value, unit, source URL, source date and notes |
| [**Model**](src/flynas_case.py) | ~100 calculations and 17 reconciliation checks, each one expression shared with the workbook |
| [**Presentation design**](design/) | An 11-slide web deck, a deal one-pager and a dashboard concept, all read from output/results.json |

## Summary

flynas, the Saudi low-cost airline, listed on the Saudi Exchange (Tadawul: 4264) on 18 June 2025, raising SAR 4.1bn (USD 1.09bn) from 51.26m shares: 34% new shares and 66% sold by existing shareholders. Goldman Sachs Saudi Arabia, Morgan Stanley Saudi Arabia and BSF Capital (Banque Saudi Fransi Capital) were the joint financial advisors and underwriters; BSF Capital was lead manager. The deal priced at the top of its SAR 76–80 range on a book of about 100x and still closed day one 3.4% below the offer price. By 29 November 2026 the shares were at SAR 40.06, 49.9% under the IPO price. This repository rebuilds the deal from public sources: Python computes every figure, an Excel workbook computes the same figures with live formulas, and the tests require the two to match.

## The deal in 30 seconds

| | |
|---|---|
| Issuer | flynas Company (Tadawul: 4264), Main Market |
| Offer | 51,255,568 shares = 17,426,893 new + 33,828,675 existing; 30.0% of post-IPO capital |
| Price | SAR 80, top of the SAR 76–80 range; book-building 12–18 May, priced 21 May 2025 |
| Gross proceeds | SAR 4,100.4m (USD 1,093.5m): SAR 1,394.2m primary (34.0%), SAR 2,706.3m secondary |
| Market cap at offer | SAR 13,668m (USD 3,645m) |
| Valuation | 31.5x FY2024 net profit, 1.81x FY2024 sales |
| Demand | Institutional orders above SAR 409bn (99.7x the offer); retail 349.7% covered by 666,069 investors |
| Allocation | 80% institutional, 20% retail; 10-share retail minimum, then 12.3% pro rata |
| Day one (18 Jun 2025) | Open 77.50, high 84.10, low 69.90, close 77.30 (−3.4%) |
| Latest (29 Nov 2026) | SAR 40.06 (−49.9%), market cap SAR 6,844m |

## What the numbers show

1. **The price carried a large premium to the one listed peer.** At SAR 80 flynas sold at 31.5x FY2024 net profit (SAR 433.5m). Air Arabia traded at 10.7x in FAB Securities' 16 May 2025 note, so the premium was 195%. At Air Arabia's multiple, flynas shares would have been worth SAR 27.15. The bases differ slightly: FAB's 10.7x is trailing twelve months to 1Q25, while flynas is on FY2024. The same note shows Air Arabia at 11.2x on FY2024, which gives a 182% premium.
2. **Demand came almost entirely from institutions.** Orders of SAR 409bn covered the full offer 99.7x and the final 80% institutional allocation 124.7x. Retail orders of SAR 2,868m covered the retail tranche 3.5x.
3. **The 10-share retail minimum used up most of the retail tranche.** 666,069 investors × 10 shares = 6.66m shares, 65.0% of the 10.25m-share retail tranche. Applying the 12.3% factor to the rest reproduces the reported figure (12.30%). The average retail investor received 15.4 shares, worth SAR 1,231.
4. **Day one went against IPO buyers but traded heavily.** The stock opened at −3.1%, swung from −12.6% to +5.1% and closed at −3.4%, so buyers of the offer were down SAR 138.4m on the day. Volume of 27.66m shares was 54.0% of the shares offered. A week later (25 June 2025) the close was SAR 80.60, 0.75% above the offer price.
5. **FY2025 net profit was negative only because of IPO items.** The reported FY2025 net loss of SAR 527.0m plus the SAR 981.9m share-based payment and SAR 101m of IPO fees gives SAR 555.9m, matching the company's adjusted SAR 556m. The share-based payment alone equals 70.4% of the SAR 1,394.2m primary proceeds. FY2025 revenue grew 3.8%.
6. **The 2026 losses came after the IPO.** 9M2026 net profit was −SAR 95.7m (1H2026 −122.7m plus Q3 +27.0m). At SAR 40.06 the market cap is SAR 6,844m, 12.3x FY2025 adjusted profit, and IPO buyers' paper loss on the full offer is SAR 2,047m.

## Asset-finance extension: lease, finance lease or sale and leaseback?

How should flynas fund the next block of aircraft from its Airbus order, and what does each route do to leverage now that IFRS 16 puts every lease on the balance sheet? The [AssetFinance sheet](output/Flynas_IPO_Case.xlsx) prices an illustrative block of **10 new A320neo** three ways, using the inputs in [`data/asset_finance.csv`](data/asset_finance.csv).

**Starting point, 31 Dec 2025.** Borrowings SAR 1,484.5m plus lease liabilities SAR 5,990.0m (80.1% of debt), less SAR 4,199.3m of cash and short-term investments, gives net debt of **SAR 3,275.2m, 1.30x adjusted EBITDA of SAR 2,510m**. The company reports 1.3x and a 27% fall in net debt; the model gets 1.30x and 26.9%. Without leases flynas has net cash of SAR 2,714.8m, so its leverage is almost all aircraft leases. Finance cost over average debt gives a discount rate of 8.6%.

**The block.** IBA puts a new A320neo at about USD 55m and USD 400k a month in rent: SAR 2,062.5m of market value and SAR 180.0m of rent a year for 10 aircraft. Over flynas's typical 12-year lease, the rent is worth SAR 1,314.9m today, 63.8% of market value. flynas's 2023 sale and leaseback of 19 aircraft booked a SAR 283.2m gain (prospectus), SAR 14.9m an aircraft. Under IFRS 16 para 100 only the share of the gain on the rights actually sold is booked, so that figure implies flynas buys from Airbus at SAR 1,651.3m, **19.9% below market value**.

| SAR m, 10 aircraft | Operating lease | Finance lease | Buy, then sale and leaseback |
|---|---|---|---|
| Who buys from Airbus | Lessor | flynas, 100% financed | flynas, sells to the lessor at delivery |
| Liability added (IFRS 16) | 1,314.9 | 1,651.3 | 1,314.9 |
| Cash in at delivery | – | – | 411.2 (market value − cost) |
| Net debt added | 1,314.9 | 1,651.3 | 903.7 |
| Right-of-use or aircraft asset | 1,314.9 | 1,651.3 | 1,052.7 (cost × PV / market value) |
| Day-one gain in P&L | – | – | 149.1 (of a 411.2 total gain) |
| Year-1 depreciation + interest | 222.7 | 224.7 | 200.9 |
| **Net debt / adj. EBITDA** | **1.83x (+0.52x)** | **1.96x (+0.66x)** | **1.66x (+0.36x)** |
| Under IAS 17 (before 2019) | Off balance sheet; SAR 180.0m rent inside EBITDA | On balance sheet, SAR 1,651.3m | Off balance sheet; full SAR 411.2m gain at once |

What the table shows:
1. **IFRS 16 erased the operating lease's balance-sheet advantage.** Under IAS 17 the lease added no debt; now it adds SAR 1,314.9m and 0.52x. A lease still adds less debt than ownership because the liability is the PV of 12 years of rent, not the aircraft's full value.
2. **The sale and leaseback adds the least leverage** because flynas keeps its Airbus discount as cash (SAR 411.2m). The same liability as the operating lease is partly offset by that cash: +0.36x against +0.52x.
3. **IFRS 16 also shrank the gain.** Only SAR 149.1m of the SAR 411.2m gain is booked on day one; the rest reduces the right-of-use asset and comes through as lower depreciation (year-1 cost SAR 200.9m against SAR 222.7m for the plain lease).
4. **Lease cost is front-loaded.** Year-1 depreciation plus interest on the operating lease is SAR 222.7m against SAR 180.0m of cash rent, so moving from IAS 17 to IFRS 16 lifts EBITDA but lowers early-year profit.

Assumptions to keep in mind: the block size, IBA's market value and rent, a 20-year life with no residual value for the owned aircraft, one 8.6% rate for every structure, annual rent in arrears, no maintenance reserves, and FY2025 EBITDA held constant. The balance-sheet lines are aggregator quotes because flynas's own statements refuse automated access; four checks tie them to the company's reported figures.

## Analyst view: how I would have priced it

*This section is judgement, not reconstruction. Every other section of this README and the repository reports sourced figures only.*

**The case for SAR 80.** With a book of about 100x, pricing below the top of the range needs a reason. Pricing at the top of the range is the usual outcome for a book that size. flynas was the first airline to list in Saudi Arabia, so investors could not get this exposure on the local market any other way, and the 31.5x headline multiple covered growth (225 aircraft on order at the time of the IPO) that Air Arabia's 10.7x did not reflect. Most of the extra SAR 4 per share also went to the sellers, who were the price-sensitive party.

**The case against.** A 195% premium to the only listed regional low-cost carrier is a lot to ask in a cyclical, fuel-exposed industry. A 100x book in a Saudi IPO also says less about price tolerance than it would elsewhere: the whole offer is initially allocated to institutions and scaled back, so investors tend to inflate their orders. A book that size can overstate real demand at the top of the range.

**The cost of SAR 76.** Pricing at SAR 76 would have given up SAR 205.0m of proceeds: SAR 69.7m (5% of primary proceeds) from the company and SAR 135.3m from the selling shareholders. Against the same day-one close of SAR 77.30, buyers would have been up 1.7% instead of down 3.4%. In other words, SAR 205m of extra proceeds against a day-one loss of SAR 138m for IPO buyers.

**What the offer price could not have changed.** Pricing was fixed on 21 May 2025. The Israel–Iran conflict escalated in the week before the 18 June listing ([Reuters via Profit, 15 Jun 2025](https://profit.pakistantoday.com.pk/2025/06/15/gulf-markets-slide-as-israel-iran-conflict-escalates-regional-tensions-rattle-investors); [Skift, 18 Jun 2025](https://skift.com/2025/06/18/saudi-low-cost-carrier-flynas-launches-ipo-but-israel-iran-conflict-weighs-on-market/)), after the price was set, and the day-one swing from −12.6% to +5.1% looks more like that shock than a pricing error. The 2026 results, hit by a regional conflict the company dates to February 2026 and by higher fuel costs, explain the later fall to SAR 40. At SAR 76, IPO buyers would still be down 47%.

**My call.** SAR 80 was defensible, and I would have priced there as well. The small day-one discount was the price of a shock no bookrunner could see on 21 May. What I would have pushed harder on is the allocation: favouring long-only accounts over the inflated orders would have done more for the aftermarket than SAR 4 off the price.

**Fleet funding.** Sale and leaseback is the cheapest route on headline leverage and turns the order-book discount into cash, which is why flynas used it for most deliveries before the IPO. The company now says it is moving to "a more balanced mix of owned and leased aircraft". On this model, owning 10 aircraft through a finance lease instead costs about 0.30x of extra leverage and gives up SAR 149m of day-one gain, in exchange for keeping the residual value and avoiding 12 years of fixed rent. With SAR 2.7bn of net cash outside leases, flynas can afford that. I would do it for part of the order, not all of it.

## Built to be checked

- **Sources.** Every input is a row in `data/*.csv` with `value, unit, source_url, source_date, notes`. Sources are the company (flynas.com IPO page and results release), Argaam, Zawya, EnterpriseAM, the FAB Securities note, SAMA and the CMA-published prospectus. The asset-finance block uses IBA appraisals, labelled `ASSUMPTION`. Post-listing prices come from aggregators (Yahoo Finance, StockAnalysis, Investing.com) and are labelled `AGGREGATOR QUOTE`. A figure that could not be verified is left blank and says why.
- **No hard-coding.** Each calculation is one expression over named tokens in `src/flynas_case.py`. Python evaluates it, and `build_workbook.py` writes the same string as an Excel formula, with every input and result defined as a workbook name. No formula contains a cell address; a test enforces this.
- **Checks.** The Checks sheet and `results.json` compare 17 computed figures with reported ones, each within a tolerance set by the precision of the reported figure, and roll up to `ALL PASS`. The checks cover offer = 30% of post-IPO shares, gross proceeds SAR 4.1bn, primary 34%, market cap SAR 13.7bn, institutional coverage ~100x, retail coverage 349.7%, pro-rata factor 12.3%, reported + IPO items = SAR 556m, 9M2026 = 1H + Q3, latest market cap = quoted market cap, FY2025 debt lines = quoted total debt, net debt / adjusted EBITDA = 1.3x, net debt cut = 27%, and the IFRS 16 sale-and-leaseback journal balancing.
- **Tests** (`pytest`, run in GitHub Actions on every push):
  - every CSV row is sourced over https;
  - every check reconciles;
  - every value LibreOffice caches in the workbook matches Python to a relative 1e-9, found through `output/cell_map.json`;
  - the Checks sheet reads `ALL PASS`;
  - `output/results.json` equals a fresh compute;
  - the headline figures in this README match `results.json`, so a price update cannot leave the README behind.
- **CI** tests the committed workbook, JSON and README first, then rebuilds everything from the CSVs and tests again.

**Where sources conflicted, and what this repo does**

| Figure | Conflict | Resolution |
|---|---|---|
| Institutional coverage | The brief cites 99.8x. Every page read says ~100x / 100x. 99.8x appears only in a search summary of the Saudi Exchange pricing notice, which returns HTTP 403. | Check run against ~100x with 0.5x tolerance; 99.8x row left blank as NOT VERIFIED. The model's 99.7x uses SAR 409bn, a floor ("more than"). |
| Retail investors | Argaam text 666,069 vs table 666,070 | Text figure used; the effect on the factor is under 0.0001pp. |
| Retail orders | Argaam table "SAR 2,868 bln" vs text "approximately SAR 2.9 billion" | SAR 2,868m: the table's units slip, and it reproduces 349.7%. |
| Offer as % of pre-IPO capital | Argaam 1810533: 33.4% (text) vs 34.3% (table) | Not used; the model works from post-IPO capital (30%). |
| Air Arabia P/E | FAB note: 10.70x (ratio box) vs 11.2x on FY2024 at CMP (valuation table) | 10.7x as specified; 11.2x noted. |
| Lead manager name | "BSF Capital" vs "Saudi Fransi Capital" | Same firm (Banque Saudi Fransi Capital). |
| SAMA peg URL | The brief's URL returns 404 | Live page at `/en-US/MediaCenter/News/Pages/news-557.aspx`. |

## Limitations

- **Peer set of one.** Air Arabia is the only comparable, at one date and on one broker's trailing P/E, whose period (TTM to 1Q25) differs from flynas's FY2024.
- **Post-IPO share count is derived.** No exact figure was found in an accessible source, so it is computed as offer / 30% = 170,851,893.3, labelled DERIVED. It agrees with Argaam's rounded 170.85m. Pre-IPO shares derived this way come to 153,425,000, matching Argaam's 153.43m.
- **Aftermarket prices are aggregator quotes at irregular dates.** The Saudi Exchange pages (company profile, listing notice, announcements) refuse automated access, so prices after day one come from Yahoo, StockAnalysis and Investing.com.
- **Asset-finance figures are illustrative.** The block, IBA's value and rent, the useful life and the single discount rate are assumptions; the FY2025 balance sheet is an aggregator quote reconciled to the company's 1.3x.
- **No TASI index comparison.** Returns are absolute, not relative to the market.
- **Adjusted earnings use the company's definition**, which excludes the share option plan expense and IPO fees.
- Other sources the brief named could not be read: the ITF PDF and the flynas IPO PDFs (HTTP 403), the financialreports.eu FY2025 filing (redirect refused here) and the Zawya SMC-debut article (HTTP 400). Argaam's reproductions of the filings are used instead, and each row's notes say which.

## Five questions an interviewer would ask

1. **Why did a ~100x book still trade down on day one?** The size of a Saudi book says little about price tolerance, because the whole offer is first allocated to institutions and then scaled back. The listing also came days after the Israel–Iran conflict escalated, after pricing.
2. **Who bore the cost of pricing at SAR 80 rather than 76?** IPO buyers bore SAR 205m (51.26m shares × SAR 4), 66% of which went to the selling shareholders and 34% to the company. At SAR 76 the day-one return would have been +1.7% instead of −3.4%.
3. **How does the retail allocation work?** Each of the 666,069 investors first gets 10 shares (6.66m shares, 65% of the tranche). The remaining 3.59m shares are split pro rata on the unfilled demand of 29.19m shares, a factor of 12.3%.
4. **Was FY2025 really a loss-making year?** Only on a reported basis. The SAR 981.9m IPO share-based payment and SAR 101m of fees turn a SAR 556m adjusted profit into a SAR 527m loss.
5. **What is the stock worth on the IPO's own yardstick now?** At SAR 40.06 it trades at 12.3x FY2025 adjusted profit, close to the 10.7x Air Arabia multiple it was priced at a 195% premium to, with 9M2026 at a SAR 95.7m loss.

## Presentation design

`design/` adds a presentation layer in the same navy and blue palette as the tearsheet and workbook.
`python design/build_design.py` regenerates all of it from `output/results.json`, and stops if the checks there do not all pass:

- `design/slides/project/`: an 11-slide web deck (one HTML file per slide plus a shared `deck.css`)
- `design/canvas/project/`: a deal one-pager (`Main.dc.html`) and a dashboard concept for the case (`Dashboard.dc.html`)

The analyst-view slide is labelled as judgement, not reconstruction, as it is in this README.

| One-pager | Deck |
|---|---|
| ![Deal one-pager](design/preview/one_pager.png) | ![Deck slides](design/preview/deck_slides_1.png) |

## Rebuild

```bash
pip install -r requirements.txt
python src/flynas_case.py     # computes everything, writes output/results.json
python build_workbook.py      # writes output/Flynas_IPO_Case.xlsx and output/cell_map.json
bash recalc.sh                # LibreOffice headless recalculation (caches formula values)
python build_tearsheet.py     # writes output/Flynas_IPO_Tearsheet.pdf and docs/img/tearsheet.png
python design/build_design.py # writes the web deck and design canvas under design/
python -m pytest -q
```

```
data/      ipo_terms.csv, financials.csv, peers.csv, day_one.csv, price_path.csv, asset_finance.csv
src/       flynas_case.py   (calculations and checks, as expressions over named tokens)
build_workbook.py           (Inputs, Calc, PricePath, AssetFinance, Checks; all formulas)
recalc.sh                   (LibreOffice headless recalculation)
build_tearsheet.py          (one-page PDF tearsheet and its PNG preview, from results.json)
tests/     test_flynas_case.py
output/    Flynas_IPO_Case.xlsx, Flynas_IPO_Tearsheet.pdf, results.json, cell_map.json
docs/img/  tearsheet.png
design/    build_design.py, slides/ (web deck), canvas/ (one-pager, dashboard concept), preview/
```

Amounts are SAR million unless stated; USD at the SAMA peg of 3.75. Data as of 29 November 2026.
