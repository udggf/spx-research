"""PREREG_2026-11-19_wn3-forward-money-score.md (weather project), read late on 8 Dec 2026 (the 28 Nov - 5 Dec review never ran).
Prices from the separate recorder (~/recorders/books: every weather token's book once a minute, token map in markets_*.jsonl.gz),
because the bot DB keeps only current markets. Rule as registered: per row (station, target date, cut) with status ok and has_wn,
arm A probabilities from N(v2_mu, v2_sigma), arm B from N(v2wn3_mu_bag_mean, v2_sigma), integer rounding P(lo-.5 <= X < hi+.5);
price = YES best ask of the last snapshot at or before the cut (local), at most 10 min old; decision = log-odds blend toward the mid
with model weight 0.20; buy YES where decision - ask >= 0.03 and 0.05 <= ask <= 0.75; $1 a trade held to settlement (no fee).
Paired difference B - A by station-day, t clustered by date. Primary cut 01:10. VPS: weatherbot venv python, run with nice."""
import glob, gzip, json, math, re, sys
import numpy as np
import pandas as pd

OFF = {"EGLC": 0, "KATL": -5, "KLGA": -5, "KMIA": -5, "KAUS": -6, "KDAL": -6, "KHOU": -6, "KORD": -6, "WSSS": 8}
CITY = {"london": "EGLC", "atlanta": "KATL", "new-york": "KLGA", "nyc": "KLGA", "miami": "KMIA", "austin": "KAUS", "dallas": "KDAL",
        "houston": "KHOU", "chicago": "KORD", "singapore": "WSSS"}
CUTS = {"01:10": 70, "04:10": 250, "06:10": 370, "08:10": 490}   # minutes after local midnight
D = "/home/weatherbot/recorders/books"

# 1. token map
tok = {}
for f in sorted(glob.glob(f"{D}/markets_*.jsonl.gz")):
    for ln in gzip.open(f, "rt"):
        for k, v in (json.loads(ln).get("markets") or {}).items():
            slug = v.get("slug", ""); m = re.search(r"highest-temperature-in-(.+)-on-([a-z]+)-(\d+)-(\d{4})", slug)
            if not m: continue
            st = next((s for c, s in CITY.items() if m.group(1).startswith(c)), None)
            if st is None: continue
            d = pd.Timestamp(f"{m.group(2)} {m.group(3)} {m.group(4)}").strftime("%Y-%m-%d")
            lab = v.get("label", ""); n = [int(x) for x in re.findall(r"-?\d+", lab)]
            if not n: continue
            lo, hi = (-999, n[0]) if "below" in lab else (n[0], 999) if ("higher" in lab or "above" in lab) else (n[0], n[-1])
            tok[k] = (st, d, lo, hi)
print("tokens mapped:", len(tok), file=sys.stderr)

# 2. last snapshot at or before each cut, within 10 min
want_min = {(h * 60 + m) for c in CUTS.values() for h, m in [divmod(c - k, 60) for k in range(0, 11)]}
best = {}
for f in sorted(glob.glob(f"{D}/books_*.jsonl.gz")):
    if f[-17:-9] < "20261114": continue
    for ln in gzip.open(f, "rt"):
        k = ln[ln.find('"tok":"') + 7: ln.find('"', ln.find('"tok":"') + 7)]
        info = tok.get(k)
        if info is None: continue
        t = pd.Timestamp(ln[6:38]) if False else None
        hh, mm = int(ln[17:19]), int(ln[20:22])
        lmin = ((hh + OFF[info[0]]) % 24) * 60 + mm
        if lmin not in want_min: continue
        r = json.loads(ln); ts = pd.Timestamp(r["t"]) + pd.Timedelta(hours=OFF[info[0]])
        if ts.strftime("%Y-%m-%d") != info[1]: continue
        lm = ts.hour * 60 + ts.minute
        for c, cm in CUTS.items():
            if cm - 10 <= lm <= cm:
                key = (k, c)
                if key not in best or r["t"] > best[key][0]: best[key] = (r["t"], r.get("bb"), r.get("ba"))
B = pd.DataFrame([dict(tok=k, cut=c, station=tok[k][0], target_date=tok[k][1], lo=tok[k][2], hi=tok[k][3], bb=v[1], ba=v[2]) for (k, c), v in best.items()])
print("book rows:", len(B), "station-days:", B.groupby(["station", "target_date"]).ngroups, file=sys.stderr)

# 3. the rule
V = pd.read_csv("/tmp/wn3m/v2wn3_forward.csv"); V = V[(V.status == "ok") & (V.has_wn == 1)]
Phi = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
lg = lambda p: math.log(p / (1 - p))
rows = []
for r in V.itertuples():
    X = B[(B.station == r.station) & (B.target_date == r.target_date) & (B.cut == r.cut)]
    if X.empty: continue
    for arm, mu in (("A", r.v2_mu), ("B", r.v2wn3_mu_bag_mean)):
        pm = np.array([Phi((h + .5 - mu) / r.v2_sigma) - Phi((l - .5 - mu) / r.v2_sigma) for l, h in zip(X.lo, X.hi)]); pm = pm / pm.sum()
        for (_, b), p in zip(X.iterrows(), pm):
            if b.ba is None or b.bb is None or pd.isna(b.ba) or pd.isna(b.bb) or not (0.05 <= b.ba <= 0.75): continue
            mid = min(max((b.bb + b.ba) / 2, 1e-3), 1 - 1e-3); p_ = min(max(p, 1e-4), 1 - 1e-4)
            pd_ = 1 / (1 + math.exp(-(0.2 * lg(p_) + 0.8 * lg(mid))))
            if pd_ - b.ba >= 0.03:
                won = b.lo <= r.truth <= b.hi
                rows.append(dict(arm=arm, station=r.station, target_date=r.target_date, cut=r.cut, ask=b.ba, won=won, pnl=(1 / b.ba - 1) if won else -1.0))
T = pd.DataFrame(rows)
print(f"forward rows with books: {V.merge(B[['station','target_date','cut']].drop_duplicates(), on=['station','target_date','cut']).shape[0]} of {len(V)}")
for cut in CUTS:
    Tc = T[T.cut == cut]
    s = Tc.groupby(["arm"]).agg(n=("pnl", "size"), won=("won", "mean"), pnl=("pnl", "sum"))
    a = Tc.groupby(["station", "target_date", "arm"]).pnl.sum().unstack("arm").fillna(0.0)
    for k in ("A", "B"):
        if k not in a: a[k] = 0.0
    d = (a.B - a.A).groupby(level="target_date").mean(); tt = d.mean() / (d.std() / math.sqrt(len(d))) if len(d) > 2 and d.std() > 0 else float("nan")
    line = " | ".join(f"arm {k}: {int(s.n.get(k, 0))} trades, won {s.won.get(k, float('nan')):.0%}, {s.pnl.get(k, 0):+.2f} ({s.pnl.get(k, 0) / max(s.n.get(k, 1), 1):+.1%} a $1)" for k in ("A", "B"))
    print(f"{cut}{' (PRIMARY)' if cut == '01:10' else ''}: {line} | B - A {a.B.sum() - a.A.sum():+.2f}, t by date {tt:+.2f} ({len(d)} days)")
