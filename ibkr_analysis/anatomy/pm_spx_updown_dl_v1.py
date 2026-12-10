"""Download Polymarket 'S&P 500 Up or Down' daily markets (series 10383) of 15 Oct - 19 Nov 2025 and their taker trades.
PREREG_2026-12-09_polymarket-spx-daily-updown-screen_v1.md. Public endpoints only, no key. Writes pm_spx_updown_trades_v1.json."""
import json
import time
import urllib.parse
import urllib.request

H = {"User-Agent": "Mozilla/5.0"}
LAST_END = "2025-11-19"   # kept-back guard: nothing from 20 Nov 2025 on


def get(url, params=None):
    if params: url += "?" + urllib.parse.urlencode(params)
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r: return json.load(r)
        except Exception:  # noqa: BLE001
            if k == 5: raise
            time.sleep(2 + 2 * k)


ev, off = [], 0
while True:
    d = get("https://gamma-api.polymarket.com/events", {"series_id": 10383, "limit": 50, "offset": off})
    ev += d; off += 50
    if len(d) < 50: break
ev = sorted({e["slug"]: e for e in ev}.values(), key=lambda e: e.get("endDate") or "")
ev = [e for e in ev if (e.get("endDate") or "")[:10] <= LAST_END]
out = {}
for e in ev:
    m = e["markets"][0]
    px = json.loads(m.get("outcomePrices") or "[]"); outc = json.loads(m.get("outcomes") or "[]")
    assert outc == ["Up", "Down"], (e["slug"], outc)
    up = 1 if px[:1] == ["1"] else 0 if px[:1] == ["0"] else None
    rows, cursor = [], None
    for _ in range(60):
        p = {"condition": m["conditionId"], "limit": 1000}
        if cursor: p["cursor"] = cursor
        j = get("https://data-api.polymarket.com/v2/trades", p) or {}
        dd = j.get("data") or []
        rows += [[int(t["timestamp"]), t["side"], int(t["outcome_index"]), float(t["price"]), float(t["size"])] for t in dd]
        cursor = (j.get("pagination") or {}).get("next_cursor")
        if len(dd) < 1000 or not cursor: break
    out[e["slug"]] = {"end": e["endDate"][:10], "up": up, "vol": float(e.get("volume") or 0), "trades": sorted(rows)}
    print(e["slug"], "up" if up == 1 else "down" if up == 0 else "?", len(rows), "trades", flush=True)
    time.sleep(0.2)
json.dump(out, open("pm_spx_updown_trades_v1.json", "w"))
print("markets", len(out), "trades", sum(len(v["trades"]) for v in out.values()))
