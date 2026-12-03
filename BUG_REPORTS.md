# Bug Reports — Crypto Market Tracker Dashboard

Tested: https://praveens0310.github.io/crypto-market-tracker/ on 2026-12-04.
Browsers: Chromium + Firefox. One defect found. No fixes were applied.

---

## BUG-001 — Table overflows the viewport on mobile; page scrolls horizontally

- **Severity:** Medium (usability — the core data table is not fully visible on phones)
- **Priority:** High for a mobile audience; the dashboard's main content is the table.
- **Status:** Open — reproduced, not fixed (fixing the site was out of scope).
- **Found in:** run 2 (2026-12-04) and confirmed in the regression pass the same day.
- **Failing cases:** TC-R02 (mobile: no horizontal overflow), TC-R06 (mobile: table stays usable)
- **Environments:** Chromium mobile 390×844 — FAIL; Firefox mobile 390×844 — FAIL.
  Desktop 1280×800 and tablet 768×1024 pass in both browsers.

### Steps to reproduce
1. Open https://praveens0310.github.io/crypto-market-tracker/ on a phone-sized viewport (390×844) in Chromium or Firefox.
2. Wait for the data to load.
3. Observe the "Top 20 assets" table and try to read the right-hand columns.

### Expected result
The page fits the viewport width (no horizontal scrollbar). All 7 table columns are
readable — either the table fits, or it scrolls inside its own container while the
rest of the page stays put.

### Actual result
- The table renders 718 px wide in a 390 px viewport.
- The page overflows horizontally by 344 px (`document.documentElement.scrollWidth`
  exceeds `window.innerWidth` by 344 px, identical in Chromium and Firefox).
- The "24h volume (USD)" column is already clipped at the right edge and the
  "Market cap (USD)" and "Liquidity" columns are off-screen; the whole page must
  be scrolled sideways to see them.
- The summary cards above the table wrap correctly and are unaffected.

### Evidence
- `evidence/chromium-mobile.png` and `evidence/firefox-mobile.png` (full-page screenshots, run 2)
- `evidence/chromium-mobile-regression.png` and `evidence/firefox-mobile-regression.png` (regression pass)

### Root cause (from reading the page source)
The table has `width: 100%` but no wrapping container with `overflow-x: auto`, and
its 7 columns have a minimum content width (~718 px) that exceeds a phone viewport.
There is no responsive treatment for the table at small widths.

### Suggested fix
Wrap the table in a `<div style="overflow-x: auto">` so it scrolls horizontally
within its own container, or reduce columns / font size under a `@media (max-width: 600px)`
query. Either is a small CSS-only change.

---

## Deliberately NOT reported
- **First-run data mismatches (run 1):** 8 data-correctness checks failed in the first
  execution because expected values came from an API fetch taken minutes before the
  page's own fetch, on a day BTC moved −12%. Re-run with expected values taken from
  the exact payload each page load received: all pass. Measurement artefact, not a
  defect — no bug filed.
- **Sub-$0.005 price formatting:** the page formats prices with at most 2 decimal
  places, so an asset under $0.005 would display as "$0.00". No top-20 asset was
  priced that low on the test date, so this was not observed live. Recorded as a
  risk in `TEST_PLAN.md`, not a bug.
