"""Weather paper books graded with Polymarket's own results (owner 8 Dec "Try all", review item 1). READ-ONLY on the bot:
works on /tmp/wbread/snap.duckdb (built by wb_snap.py from one short read-only connection) and fetches results with the bot's own
fetch_event / parse_event_result (no DB write). Also scans the METAR reports for garbled ones (body temperature vs the T-group, and
lone jumps of 5 C or more) and lists those that set a day's high. VPS, from /root/weatherbot, .venv python, nice."""
import os, re, sys
os.environ["DUCKDB_PATH"] = "/tmp/wbread/snap.duckdb"
sys.path.insert(0, "/root/weatherbot")
from datetime import date, timedelta
import duckdb, pandas as pd
from src.books.paper_book import MAIN_BOOK, V2_BOOK, VARIANTS, book_tables_exist
from src.data.polymarket_results import POLYMARKET_CITY_SLUGS, fetch_event, parse_event_result
from src.execution.paper_trader import settle_and_summarize_portfolio

books = [MAIN_BOOK, V2_BOOK, *VARIANTS.values()]
frames = {}
for b in books:
    try: df, _ = settle_and_summarize_portfolio(reset=False, core_only=False, book=b)
    except Exception as e: print(b.name, "unreadable", type(e).__name__); continue
    if df is not None and not df.empty: frames[b.name] = df.reset_index(drop=True)
keys = sorted({(r.station_id, pd.Timestamp(r.target_date).date()) for df in frames.values() for r in df.itertuples()})
print("station-days to fetch:", len(keys), file=sys.stderr)
res = {}
for sid, d in keys:
    if sid not in POLYMARKET_CITY_SLUGS: res[(sid, d)] = {"status": "no_slug"}; continue
    try:
        ev = fetch_event(sid, d); res[(sid, d)] = parse_event_result(ev) if ev else {"status": "not_found"}
    except Exception as e: res[(sid, d)] = {"status": f"error {type(e).__name__}"}
pd.DataFrame([dict(station_id=k[0], target_date=k[1], **{c: v.get(c) for c in ("status", "winning_label", "winning_lower", "winning_upper")})
              for k, v in res.items()]).to_csv("/tmp/wbread/official_results.csv", index=False)
norm = lambda s: re.sub(r"\s+", "", str(s)).replace("º", "°").lower()

out, dis = [], []
for nm, df in frames.items():
    s = df[df.status.astype(str).str.startswith(("WON", "LOST", "EXITED"))].copy()
    bot = s.pnl_usdc.astype(float).sum(); off = 0.0; n_open = n_dis = 0
    for r in s.itertuples():
        pnl = float(r.pnl_usdc)
        if str(r.status).startswith(("WON", "LOST")):
            o = res.get((r.station_id, pd.Timestamp(r.target_date).date()), {})
            if o.get("status") == "resolved":
                w = norm(o.get("winning_label")) == norm(r.bucket)
                pnl = round(float(r.shares) - float(r.stake_usdc), 2) if w else -round(float(r.stake_usdc), 2)
                if w != str(r.status).startswith("WON"):
                    n_dis += 1; dis.append(dict(book=nm, station=r.station_id, date=str(r.target_date)[:10], bucket=r.bucket, bot=r.status, paid=o.get("winning_label"), bot_pnl=float(r.pnl_usdc), official_pnl=pnl))
            else:
                n_open += 1
                if str(r.status).startswith("WON"): pnl = -round(float(r.stake_usdc), 2)   # unresolved: a bot "win" is not counted until Polymarket pays
        off += pnl
    out.append(dict(book=nm, settled=len(s), bot_graded=round(bot, 2), official=round(off, 2), disagree=n_dis, unresolved=n_open))
print(pd.DataFrame(out).to_string(index=False))
D = pd.DataFrame(dis)
print("\ndisagreements (unique station-day-bucket):"); print(D.drop_duplicates(["station", "date", "bucket"]).drop(columns="book").to_string(index=False) if len(D) else "none")

# METAR scan
c = duckdb.connect("/tmp/wbread/snap.duckdb", read_only=True)
M = c.execute("select station_id, obs_time_utc, local_date, temp_c, raw_metar from metar_observations where obs_time_utc >= timestamp '2026-11-01' order by station_id, obs_time_utc").df()
T = c.execute("select station_id, local_date, tmax_exact, unit from daily_station_truth where local_date >= date '2026-11-01'").df(); c.close()
def body(x):
    m = re.search(r" (M?\d\d)/(M?\d\d)? ", str(x)); return None if not m else (-1 if m.group(1)[0] == "M" else 1) * int(m.group(1).lstrip("M"))
def tgrp(x):
    m = re.search(r" T([01])(\d{3})([01])(\d{3})", str(x)); return None if not m else (-1 if m.group(1) == "1" else 1) * int(m.group(2)) / 10
M["body"] = M.raw_metar.map(body); M["tg"] = M.raw_metar.map(tgrp)
M["prev"] = M.groupby("station_id").temp_c.shift(1); M["next"] = M.groupby("station_id").temp_c.shift(-1)
bad = M[((M.body.notna() & M.tg.notna() & ((M.body - M.tg).abs() >= 1.5)) |
         ((M.temp_c - M.prev) >= 5) & ((M.temp_c - M.next) >= 5))].copy()
bad["local_date"] = pd.to_datetime(bad.local_date).dt.date.astype(str); T["local_date"] = pd.to_datetime(T.local_date).dt.date.astype(str)
bad = bad.merge(T, on=["station_id", "local_date"], how="left")
bad["sets_high"] = [abs((t * 9 / 5 + 32 if u == "F" else t) - x) < 0.6 if pd.notna(x) else False for t, u, x in zip(bad.temp_c, bad.unit, bad.tmax_exact)]
print(f"\nMETAR reports since 1 Nov: {len(M)}; garbled or lone jumps: {len(bad)}; of those setting the day's high: {int(bad.sets_high.sum())}")
print(bad[["station_id", "obs_time_utc", "temp_c", "body", "tg", "prev", "next", "sets_high"]].to_string(index=False))
