#!/usr/bin/env python3
"""Regression pass: re-run the two failed cases (TC-R02, TC-R06) to confirm
the mobile-overflow defect reproduces. No fixes were applied to the site,
so a reproduced failure is the expected outcome."""
import os
from playwright.sync_api import sync_playwright

URL = "https://praveens0310.github.io/crypto-market-tracker/"
PROXY = {"server": "http://127.0.0.1:18080"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidence")

with sync_playwright() as pw:
    for name in ("chromium", "firefox"):
        b = getattr(pw, name).launch(proxy=PROXY)
        pg = b.new_page(viewport={"width": 390, "height": 844}, ignore_https_errors=True)
        pg.goto(URL, wait_until="domcontentloaded", timeout=30000)
        pg.wait_for_selector("#rows tr", timeout=30000)
        overflow = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        tbl = pg.evaluate("document.querySelector('table').getBoundingClientRect().width")
        print(f"REGRESSION {name} mobile: TC-R02 overflow={overflow}px -> "
              f"{'FAIL (reproduced)' if overflow > 0 else 'PASS'}; "
              f"TC-R06 table={tbl:.0f}px vs 390px -> "
              f"{'FAIL (reproduced)' if tbl > 390 else 'PASS'}")
        pg.screenshot(path=os.path.join(OUT, f"{name}-mobile-regression.png"))
        b.close()
