"""Score the Strategy v2 forward paper test (PREREG_2026-11-21_spx-rules-forward.md, Amendment 1). Local only.

Reads every CSV in exports/ (TWS Trade Log export or any IBKR trades CSV). Columns matched by name (case-insensitive):
date/time, symbol and/or description, buy/sell (or signed quantity), quantity, price; commission if present.
Times are taken as Brisbane time (EXPORT_TZ). Contracts are recognised from text like "N225M 19DEC25 50000 P",
"K200 14MAY26 1037.5 P" or "SPX 16JAN26 6965 C" / "SPXW  260116C06965000".
python -I score_paper.py [exports_dir]"""
import glob
import os
import re
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXPORT_TZ = "Australia/Brisbane"
USD_PER = {"USD": 1.0, "JPY": 0.0066, "KRW": 0.00070}      # update occasionally; used only to add markets together
DECIDE_AT = 60
MKT = {  # tz, multiplier, currency, entry window (minutes), latest exit (minute)
    "SPX": ("America/New_York", 100, "USD", (570, 945), 930),
    "N225M": ("Asia/Tokyo", 100, "JPY", (525, 915), 915),
    "K200": ("Asia/Seoul", 250000, "KRW", (540, 915), 915),
    "K200M": ("Asia/Seoul", 50000, "KRW", (540, 915), 915),
}
HERE = os.path.dirname(os.path.abspath(__file__))
EXP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "exports")


def pick(cols, *names):
    low = {c.lower().strip(): c for c in cols}
    for n in names:
        if n in low:
            return low[n]
    for n in names:
        for k, c in low.items():
            if n in k:
                return c
    return None


def market_and_expiry(text):
    t = text.upper()
    m = re.search(r"\b(K200M|K200|N225M|SPXW?)\b", t)
    if not m:
        return None, None
    mk = {"SPXW": "SPX"}.get(m.group(1), m.group(1))
    e = re.search(r"\b(\d{1,2}[A-Z]{3}\d{2})\b", t)
    if e:
        return mk, pd.to_datetime(e.group(1), format="%d%b%y").strftime("%Y-%m-%d")
    e = re.search(r"(\d{6})[CP]\d{8}", t.replace(" ", ""))
    return mk, (pd.to_datetime(e.group(1), format="%y%m%d").strftime("%Y-%m-%d") if e else None)


frames = []
for f in sorted(glob.glob(os.path.join(EXP, "*.csv"))):
    d = pd.read_csv(f)
    c_t = pick(d.columns, "date/time", "datetime", "trade date/time", "time", "date")
    c_s = pick(d.columns, "description", "financial instrument", "local symbol", "symbol")
    c_s2 = pick(d.columns, "symbol", "local symbol")
    c_a = pick(d.columns, "action", "side", "buy/sell")
    c_q = pick(d.columns, "quantity", "qty")
    c_p = pick(d.columns, "price", "t. price", "trade price")
    c_c = pick(d.columns, "commission", "comm/fee", "comm")
    if None in (c_t, c_s, c_q, c_p):
        print(f"skip {os.path.basename(f)}: columns found {list(d.columns)[:15]}"); continue
    text = d[c_s].astype(str) + " " + (d[c_s2].astype(str) if c_s2 and c_s2 != c_s else "")
    x = pd.DataFrame({"t": pd.to_datetime(d[c_t].astype(str).str.replace(",", ""), errors="coerce"), "text": text,
                      "qty": pd.to_numeric(d[c_q].astype(str).str.replace(",", ""), errors="coerce"),
                      "px": pd.to_numeric(d[c_p], errors="coerce"),
                      "comm": pd.to_numeric(d[c_c], errors="coerce").abs().fillna(0) if c_c else 0.0})
    if c_a:
        x["qty"] = x["qty"].abs() * d[c_a].astype(str).str.upper().str.startswith(("S", "SLD")).map({True: -1, False: 1})
    frames.append(x.dropna(subset=["t", "qty", "px"]))
if not frames:
    print(f"No usable CSV in {EXP}. Export the paper account's Trade Log from TWS into that folder and run again."); sys.exit(0)
F = pd.concat(frames).drop_duplicates().sort_values("t")
F["t"] = F["t"].dt.tz_localize(EXPORT_TZ)
mk = F["text"].map(market_and_expiry)
F["mkt"] = mk.map(lambda v: v[0]); F["exp"] = mk.map(lambda v: v[1])
F["contract"] = F["text"].str.strip()

trips, book = [], {}
for _, x in F.iterrows():
    lots = book.setdefault(x["contract"], [])
    if not lots or np.sign(lots[0]["q"]) == np.sign(x["qty"]):
        lots.append(dict(q=x["qty"], t=x["t"], px=x["px"], cpu=x["comm"] / abs(x["qty"]), adds=len(lots))); continue
    rem = abs(x["qty"])
    while rem > 0 and lots:
        lot = lots[0]; take = min(rem, abs(lot["q"])); side = np.sign(lot["q"])
        tz, mult, cur, _, _ = MKT.get(x["mkt"], ("UTC", 100, "USD", None, None))
        pnl_loc = side * (x["px"] - lot["px"]) * mult * take - lot["cpu"] * take - x["comm"] * take / abs(x["qty"])
        trips.append(dict(mkt=x["mkt"], contract=x["contract"], exp=x["exp"], side=side, qty=take, t_in=lot["t"], t_out=x["t"],
                          added=lot["adds"] > 0 or len(lots) > 1, pnl_usd=pnl_loc * USD_PER.get(cur, 1.0), cur=cur, pnl_local=pnl_loc))
        lot["q"] -= side * take; rem -= take
        if lot["q"] == 0:
            lots.pop(0)
T = pd.DataFrame(trips)
if T.empty:
    print("No closed round trips yet."); sys.exit(0)
T["day"] = (T["t_in"] - pd.Timedelta(hours=7)).dt.strftime("%Y-%m-%d")      # trading day 07:00-07:00 Brisbane
T["hold_min"] = (T["t_out"] - T["t_in"]).dt.total_seconds() / 60
T["breaks"] = ""
for i, y in T.iterrows():
    b = []
    if y.mkt not in MKT:
        b.append("not a v2 market")
    else:
        tz, mult, cur, (w0, w1), last = MKT[y.mkt]
        ti, to = y.t_in.tz_convert(tz), y.t_out.tz_convert(tz)
        mi, mo = ti.hour * 60 + ti.minute, to.hour * 60 + to.minute
        if not (w0 <= mi <= w1):
            b.append("entry outside the day session window")
        if to.date() != ti.date() or mo > last + 2:
            b.append("exit too late / overnight")
        if y.mkt == "SPX" and y.exp != ti.strftime("%Y-%m-%d"):
            b.append("SPX not 0 DTE")
    if y.side < 0:
        b.append("short")
    if y.qty != 1:
        b.append("size != 1")
    if y.hold_min > 61:
        b.append("held > 60 min")
    if y.added:
        b.append("added to position")
    T.at[i, "breaks"] = ";".join(b)
T = T.sort_values("t_in")
for day, g in T.groupby("day"):
    n, lost_at = 0, None
    for k, y in g.iterrows():
        n += 1
        extra = []
        if n > 2:
            extra.append("3rd+ trade of day")
        if lost_at is not None and y.t_in > lost_at:
            extra.append("trade after a loss")
        if extra:
            T.at[k, "breaks"] = ";".join([s for s in [T.at[k, "breaks"]] + extra if s])
        if y.pnl_usd < 0 and lost_at is None:
            lost_at = y.t_out
ok = T[T["breaks"] == ""]
print(f"Strategy v2 paper test: {len(T)} round trips, {len(ok)} follow the rules, {len(T) - len(ok)} break them")


def line(df, label):
    if df.empty:
        return
    dd = df.groupby("day")["pnl_usd"].sum(); rng = np.random.default_rng(1)
    p = np.mean(np.array([dd.values[rng.integers(0, len(dd), len(dd))].mean() for _ in range(5000)]) > 0) if len(dd) > 1 else float(dd.mean() > 0)
    w, l = df[df.pnl_usd > 0].pnl_usd, df[df.pnl_usd <= 0].pnl_usd
    print(f"  {label:22s} {len(df):3d} trades | total ${df.pnl_usd.sum():8,.0f} | per trade ${df.pnl_usd.mean():7,.1f} | win {100 * len(w) / len(df):3.0f}% | "
          f"avg win ${w.mean() if len(w) else 0:,.0f} / loss ${l.mean() if len(l) else 0:,.0f} | days {len(dd)} | P(mean>0) {p:.2f}")
    return p


p_all = line(ok, "rule-following, all")
for m in ("N225M", "K200", "K200M", "SPX"):
    line(ok[ok.mkt == m], f"  {m}")
print(f"  progress to the decision: {len(ok)}/{DECIDE_AT} rule-following trades")
if len(ok) >= DECIDE_AT:
    verdict = ok.pnl_usd.mean() > 0 and (p_all or 0) >= 0.90
    print("  DECISION:", "PASS -> candidate for small real size (owner's decision)" if verdict else "FAIL -> stop these rules")
off = T[T["breaks"] != ""]
if len(off):
    cnt = pd.Series([b for s in off["breaks"] for b in s.split(";") if b]).value_counts()
    print(f"  off-rule trades: total ${off.pnl_usd.sum():,.0f}; breaks: " + ", ".join(f"{k} x{v}" for k, v in cnt.items()))
T.to_csv(os.path.join(HERE, "paper_round_trips.csv"), index=False)
