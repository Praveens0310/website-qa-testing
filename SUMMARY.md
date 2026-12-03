# Test Summary — Crypto Market Tracker Dashboard

**Date:** 2026-12-04
**Site:** https://praveens0310.github.io/crypto-market-tracker/
**Tester:** Praveen Saxena (manual testing project)

## Coverage
| Area | Cases | Runs |
|---|---|---|
| Functionality (load, cards, table values, summary, alerts, error path, formatting, console) | TC-F01 – TC-F19 (19) | Chromium + Firefox × desktop/tablet/mobile |
| Usability (headings, attribution, headers, contrast, keyboard) | TC-U01 – TC-U05 (5) | Chromium + Firefox × desktop/tablet/mobile |
| Responsiveness (overflow, cards, text, table at 3 widths) | TC-R01 – TC-R06 (6) | Chromium + Firefox × desktop/tablet/mobile |
| **Total** | **30 cases** | **152 checks** |

## Result
- **148 / 152 checks pass (97.4%).**
- **4 failures = 1 defect (BUG-001):** mobile horizontal overflow — the data table
  is 718 px wide in a 390 px viewport (344 px overflow), so the Market cap and
  Liquidity columns are off-screen. Reproduced in both Chromium and Firefox, and
  confirmed again in the regression pass. Desktop and tablet are clean.
- **Passing highlights:** every rendered value matches the CoinGecko API exactly
  (market-cap and volume totals, BTC price, all spot-checked rows, gainer/loser,
  high-turnover count, alerts); the API-unreachable error message works in both
  browsers; zero console errors; headings/attribution/contrast all correct.

## Environment notes
- Browsers: Playwright Chromium + Firefox (headless), viewports 1280×800 / 768×1024 / 390×844.
- The test VM reaches the internet through an authenticated egress proxy. Firefox
  works through it directly; Chromium does not send pre-emptive proxy auth on
  CONNECT, so the runs route Chromium (and Firefox, for uniformity) through a
  localhost CONNECT forwarder that adds the auth upstream. The forwarder reads
  credentials from the environment at runtime and is not part of this repo.
- CoinGecko API returned HTTP 200 throughout both runs. No rate limiting hit.
- Live-data methodology: expected values come from the exact API payload each page
  load received. A first run that compared against a separately fetched response
  produced 8 false failures on a volatile market day (BTC −12%); those were
  re-run with the corrected method and all pass.

## Open items
- BUG-001 (mobile table overflow) — open, fix suggested in `BUG_REPORTS.md`.
- Risk noted, not a defect: prices format to max 2 decimals, so a sub-$0.005 asset
  would display as "$0.00". Not observable on the test date (no top-20 asset that cheap).
