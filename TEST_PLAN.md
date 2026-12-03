# Website QA Testing — Test Plan

## System under test
**Crypto Market Tracker dashboard** — Praveen Saxena's live crypto dashboard
- URL: https://praveens0310.github.io/crypto-market-tracker/
- What it is: a single static page (HTML/CSS/JS) that fetches the top 20 crypto assets
  by market cap from the CoinGecko public API and renders summary cards, a daily
  summary, a 20-row data table, and a "big movers" alerts section. It also loads a
  GoatCounter analytics snippet.
- Source under test (same code as deployed): `crypto-market-tracker/docs/index.html`

## Scope
- In scope: page load, data fetching and rendering, summary cards, table contents
  and formatting, alerts logic, error handling when the API is unreachable,
  usability (readability, headings, attribution), responsiveness (desktop, tablet,
  mobile), and cross-browser behaviour (Chrome/Chromium + Firefox).
- Out of scope: the CoinGecko API itself, the GoatCounter service, the Python
  tracker (`tracker.py`/`app.py`), and fixing any defects found. Fixes are not
  part of this exercise; defects are reported, not repaired.

## Test approach
- Manual test design (test cases written first, in `TEST_CASES.md`), executed
  with Playwright driving real Chromium and Firefox browsers so the runs are
  reproducible. Each case records expected vs actual result and pass/fail.
- Data correctness is verified against the same CoinGecko endpoint the page
  calls, fetched independently during the run.
- The API-failure path is exercised by intercepting and aborting the CoinGecko
  request (route interception), not by breaking the network.
- A regression pass re-runs every failed case to confirm the failure reproduces.

## Test environments
| Browser | Engine | Viewports |
|---|---|---|
| Chromium (headless) | Blink | 1280×800 (desktop), 768×1024 (tablet), 390×844 (mobile) |
| Firefox (headless) | Gecko | 1280×800 (desktop), 390×844 (mobile) |

- Live site under test in every run. No test data is written to the site; the page
  is read-only from the tester's side.

## Entry / exit criteria
- Entry: live site returns HTTP 200; CoinGecko API reachable (except for the
  deliberately-blocked API-failure case).
- Exit: all planned cases executed in both browsers; every failure has a bug
  report; a regression pass has re-run all failures.

## Deliverables
- `TEST_PLAN.md` (this file), `TEST_CASES.md` (cases + results),
  `BUG_REPORTS.md` (structured defect reports), `evidence/` (screenshots),
  `run_tests.py` (the Playwright execution script), `SUMMARY.md`.

## Risks / notes
- CoinGecko's free API is rate-limited; a 429 during a run would make live-data
  cases fail for reasons outside the page's control. The run checks the API
  status code first and records it.
- Prices are live market data, so expected values are computed from the API
  response fetched at run time, not hard-coded.
- Code-review note (not a confirmed defect): `fmt()` formats prices with at most
  2 decimal places, so an asset priced below $0.005 would display as "$0.00".
  No top-20 asset was priced that low on the test date, so this could not be
  observed live and is recorded here as a risk only, not a bug.
