# Website QA Testing — Crypto Market Tracker Dashboard

Manual web-testing project: a full test plan, 30 test cases, and a real
cross-browser execution against Praveen Saxena's live Crypto Market Tracker
dashboard (https://praveens0310.github.io/crypto-market-tracker/).

## What was tested
A single static page that fetches the top 20 crypto assets from the CoinGecko
public API and renders summary cards, a daily summary, a 20-row data table, and
a big-movers alerts section.

## How it was tested
- Test cases were written first (`TEST_CASES.md`), then executed with Playwright
  driving **real Chromium and Firefox** browsers — desktop 1280×800, tablet
  768×1024, mobile 390×844.
- Data-correctness checks compare the rendered DOM against the **exact API
  payload each page load received** (captured in the browser), so live price
  movement between loads cannot produce false failures.
- The API-failure path was exercised by intercepting and aborting the CoinGecko
  request. Every failure was re-run in a dedicated regression pass.
- No fixes were applied to the site; defects are reported, not repaired.

## Results (2026-12-04)
- **30 test cases, 152 checks, 148 pass, 4 fail — 97.4% pass rate.**
- **1 defect found (BUG-001):** on phone-sized viewports (390 px) the 7-column
  data table renders 718 px wide, so the page overflows horizontally by 344 px
  and the Market cap / Liquidity columns sit off-screen. Reproduced in both
  Chromium and Firefox; desktop and tablet are unaffected. Details + screenshots
  in `BUG_REPORTS.md` and `evidence/`.
- Everything else passes in every run: all data values match the API exactly
  (cards, table, summary, alerts), the API-failure error path works, and there
  are no console errors.

## Files
| File | Contents |
|---|---|
| `TEST_PLAN.md` | Scope, approach, environments, entry/exit criteria |
| `TEST_CASES.md` | 30 test cases with steps, expected results, and per-run verdicts |
| `BUG_REPORTS.md` | Structured defect reports (1 open defect) |
| `SUMMARY.md` | Coverage, pass rate, environment notes |
| `run_tests.py` | Playwright execution script (re-runnable) |
| `regression.py` | Regression pass for the failed cases |
| `results.json` | Machine-readable results of the final run |
| `evidence/` | Screenshots from every run (desktop/tablet/mobile, both browsers, API-failure, regression) |

## Re-running
```bash
python3 -m venv .venv && .venv/bin/pip install playwright
.venv/bin/python -m playwright install chromium firefox
.venv/bin/python run_tests.py        # full suite
.venv/bin/python regression.py       # failed cases only
```
Note: the VM used for the runs reaches the internet through an egress proxy that
Chromium cannot authenticate to directly; the run scripts route browsers through
a localhost CONNECT forwarder (`/tmp/local_proxy.py` on the test machine). On a
normal network, remove the `proxy=PROXY` arguments from the scripts.
