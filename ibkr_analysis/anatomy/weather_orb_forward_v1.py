"""Forward check of the overnight resting-bid book (PREREG_2026-12-08_weather-overnight-resting-bid_v1.md, "next"): a35's paper
overnight decisions 15 Nov - 7 Dec, priced on the recorder's real books and filled only by REAL trades (Polymarket data-api)
strictly through the bid. Approximations (stated): only the buckets a35 actually bought are tried (a resting bid could also be
placed where the ask was too high); the bid is the bot's calculate_maker_price on the recorder book at the decision minute; it
rests 45 min (the replay's median rest to the next report); fill size = stake / bid capped by the size of qualifying prints;
graded with Polymarket's own results (official_results_20261208.csv; unresolved = lost). VPS, weatherbot venv, read-only."""
import glob, gzip, json, re, sys, time
import pandas as pd, requests

OFF = {"EGLC": 0, "KATL": -5, "KLGA": -5, "KMIA": -5, "KAUS": -6, "KDAL": -6, "KHOU": -6, "KORD": -6, "WSSS": 8}
CITY = {"london": "EGLC", "atlanta": "KATL", "new-york": "KLGA", "nyc": "KLGA", "miami": "KMIA", "austin": "KAUS", "dallas": "KDAL",
        "houston": "KHOU", "chicago": "KORD", "singapore": "WSSS"}
D = "/home/weatherbot/recorders/books"
norm = lambda s: re.sub(r"\s+", "", str(s)).lower()

P = pd.read_csv("/tmp/orbf/a35_trades.csv"); P["created_at"] = pd.to_datetime(P.created_at)
P = P[P.station_id.isin(OFF)].copy()
P["local"] = [t + pd.Timedelta(hours=OFF[s]) for t, s in zip(P.created_at, P.station_id)]
P = P[(P.local.dt.strftime("%Y-%m-%d") == pd.to_datetime(P.target_date).dt.strftime("%Y-%m-%d")) & (P.local.dt.hour < 9)]
print("a35 overnight trades (local < 09:00, our 9 cities):", len(P), file=sys.stderr)

tok = {}
for f in sorted(glob.glob(f"{D}/markets_*.jsonl.gz")):
    for ln in gzip.open(f, "rt"):
        for k, v in (json.loads(ln).get("markets") or {}).items():
            m = re.search(r"highest-temperature-in-(.+)-on-([a-z]+)-(\d+)-(\d{4})", v.get("slug", ""))
            if not m: continue
            st = next((s for c, s in CITY.items() if m.group(1).startswith(c)), None)
            if st: tok[(st, pd.Timestamp(f"{m.group(2)} {m.group(3)} {m.group(4)}").strftime("%Y-%m-%d"), norm(v.get("label")))] = (k, v.get("condition_id"))
OR = pd.read_csv("/tmp/official_results_20261208.csv"); OR["target_date"] = OR.target_date.astype(str)
won_lab = {(r.station_id, r.target_date): norm(r.winning_label) for r in OR.itertuples() if r.status == "resolved"}

need = {}
for r in P.itertuples():
    k = tok.get((r.station_id, str(r.target_date)[:10], norm(r.bucket_label)))
    if k: need.setdefault(k[0], []).append(r.created_at.strftime("%Y-%m-%dT%H:%M"))
book = {}
for f in sorted(glob.glob(f"{D}/books_*.jsonl.gz")):
    if f[-17:-9] < "20261114": continue
    for ln in gzip.open(f, "rt"):
        i = ln.find('"tok":"') + 7; k = ln[i: ln.find('"', i)]
        if k in need and ln[6:22] in need[k]:
            r = json.loads(ln); book[(k, r["t"][:16])] = (r.get("bb"), r.get("ba"))
print("books found:", len(book), file=sys.stderr)

trades_cache = {}
def prints(cond):
    if cond in trades_cache: return trades_cache[cond]
    out, cur = [], None                      # data-api v2 (v1 was retired), paged by cursor; a failure stops the run
    for _ in range(20):
        prm = {"conditionId": cond, "limit": 500}
        if cur: prm["cursor"] = cur
        resp = requests.get("https://data-api.polymarket.com/v2/trades", params=prm, timeout=30)
        if resp.status_code != 200: raise RuntimeError(f"trades API {resp.status_code}: {resp.text[:120]}")
        d = resp.json(); time.sleep(0.3)
        out += [dict(asset=x["token_id"], price=x["price"], size=x["size"], timestamp=x["timestamp"], side=x.get("side")) for x in d["data"]]
        pg = d.get("pagination") or {}
        if not pg.get("has_more") or not pg.get("next_cursor"): break
        cur = pg["next_cursor"]
    trades_cache[cond] = out; return out

rows = []
for r in P.itertuples():
    td = str(r.target_date)[:10]; k = tok.get((r.station_id, td, norm(r.bucket_label)))
    if not k: rows.append(dict(station=r.station_id, date=td, note="no token")); continue
    bb, ba = book.get((k[0], r.created_at.strftime("%Y-%m-%dT%H:%M")), (None, None))
    if bb is not None and ba is not None: bid = round(ba - 0.01, 3) if ba - bb > 0.02 else round(bb, 3)
    elif ba is not None: bid = round(ba - 0.01, 3)
    else: rows.append(dict(station=r.station_id, date=td, note="no book")); continue
    t0 = r.created_at.tz_localize("UTC").timestamp(); t1 = t0 + 45 * 60
    q = [p for p in prints(k[1]) if p.get("asset") == k[0] and t0 <= float(p.get("timestamp", 0)) <= t1 and float(p.get("price", 1)) < bid]
    sh = min(float(r.stake_usdc) / bid, sum(float(p.get("size", 0)) for p in q)) if bid > 0 else 0.0
    paid = won_lab.get((r.station_id, td)) == norm(r.bucket_label)
    taker = (float(r.shares) - float(r.stake_usdc)) if paid else -float(r.stake_usdc)
    rows.append(dict(station=r.station_id, date=td, bucket=r.bucket_label, ask=float(r.ask_price), bid=bid, prints=len(q), shares=sh, cost=sh * bid,
                     paid=paid, maker_pnl=sh * paid - sh * bid, taker_pnl=taker, note="ok"))
R = pd.DataFrame(rows); R.to_csv("/tmp/orbf/orb_forward_rows.csv", index=False)
ok = R[R.note == "ok"]; f = ok[ok.shares > 0]
print(R.note.value_counts().to_dict())
print(f"overnight a35 trades priced: {len(ok)}; taker (as traded): won {ok.paid.mean():.0%}, P&L {ok.taker_pnl.sum():+.2f}")
print(f"resting bid: filled {len(f)} of {len(ok)} ({len(f) / max(len(ok), 1):.0%}), full fills {(f.cost >= 0.99 * 0).sum()}, won {f.paid.mean() if len(f) else float('nan'):.0%}, "
      f"staked {f.cost.sum():.2f}, P&L {f.maker_pnl.sum():+.2f} ({f.maker_pnl.sum() / max(f.cost.sum(), 1e-9):+.0%}); taker P&L on the same trades {f.taker_pnl.sum():+.2f}")
print(f"unfilled bids: {len(ok) - len(f)} trades whose taker P&L was {ok[ok.shares == 0].taker_pnl.sum():+.2f}")
