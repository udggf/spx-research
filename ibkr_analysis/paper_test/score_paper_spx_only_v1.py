"""Score the SPX 0DTE forward paper test (PREREG_2026-11-21_spx-rules-forward.md).

Reads every CSV in exports/ (TWS Trade Log export or any IBKR trades CSV). Columns are matched by name, case-insensitive;
it needs: a date/time, a symbol (or local symbol), buy/sell (or signed quantity), quantity, price; commission is used
when present. Times are assumed to be in the export's time zone: set EXPORT_TZ below if TWS is not on Brisbane time.
python -I score_paper.py [exports_dir]"""
import glob
import os
import re
import sys

import numpy as np
import pandas as pd

EXPORT_TZ = "Australia/Brisbane"
HERE = os.path.dirname(os.path.abspath(__file__))
EXP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "exports")
DECIDE_AT = 60


def pick(cols, *names):
    low = {c.lower().strip(): c for c in cols}
    for n in names:
        for k, c in low.items():
            if k == n or k.replace(" ", "").replace("/", "") == n.replace(" ", "").replace("/", ""):
                return c
    for n in names:
        for k, c in low.items():
            if n in k:
                return c
    return None


frames = []
for f in sorted(glob.glob(os.path.join(EXP, "*.csv"))):
    try:
        d = pd.read_csv(f)
    except Exception:            # IBKR statement-style files: find the trades header line
        d = pd.read_csv(f, skiprows=lambda i: False, engine="python", on_bad_lines="skip")
    c_t = pick(d.columns, "date/time", "datetime", "time", "trade date/time", "date")
    c_s = pick(d.columns, "local symbol", "localsymbol", "symbol", "description", "financial instrument")
    c_a = pick(d.columns, "action", "side", "buy/sell")
    c_q = pick(d.columns, "quantity", "qty", "shares")
    c_p = pick(d.columns, "price", "t. price", "trade price", "tradeprice")
    c_c = pick(d.columns, "commission", "comm/fee", "ibcommission", "comm")
    if None in (c_t, c_s, c_q, c_p):
        print(f"skip {os.path.basename(f)}: columns found {list(d.columns)[:15]}")
        continue
    x = pd.DataFrame({"t": pd.to_datetime(d[c_t].astype(str).str.replace(",", ""), errors="coerce"),
                      "sym": d[c_s].astype(str), "qty": pd.to_numeric(d[c_q].astype(str).str.replace(",", ""), errors="coerce"),
                      "px": pd.to_numeric(d[c_p], errors="coerce"),
                      "comm": pd.to_numeric(d[c_c], errors="coerce").abs() if c_c else 0.0})
    if c_a:
        sgn = d[c_a].astype(str).str.upper().str.startswith(("S", "SLD")).map({True: -1, False: 1})
        x["qty"] = x["qty"].abs() * sgn
    frames.append(x.dropna(subset=["t", "qty", "px"]))
if not frames:
    print(f"No usable CSV in {EXP}. Export the paper account's Trade Log from TWS into that folder and run again.")
    sys.exit(0)
F = pd.concat(frames).drop_duplicates().sort_values("t")
F["t"] = F["t"].dt.tz_localize(EXPORT_TZ).dt.tz_convert("America/New_York")
F = F[F["sym"].str.contains("SPX", case=False)]

# FIFO round trips per contract
trips, book = [], {}
for _, x in F.iterrows():
    q = x["qty"]; lots = book.setdefault(x["sym"], [])
    if not lots or np.sign(lots[0][0]) == np.sign(q):
        lots.append([q, x["t"], x["px"], x["comm"] / abs(q)]); continue
    rem = abs(q)
    while rem > 0 and lots:
        lot = lots[0]; take = min(rem, abs(lot[0])); side = np.sign(lot[0])
        trips.append(dict(sym=x["sym"], side=side, qty=take, t_in=lot[1], t_out=x["t"], px_in=lot[2], px_out=x["px"],
                          pnl=side * (x["px"] - lot[2]) * 100 * take - lot[3] * take - x["comm"] * take / abs(q)))
        lot[0] -= side * take; rem -= take
        if lot[0] == 0:
            lots.pop(0)
T = pd.DataFrame(trips)
if T.empty:
    print("No closed SPX round trips yet."); sys.exit(0)
T["day"] = T["t_in"].dt.strftime("%Y-%m-%d")
T["hold_min"] = (T["t_out"] - T["t_in"]).dt.total_seconds() / 60
mi = T["t_in"].dt.hour * 60 + T["t_in"].dt.minute


def expiry_of(s):
    m = re.search(r"(\d{6})[CP]", s.replace(" ", ""))
    return m.group(1) if m else None


T["exp"] = T["sym"].map(expiry_of)
T["breaks"] = ""
T.loc[T["side"] < 0, "breaks"] += "short;"
T.loc[T["exp"] != T["t_in"].dt.strftime("%y%m%d"), "breaks"] += "not 0DTE;"
T.loc[T["qty"] != 1, "breaks"] += "size != 1;"
T.loc[(mi < 570) | (mi > 945), "breaks"] += "outside 09:30-15:45 NY;"
T.loc[T["hold_min"] > 16, "breaks"] += "held > 15 min;"
T = T.sort_values("t_in")
for day, g in T.groupby("day"):
    n = 0; lost = False
    for k, y in g.iterrows():
        n += 1
        if n > 2:
            T.at[k, "breaks"] += "3rd+ trade of day;"
        if lost:
            T.at[k, "breaks"] += "trade after a loss;"
        if y["pnl"] < 0:
            lost = True
ok = T[T["breaks"] == ""]
print(f"SPX paper test: {len(T)} round trips, {len(ok)} follow the rules, {len(T) - len(ok)} break them")
if len(ok):
    dd = ok.groupby("day")["pnl"].sum(); rng = np.random.default_rng(1)
    bs = np.array([dd.values[rng.integers(0, len(dd), len(dd))].mean() for _ in range(5000)]) if len(dd) > 1 else np.array([dd.mean()])
    w, l = ok[ok["pnl"] > 0]["pnl"], ok[ok["pnl"] <= 0]["pnl"]
    print(f"  rule-following: total ${ok['pnl'].sum():,.0f}, per trade ${ok['pnl'].mean():,.1f}, win {100 * len(w) / len(ok):.0f}%, "
          f"avg win ${w.mean() if len(w) else 0:,.0f}, avg loss ${l.mean() if len(l) else 0:,.0f}, days {len(dd)}, "
          f"P(mean > 0) {np.mean(bs > 0):.2f}")
    print(f"  progress to the decision: {len(ok)}/{DECIDE_AT} rule-following trades")
    if len(ok) >= DECIDE_AT:
        verdict = ok["pnl"].mean() > 0 and np.mean(bs > 0) >= 0.90
        print("  DECISION:", "PASS -> candidate for a small live test (owner's decision)" if verdict else "FAIL -> drop these rules")
off = T[T["breaks"] != ""]
if len(off):
    print(f"  off-rule trades: total ${off['pnl'].sum():,.0f}; breaks: " +
          ", ".join(f"{k} x{v}" for k, v in pd.Series([b for s in off['breaks'] for b in s.split(';') if b]).value_counts().items()))
T.to_csv(os.path.join(HERE, "paper_round_trips.csv"), index=False)
