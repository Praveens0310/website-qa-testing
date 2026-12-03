#!/usr/bin/env python3
"""Manual-test execution for the Crypto Market Tracker dashboard.

Drives real Chromium and Firefox with Playwright, executes the test cases
defined in TEST_CASES.md, compares live DOM values against the CoinGecko
API response fetched independently, and writes results to results.json
plus screenshots into evidence/.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request

from playwright.sync_api import sync_playwright

# Egress proxy: Chromium will not send pre-emptive Proxy-Authorization on
# CONNECT, so browsers go through a localhost CONNECT forwarder (see
# /tmp/local_proxy.py) that adds the auth upstream. Credentials are read
# from the environment by the forwarder, never stored here.
PROXY = {"server": "http://127.0.0.1:18080"}

URL = "https://praveens0310.github.io/crypto-market-tracker/"
API = ("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd"
       "&order=market_cap_desc&per_page=20&page=1&sparkline=false"
       "&price_change_percentage=24h")
OUT = os.path.dirname(os.path.abspath(__file__))
EVIDENCE = os.path.join(OUT, "evidence")
os.makedirs(EVIDENCE, exist_ok=True)

RESULTS = []  # dicts: id, browser, viewport, status, detail


def record(case, browser, viewport, status, detail=""):
    RESULTS.append({"id": case, "browser": browser,
                    "viewport": viewport, "status": status, "detail": detail})
    print(f"[{status}] {case} ({browser} {viewport}) {detail}")


def fetch_api():
    req = urllib.request.Request(API, headers={"User-Agent": "website-qa-testing/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, json.loads(r.read().decode())


def parse_money(text):
    return float(text.replace("$", "").replace(",", ""))


def main():
    api_status, _coins = fetch_api()
    print(f"CoinGecko API status at run start: {api_status} (expected values "
          "are taken from the exact payload each page load receives, so live "
          "price movement between loads cannot produce false failures)")

    with sync_playwright() as pw:
        for browser_name in ("chromium", "firefox"):
            try:
                browser = getattr(pw, browser_name).launch(proxy=PROXY)
            except Exception as e:
                print(f"!! could not launch {browser_name}: {e}")
                record("ENV", browser_name, "-", "BLOCKED", f"browser launch failed: {e}")
                continue
            for label, (w, h) in {"desktop": (1280, 800), "tablet": (768, 1024),
                                  "mobile": (390, 844)}.items():
                run_viewport(browser, browser_name, label, w, h)
            # API-failure path (desktop chromium/firefox, route interception)
            run_api_failure(browser, browser_name)
            browser.close()

    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(RESULTS, f, indent=2)
    passed = sum(1 for r in RESULTS if r["status"] == "PASS")
    failed = sum(1 for r in RESULTS if r["status"] == "FAIL")
    print(f"\nTOTAL: {len(RESULTS)} checks, {passed} pass, {failed} fail")


def run_viewport(browser, browser_name, label, w, h):
    ctx = browser.new_context(viewport={"width": w, "height": h},
                              ignore_https_errors=True)
    errors = []
    page = ctx.new_page()
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    # Capture the exact API payload this page load receives, so DOM values
    # are compared against the same data the page rendered (no drift).
    api_payload = None
    try:
        with page.expect_response(lambda r: "api.coingecko.com" in r.url,
                                  timeout=30000) as resp_info:
            resp = page.goto(URL, wait_until="domcontentloaded", timeout=30000)
        api_payload = resp_info.value.json()
    except Exception as e:
        resp = None
        print(f"!! no API response captured ({browser_name} {label}): {e}")
    if isinstance(api_payload, list) and len(api_payload) == 20:
        coins = api_payload
        by_sym = {c["symbol"].upper(): c for c in coins}
        total_mcap = sum(c["market_cap"] or 0 for c in coins)
        total_vol = sum(c["total_volume"] or 0 for c in coins)
        movers = [c for c in coins
                  if c["price_change_percentage_24h"] is not None
                  and abs(c["price_change_percentage_24h"]) >= 5]
        gainer = max(coins, key=lambda c: c["price_change_percentage_24h"] if c["price_change_percentage_24h"] is not None else -1e9)
        loser = min(coins, key=lambda c: c["price_change_percentage_24h"] if c["price_change_percentage_24h"] is not None else 1e9)
        high_turn = sum(1 for c in coins
                        if c["market_cap"] and c["total_volume"] / c["market_cap"] >= 0.10)
    else:
        coins, by_sym = [], {}
        total_mcap = total_vol = high_turn = 0
        movers, gainer, loser = [], None, None

    # TC-F01 page loads
    title = page.title()
    http_status = resp.status if resp is not None else 0
    record("TC-F01", browser_name, label,
           "PASS" if http_status == 200 and title.startswith("Crypto Market Tracker")
           else "FAIL", f"HTTP {http_status}, title={title!r}")

    # wait for data
    try:
        page.wait_for_selector("#rows tr", timeout=30000)
        page.wait_for_function(
            "document.getElementById('status').textContent.startsWith('Live data fetched')",
            timeout=30000)
        loaded = True
    except Exception as e:
        loaded = False
        record("TC-F02", browser_name, label, "FAIL", f"data never loaded: {e}")
    if loaded:
        status = page.inner_text("#status")
        record("TC-F02", browser_name, label, "PASS",
               f"status={status[:60]!r}")

    page.screenshot(path=os.path.join(EVIDENCE, f"{browser_name}-{label}.png"),
                    full_page=True)

    if not loaded:
        ctx.close()
        return

    # TC-F03 four cards
    cards = page.query_selector_all("#cards .card")
    record("TC-F03", browser_name, label,
           "PASS" if len(cards) == 4 else "FAIL", f"{len(cards)} cards")

    # TC-F04 / F05 / F06 / F07 card values
    card_texts = [c.inner_text() for c in cards]
    def card_val(prefix):
        for t in card_texts:
            if t.startswith(prefix):
                return t[len(prefix):].strip()
        return None
    try:
        mcap = parse_money(card_val("Tracked market cap"))
        record("TC-F04", browser_name, label,
               "PASS" if abs(mcap - total_mcap) < 1 else "FAIL",
               f"card=${mcap:,.0f} api=${total_mcap:,.0f}")
    except Exception as e:
        record("TC-F04", browser_name, label, "FAIL", str(e))
    try:
        vol = parse_money(card_val("24h trading volume"))
        record("TC-F05", browser_name, label,
               "PASS" if abs(vol - total_vol) < 1 else "FAIL",
               f"card=${vol:,.0f} api=${total_vol:,.0f}")
    except Exception as e:
        record("TC-F05", browser_name, label, "FAIL", str(e))
    try:
        mv = int(card_val("Big movers (≥5% / 24h)"))
        record("TC-F06", browser_name, label,
               "PASS" if mv == len(movers) else "FAIL",
               f"card={mv} api={len(movers)}")
    except Exception as e:
        record("TC-F06", browser_name, label, "FAIL", str(e))
    try:
        btc = parse_money(card_val("BTC price"))
        record("TC-F07", browser_name, label,
               "PASS" if abs(btc - by_sym["BTC"]["current_price"]) < 0.01 else "FAIL",
               f"card=${btc} api=${by_sym['BTC']['current_price']}")
    except Exception as e:
        record("TC-F07", browser_name, label, "FAIL", str(e))

    # TC-F08 20 rows; TC-F09 ranks in order
    rows = page.query_selector_all("#rows tr")
    record("TC-F08", browser_name, label,
           "PASS" if len(rows) == 20 else "FAIL", f"{len(rows)} rows")
    ranks = [r.query_selector_all("td")[0].inner_text() for r in rows]
    record("TC-F09", browser_name, label,
           "PASS" if ranks == [str(i) for i in range(1, 21)] else "FAIL",
           f"ranks={','.join(ranks[:5])}…")

    # TC-F10 / F11 / F12 spot checks BTC, ETH, DOGE
    def row_cells(sym):
        for r in rows:
            tds = r.query_selector_all("td")
            if tds[1].inner_text().strip().endswith(f"({sym})"):
                return tds
        return None
    ok10, ok11, ok12, det = True, True, True, []
    for sym in ("BTC", "ETH", "DOGE"):
        tds = row_cells(sym)
        c = by_sym[sym]
        if not tds:
            ok10 = ok11 = ok12 = False
            det.append(f"{sym}: row missing")
            continue
        price = parse_money(tds[2].inner_text())
        if abs(price - c["current_price"]) > 0.01:
            ok10 = False
            det.append(f"{sym} price {price} != {c['current_price']}")
        chg = float(tds[3].inner_text().replace("%", ""))
        if abs(chg - c["price_change_percentage_24h"]) > 0.01:
            ok11 = False
            det.append(f"{sym} change {chg} != {c['price_change_percentage_24h']}")
        liq = float(tds[6].inner_text())
        exp_liq = c["total_volume"] / c["market_cap"]
        if abs(liq - exp_liq) > 0.00005:
            ok12 = False
            det.append(f"{sym} liq {liq} != {exp_liq:.4f}")
    record("TC-F10", browser_name, label, "PASS" if ok10 else "FAIL", "; ".join(det) or "BTC/ETH/DOGE match")
    record("TC-F11", browser_name, label, "PASS" if ok11 else "FAIL", "; ".join(det) or "changes match")
    record("TC-F12", browser_name, label, "PASS" if ok12 else "FAIL", "; ".join(det) or "liquidity matches")

    # TC-F13 / F14 summary text
    summary = page.inner_text("#summary")
    pcts = [float(x) for x in re.findall(r"(-?\d+\.\d+)%", summary)]
    ok13 = (gainer["name"] in summary and loser["name"] in summary
            and len(pcts) >= 2
            and abs(pcts[0] - gainer["price_change_percentage_24h"]) < 0.01
            and abs(pcts[1] - loser["price_change_percentage_24h"]) < 0.01)
    record("TC-F13", browser_name, label, "PASS" if ok13 else "FAIL", summary[:120])
    m = re.search(r"High-turnover assets \(24h volume ≥10% of market cap\): (\d+)", summary)
    record("TC-F14", browser_name, label,
           "PASS" if m and int(m.group(1)) == high_turn else "FAIL",
           f"summary={m.group(1) if m else '?'} api={high_turn}")

    # TC-F15 alerts
    alerts = page.inner_text("#alerts")
    if movers:
        ok15 = all(c["name"] in alerts for c in movers)
        record("TC-F15", browser_name, label, "PASS" if ok15 else "FAIL",
               f"{len(movers)} movers, alerts={alerts[:100]!r}")
    else:
        ok15 = "No asset moved 5% or more" in alerts
        record("TC-F15", browser_name, label, "PASS" if ok15 else "FAIL", alerts[:100])

    # TC-F16 up/down classes
    up_ok, down_ok = False, False
    for r in rows:
        tds = r.query_selector_all("td")
        cls = tds[3].get_attribute("class") or ""
        val = float(tds[3].inner_text().replace("%", ""))
        if val > 0 and cls == "up":
            up_ok = True
        if val < 0 and cls == "down":
            down_ok = True
    record("TC-F16", browser_name, label,
           "PASS" if up_ok and down_ok else "FAIL",
           f"up-class seen={up_ok}, down-class seen={down_ok}")

    # TC-F18 thousands separators present
    record("TC-F18", browser_name, label,
           "PASS" if re.search(r"\$\d{1,3}(,\d{3})+", card_texts[0]) else "FAIL",
           card_texts[0][:60])

    # TC-F19 console errors (page's own code)
    own = [e for e in errors if "goatcounter" not in e.lower() and "gc.zgo.at" not in e]
    record("TC-F19", browser_name, label,
           "PASS" if not own else "FAIL", f"errors={own[:2]}")

    # TC-U01 headings
    h1 = page.query_selector_all("h1")
    h2 = [h.inner_text() for h in page.query_selector_all("h2")]
    record("TC-U01", browser_name, label,
           "PASS" if len(h1) == 1 and h2 == ["Daily summary", "Top 20 assets",
                                             "⚠️ Alerts — big 24h movers (≥ 5%)"]
           else "FAIL", f"h1={len(h1)}, h2={h2}")

    # TC-U02 attribution + disclaimer
    body_text = page.inner_text("body")
    record("TC-U02", browser_name, label,
           "PASS" if "CoinGecko public API" in body_text and "not investment advice" in body_text
           else "FAIL", "attribution/disclaimer check")

    # TC-U03 headers
    ths = [t.inner_text() for t in page.query_selector_all("thead th")]
    record("TC-U03", browser_name, label,
           "PASS" if ths == ["#", "Asset", "Price (USD)", "24h change",
                             "24h volume (USD)", "Market cap (USD)",
                             "Liquidity: 24h vol / mkt cap"] else "FAIL", str(ths))

    # TC-U04 contrast of body and muted text
    colors = page.evaluate("""() => {
      const cs = getComputedStyle(document.body);
      const m = getComputedStyle(document.querySelector('.muted'));
      return {body: cs.color, muted: m.color, bg: cs.backgroundColor};
    }""")
    record("TC-U04", browser_name, label,
           "PASS" if colors["body"] == "rgb(17, 17, 17)" and colors["muted"] == "rgb(85, 85, 85)"
           else "FAIL", str(colors))

    # TC-U05 no keyboard traps: no focusable interactive elements that do nothing
    focusables = page.evaluate(
        "() => [...document.querySelectorAll('a, button, input, select, textarea, [tabindex]')].length")
    record("TC-U05", browser_name, label,
           "PASS" if focusables == 0 else "FAIL",
           f"{focusables} focusable elements (page is read-only by design)")

    # TC-R01/R02/R05 horizontal overflow (checked at this viewport)
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    case = {"desktop": "TC-R01", "tablet": "TC-R05", "mobile": "TC-R02"}[label]
    record(case, browser_name, label,
           "PASS" if overflow <= 0 else "FAIL", f"overflow={overflow}px")

    # TC-R03 cards inside viewport on mobile
    if label == "mobile":
        card_boxes = page.evaluate("""() => {
          const vw = window.innerWidth;
          return [...document.querySelectorAll('#cards .card')].map(c => {
            const r = c.getBoundingClientRect(); return r.right <= vw && r.left >= 0; });
        }""")
        record("TC-R03", browser_name, label,
               "PASS" if all(card_boxes) else "FAIL", f"cards in viewport: {card_boxes}")
        # TC-R04 overlapping text: check headings don't overflow viewport
        over = page.evaluate("""() => {
          const vw = window.innerWidth;
          return [...document.querySelectorAll('h1, h2, p')].some(el => {
            const r = el.getBoundingClientRect(); return r.right > vw + 1 || r.left < -1; });
        }""")
        record("TC-R04", browser_name, label,
               "PASS" if not over else "FAIL", f"text overflows viewport: {over}")
        # TC-R06 table usability at mobile width
        tbl = page.evaluate("""() => {
          const t = document.querySelector('table').getBoundingClientRect();
          return {w: t.width, vw: window.innerWidth};
        }""")
        record("TC-R06", browser_name, label,
               "PASS" if tbl["w"] <= tbl["vw"] else "FAIL",
               f"table width={tbl['w']:.0f}px vs viewport={tbl['vw']}px")
    ctx.close()


def run_api_failure(browser, browser_name):
    """TC-F17: abort the CoinGecko request and check the error path."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 800},
                              ignore_https_errors=True)
    page = ctx.new_page()
    page.route("**/api.coingecko.com/**", lambda route: route.abort())
    page.goto(URL, wait_until="domcontentloaded", timeout=30000)
    try:
        page.wait_for_function(
            "document.getElementById('status').textContent.includes('Could not reach')",
            timeout=15000)
        status = page.inner_text("#status")
        rows = page.query_selector_all("#rows tr")
        ok = "Could not reach the CoinGecko API" in status and len(rows) == 0
        record("TC-F17", browser_name, "desktop", "PASS" if ok else "FAIL",
               f"status={status[:80]!r}, rows={len(rows)}")
    except Exception as e:
        record("TC-F17", browser_name, "desktop", "FAIL", f"error text never appeared: {e}")
    page.screenshot(path=os.path.join(EVIDENCE, f"{browser_name}-api-failure.png"))
    ctx.close()


if __name__ == "__main__":
    main()
