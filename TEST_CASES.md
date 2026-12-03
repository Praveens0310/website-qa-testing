# Test Cases — Crypto Market Tracker Dashboard

System under test: https://praveens0310.github.io/crypto-market-tracker/
Run date: 2026-12-04. Browsers: Chromium + Firefox. Viewports: 1280×800, 768×1024, 390×844.
Live-data cases compare the DOM against the CoinGecko response fetched at run time.

Severity key: **P** = pass, **F** = fail (has a bug report).

## Functionality

| ID | Title | Steps | Expected | Chromium desktop | Chromium mobile | Firefox desktop | Firefox mobile |
|---|---|---|---|---|---|---|---|
| TC-F01 | Page loads | Open the URL | HTTP 200; `<title>` is "Crypto Market Tracker — live prices, volume & liquidity" | | | | |
| TC-F02 | Loading status resolves | Open the URL, wait for fetch | Status text changes from "Loading…" to "Live data fetched <UTC date>" | | | | |
| TC-F03 | Four summary cards render | Open the URL, wait for fetch | Exactly 4 cards: Tracked market cap, 24h trading volume, Big movers (≥5% / 24h), BTC price — each with a value | | | | |
| TC-F04 | Tracked market cap is correct | Compare card value to sum of top-20 market caps from the API | Value equals the API sum, formatted with thousands separators | | | | |
| TC-F05 | 24h trading volume is correct | Compare card value to sum of top-20 volumes from the API | Value equals the API sum | | | | |
| TC-F06 | Big movers count is correct | Count API coins with \|24h change\| ≥ 5%; compare to card | Card count equals that count | | | | |
| TC-F07 | BTC price card is correct | Compare card value to BTC `current_price` from the API | Value equals BTC price, 2 dp | | | | |
| TC-F08 | Table has exactly 20 rows | Count `<tbody>` rows after load | 20 rows | | | | |
| TC-F09 | Ranks are 1–20 in order | Read the rank column top to bottom | 1, 2, …, 20 matching `market_cap_rank` | | | | |
| TC-F10 | Price/volume/market-cap values match the API | Spot-check BTC, ETH, DOGE rows against the API response | All three rows match to the displayed precision | | | | |
| TC-F11 | 24h change values match the API | Spot-check BTC, ETH, DOGE change values | Values match the API, shown with a trailing `%` | | | | |
| TC-F12 | Liquidity column is correct | Spot-check BTC, ETH, DOGE: liquidity = total_volume / market_cap, 4 dp | Values match the computed ratio | | | | |
| TC-F13 | Daily summary names the right gainer and loser | Compare summary text to the API's max/min 24h change coins | Top gainer and top loser named correctly with their % | | | | |
| TC-F14 | Daily summary high-turnover count is correct | Count API coins with liquidity ≥ 0.10; compare to summary | Count in the summary matches | | | | |
| TC-F15 | Alerts section matches movers | If any coin moved ≥ 5%, alerts list it; if none, text reads "No asset moved 5% or more in the last 24h." | Alerts content matches the API movers | | | | |
| TC-F16 | Gains green, losses red | Inspect the 24h-change cell class for a gainer and a loser | Gainer cell has class `up` (green), loser cell has class `down` (red) | | | | |
| TC-F17 | API unreachable shows an error | Block the CoinGecko request (route abort), reload | Status reads "Could not reach the CoinGecko API — please reload." and no stale data is shown | | | | |
| TC-F18 | Numbers use thousands separators | Inspect card and table numbers | e.g. market cap shown as "$3,123,456,789" style with commas, not "3123456789" | | | | |
| TC-F19 | No console errors on load | Load the page, collect console messages | No `console.error` entries from the page's own code | | | | |

## Usability

| ID | Title | Steps | Expected | Chromium desktop | Chromium mobile | Firefox desktop | Firefox mobile |
|---|---|---|---|---|---|---|---|
| TC-U01 | Heading structure is sane | Inspect heading order | One `h1` ("Crypto Market Tracker"), then `h2` sections (Daily summary, Top 20 assets, Alerts) in order | | | | |
| TC-U02 | Source and disclaimer are present | Read the footer text | States data comes from the CoinGecko public API and that prices are "not investment advice" | | | | |
| TC-U03 | Table headers describe the columns | Read the `<thead>` | Headers: #, Asset, Price (USD), 24h change, 24h volume (USD), Market cap (USD), Liquidity: 24h vol / mkt cap | | | | |
| TC-U04 | Text contrast is readable | Check computed colours of body text (`.muted` #555 on white) and table text | Body text #111 on white; muted #555 on white — both pass WCAG AA for normal text | | | | |
| TC-U05 | Page has no keyboard traps | Tab through the page | No interactive elements exist, so focus never gets trapped; nothing is focusable that does nothing | | | | |

## Responsiveness

| ID | Title | Steps | Expected | Chromium desktop | Chromium mobile | Firefox desktop | Firefox mobile |
|---|---|---|---|---|---|---|---|
| TC-R01 | Desktop 1280×800: no horizontal overflow | Measure `document.documentElement.scrollWidth` vs `window.innerWidth` | scrollWidth ≤ innerWidth (no horizontal scrollbar) | | | | |
| TC-R02 | Mobile 390×844: no horizontal overflow | Same measurement at 390px | scrollWidth ≤ innerWidth | | | | |
| TC-R03 | Mobile: summary cards stay in the viewport | Inspect the `.cards` row at 390px | Cards wrap into a column/grid within the viewport; none are cut off | | | | |
| TC-R04 | Mobile: text does not overlap or clip | Visual check of headings, summary and alerts at 390px | No overlapping or clipped text | | | | |
| TC-R05 | Tablet 768×1024: no horizontal overflow | Same measurement at 768px | scrollWidth ≤ innerWidth | | | | |
| TC-R06 | Mobile: table stays usable | Inspect the table at 390px | All 7 columns remain readable without breaking the page layout (either fits or scrolls inside its own container) | | | | |

## Results summary (filled after execution)
- Total cases: 30 (19 functional + 5 usability + 6 responsive) × runs across 2 browsers.
- Pass / fail counts and bug IDs are summarised in `SUMMARY.md`.

## Results — run 2 (2026-12-04, live site, corrected methodology)

Per-case verdicts. Columns: Chromium desktop / tablet / mobile, Firefox desktop / tablet / mobile.
P = pass, **F** = fail, – = case does not apply at that viewport.

| Case | Chr desk | Chr tab | Chr mob | FF desk | FF tab | FF mob |
|---|---|---|---|---|---|---|
| TC-F01 | P | P | P | P | P | P |
| TC-F02 | P | P | P | P | P | P |
| TC-F03 | P | P | P | P | P | P |
| TC-F04 | P | P | P | P | P | P |
| TC-F05 | P | P | P | P | P | P |
| TC-F06 | P | P | P | P | P | P |
| TC-F07 | P | P | P | P | P | P |
| TC-F08 | P | P | P | P | P | P |
| TC-F09 | P | P | P | P | P | P |
| TC-F10 | P | P | P | P | P | P |
| TC-F11 | P | P | P | P | P | P |
| TC-F12 | P | P | P | P | P | P |
| TC-F13 | P | P | P | P | P | P |
| TC-F14 | P | P | P | P | P | P |
| TC-F15 | P | P | P | P | P | P |
| TC-F16 | P | P | P | P | P | P |
| TC-F17 | P | – | – | P | – | – |
| TC-F18 | P | P | P | P | P | P |
| TC-F19 | P | P | P | P | P | P |
| TC-U01 | P | P | P | P | P | P |
| TC-U02 | P | P | P | P | P | P |
| TC-U03 | P | P | P | P | P | P |
| TC-U04 | P | P | P | P | P | P |
| TC-U05 | P | P | P | P | P | P |
| TC-R01 | P | – | – | P | – | – |
| TC-R02 | – | – | **F** | – | – | **F** |
| TC-R03 | – | – | P | – | – | P |
| TC-R04 | – | – | P | – | – | P |
| TC-R05 | – | P | – | – | P | – |
| TC-R06 | – | – | **F** | – | – | **F** |

**Totals: 152 checks, 148 pass, 4 fail (97.4% pass rate).** The 4 failures are two cases (TC-R02, TC-R06) failing at the mobile viewport in both browsers — one underlying defect, BUG-001. All other cases pass in every run.

**Note on run 1:** the first execution compared DOM values against an independently fetched API response taken minutes earlier. On a fast-moving market day (BTC −12%), prices had moved between the two fetches and 8 data-correctness checks failed. Those were re-run with the methodology corrected — expected values are now taken from the exact API payload each page load received — and all of them pass. The run-1 failures were measurement artefacts, not page defects, so no bug reports were filed for them.
