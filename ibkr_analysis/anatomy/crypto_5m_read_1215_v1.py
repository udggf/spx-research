"""The 15 Dec 2026 forward read of the five 5-minute models at the recorded asks.
Rules: PREREG_2026-12-08_crypto-5m-1h-models_v1.md, section "15 Dec read - FINAL RULES" (owner 9 Dec ~08:55 AEST; main model N2). Why they are
strict: PREREG_2026-12-09_crypto-5m-native-inputs-bigger-trees_v1.md, INDEPENDENT REVIEW. train2 ~/mm/crypto1s.
  1. copy the recorder's books and official results from the VPS (run on the Windows machine):
     ssh vps 'cd ~/crypto_lab/data/book5m1h && tar cf - books_*.jsonl outcomes.jsonl' | ssh train2 'mkdir -p ~/mm/crypto1s/read1215/book5m1h && tar xf - -C ~/mm/crypto1s/read1215/book5m1h'
  2. nice -n 10 ~/mm/venv/bin/python crypto_5m_read_1215_v1.py          the read (refuses before 15 Dec 11:00 AEST)
     nice -n 10 ~/mm/venv/bin/python crypto_5m_read_1215_v1.py --dry    mechanics test: every official result replaced by a seeded coin flip
1-second prices: the daily-fetch files (~/mm/crypto1s/<coin>/, never written; linked) and, for days they do not cover yet, Binance public 1-second
klines fetched into read1215/1s/<coin>/."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "4")   # at most 4 threads (set before numpy)
import datetime as dt
import glob
import hashlib
import json
import math
import re
import sys
import time
import urllib.parse
import urllib.request
import numpy as np
import pandas as pd

DRY = "--dry" in sys.argv
NOW = int(time.time())
OPEN = int(dt.datetime(2026, 12, 15, 1, 0, tzinfo=dt.timezone.utc).timestamp())   # 15 Dec 11:00 AEST
if not DRY and NOW < OPEN:
    print(f"REFUSED: the read opens 15 Dec 2026 11:00 AEST; now {dt.datetime.fromtimestamp(NOW, dt.timezone.utc):%Y-%m-%d %H:%M} UTC. "
          "Use --dry for the mechanics test.")
    sys.exit(1)

HOME = os.path.expanduser("~/mm/crypto1s"); RD = f"{HOME}/read1215"; S1 = f"{RD}/1s"; BK = f"{RD}/book5m1h"
COINS = ["BTC", "ETH", "SOL", "XRP"]
START = int(dt.datetime(2026, 12, 8, 22, 40, tzinfo=dt.timezone.utc).timestamp())   # rule 1: 9 Dec 08:40 AEST (first open after the N2 freeze 08:37)
END = NOW                                                                              # read time: windows that have closed by now
D_FIRST = dt.date(2026, 12, 7)   # rule 2: inputs built from 7 Dec 00:00 UTC, a full day (289 windows) before the first scored window
print(("DRY RUN - coin-flip outcomes" if DRY else "READ - official outcomes") +
      f"; read time {dt.datetime.fromtimestamp(END, dt.timezone.utc):%Y-%m-%d %H:%M} UTC ({dt.datetime.fromtimestamp(END + 36000, dt.timezone.utc):%d %b %H:%M} AEST)")


# ---------------------------------------------------------------- 1-second prices (separate folder; daily-fetch folders only read)
def fetch_1s(coins, d_first):
    done_f = f"{S1}/fetched.json"; done = json.load(open(done_f)) if os.path.exists(done_f) else {}
    today = dt.datetime.fromtimestamp(NOW, dt.timezone.utc).date()
    for c in coins:
        os.makedirs(f"{S1}/{c}", exist_ok=True)
        for i in range((today - d_first).days + 1):
            d = d_first + dt.timedelta(days=i); dst, src = f"{S1}/{c}/{d}.parquet", f"{HOME}/{c}/{d}.parquet"
            if os.path.exists(src):
                if not os.path.islink(dst):
                    if os.path.exists(dst): os.remove(dst)
                    os.symlink(src, dst)
                continue
            t_a = int(dt.datetime.combine(d, dt.time(), dt.timezone.utc).timestamp()); t_b = min(t_a + 86400, NOW - NOW % 60)
            if done.get(f"{c}/{d}", 0) >= t_b and os.path.exists(dst): continue
            rows, t = [], t_a
            while t < t_b:
                q = urllib.parse.urlencode({"symbol": f"{c}USDT", "interval": "1s", "startTime": t * 1000, "limit": 1000})
                for k_try in range(5):
                    try:
                        with urllib.request.urlopen(f"https://data-api.binance.vision/api/v3/klines?{q}", timeout=20) as r: k = json.load(r)
                        break
                    except Exception:  # noqa: BLE001
                        if k_try == 4: raise
                        time.sleep(2)
                if not k: t += 1000; continue
                rows += [(x[0] // 1000, float(x[2]), float(x[3]), float(x[5])) for x in k if x[0] // 1000 < t_b]
                t = k[-1][0] // 1000 + 1; time.sleep(0.15)
            df = pd.DataFrame(rows, columns=["ts", "high", "low", "volume"]).drop_duplicates("ts").sort_values("ts")
            df.to_parquet(dst, index=False); done[f"{c}/{d}"] = t_b
            print(f"   fetched {c} {d}: {len(df)} seconds to {dt.datetime.fromtimestamp(t_b, dt.timezone.utc):%H:%M} UTC")
    json.dump(done, open(done_f, "w"))


fetch_1s(COINS, D_FIRST - dt.timedelta(days=1))   # the builders also read the day before their first day

# ---------------------------------------------------------------- input builders (unchanged code from the model scripts)
os.chdir(HOME); sys.path.insert(0, HOME)
_m3src = open("crypto_5m_m3inputs_v1.py").read()
exec(_m3src.split('cache = f"{HOME}/m5_m3inputs_windows_v1.parquet"')[0])   # noqa: S102  M3, build, FEATS, VOTES, M3F, months, windows (no 2025 cache)
_nsrc = open("crypto_5m_native_v1.py").read()
exec("def sec_arrays" + _nsrc.split("def sec_arrays")[1].split("ncache = ")[0])   # noqa: S102  sec_arrays, native, native_span
exec(re.search(r"^M3S = .*$", _nsrc, re.M).group(0))   # noqa: S102
import xgboost as xgb  # noqa: E402

d_last = dt.datetime.fromtimestamp(END, dt.timezone.utc).date()
NS = native_span(COINS, D_FIRST, d_last, root=S1)  # noqa: F821
NF = [c for c in NS.columns if c not in ("coin", "t0")]   # as crypto_5m_native_v1.py (NAT columns)
W = windows(COINS, D_FIRST, d_last, root=S1).merge(NS, on=["coin", "t0"])  # noqa: F821
XF = {"N2": NF + FEATS + M3S, "v2": FEATS, "v3-5m": FEATS + M3F, "M3-5m": M3F}  # noqa: F821
FILES = {"N2": "m5_native_N2_v1.json", "v2": "m5h_model_5m_v2.json", "v3-5m": "m5_m3inputs_v3_v1.json", "M3-5m": "m5_m3alone_v1.json"}
XM = {}
for nm, f in FILES.items():
    XM[nm] = xgb.XGBClassifier(); XM[nm].load_model(f); XM[nm].set_params(n_jobs=4)
    assert XM[nm].get_booster().feature_names == XF[nm], f"{nm}: input list differs from the frozen model's"
    print(f"   {nm}: {f} sha256 {hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16]}, {len(XF[nm])} inputs (match the frozen model)")
assert hashlib.sha256(open(FILES["v2"], "rb").read()).hexdigest().startswith("45df074a"), "v2 is not the frozen file"

# ---------------------------------------------------------------- books (rule 3) and official results
assert glob.glob(f"{BK}/books_*.jsonl") and os.path.exists(f"{BK}/outcomes.jsonl"), f"copy the recorder's files to {BK} first (see the top)"
rows, seen, any_row, last_t0 = [], set(), set(), 0
for f in sorted(glob.glob(f"{BK}/books_*.jsonl")):
    for line in open(f):
        o = json.loads(line)
        if o.get("horizon") != "5m" or o.get("coin") not in COINS: continue
        last_t0 = max(last_t0, o["t0"])
        if not (o["t0"] >= START and o["t0"] + 300 <= END): continue
        k = (o["t0"], o["coin"]); any_row.add(k)
        if k in seen: continue
        bu, bd = (o.get("books") or {}).get("up") or {}, (o.get("books") or {}).get("dn") or {}
        if not (-5 <= bu.get("at", 99) <= 0 and -5 <= bd.get("at", 99) <= 0): continue   # first row with its book between t0 - 5 s and t0
        seen.add(k); au, ad = bu.get("asks") or [], bd.get("asks") or []
        rows.append(dict(t0=o["t0"], coin=o["coin"], ask_up=au[0][0] if au else np.nan, sz_up=au[0][1] if au else np.nan,
                         ask_dn=ad[0][0] if ad else np.nan, sz_dn=ad[0][1] if ad else np.nan))
if not DRY: assert last_t0 >= END - 1800, f"the books copy ends at t0 {last_t0}, more than 30 min before the read time: copy again (see the top)"
K = pd.DataFrame(rows)
res = {}
for line in open(f"{BK}/outcomes.jsonl"):
    x = json.loads(line)
    if x.get("horizon") == "5m": res[(x["t0"], x["coin"])] = None if DRY else int(x["up"])   # the dry run never reads a result
if DRY:
    rng = np.random.default_rng(1215); res = {k: int(rng.integers(0, 2)) for k in sorted(res)}
K["up"] = [res.get((t, c), np.nan) for t, c in zip(K.t0, K.coin)]
n_slots = (END - 300 - START) // 300 + 1 if END - 300 >= START else 0
print(f"windows from 9 Dec 08:40 AEST closed by the read time: {n_slots} (x 4 coins = {4 * n_slots}); coin-windows with any book row {len(any_row)}; "
      f"with a book between t0 - 5 s and t0 {len(K)}; of those with an official result {int(K.up.notna().sum())}")
D = K.merge(W, on=["coin", "t0"], how="left")
need = ["r240", "rv60", "hs_z"] + M3F  # noqa: F821
miss = D[need].isna().any(axis=1) | D.up.isna()
print(f"   without inputs {int(D[need].isna().any(axis=1).sum())}, without a result {int(D.up.isna().sum())}; scored {int((~miss).sum())} coin-windows "
      f"in {D[~miss].t0.nunique()} windows, {pd.to_datetime(D[~miss].t0.min(), unit='s')} to {pd.to_datetime(D[~miss].t0.max(), unit='s')} UTC")
D = D[~miss].reset_index(drop=True)
print("   per coin: " + ", ".join(f"{c} {int((D.coin == c).sum())}" for c in COINS) +
      f"; contraction_break fires on {int((D.contraction_break != 0).sum())} (rule 2 check: not dead)")


def lo(p): p = np.clip(p, 1e-6, 1 - 1e-6); return np.log(p / (1 - p))


P = {k: np.clip(XM[k].predict_proba(D[XF[k]])[:, 1], 1e-6, 1 - 1e-6) for k in XM}
P["BLEND-5m"] = 1 / (1 + np.exp(-(lo(P["v2"]) + lo(P["M3-5m"])) / 2))
ORDER = ["N2", "v2", "v3-5m", "M3-5m", "BLEND-5m"]

# ---------------------------------------------------------------- rules 3 - 6: trades, hour-block t, verdicts
HB = np.arange(START // 3600, (END - 1) // 3600 + 1)
DRAW = np.random.default_rng(15).integers(0, len(HB), size=(10000, len(HB)))
DAYS = np.arange(START // 86400, (END - 1) // 86400 + 1)


def block_t(t0, r):
    """Mean a trade over its hour-block bootstrap standard error (per-window sums across coins sit inside their hour)."""
    if len(r) < 2: return np.nan
    hi = np.searchsorted(HB, np.asarray(t0) // 3600)
    s = np.bincount(hi, weights=r, minlength=len(HB)); n = np.bincount(hi, minlength=len(HB)).astype(float)
    if (n > 0).sum() < 2: return np.nan   # one hour block cannot give a standard error
    S, N = s[DRAW].sum(1), n[DRAW].sum(1); m = S[N > 0] / N[N > 0]
    return float(np.mean(r) / m.std(ddof=1)) if m.std(ddof=1) > 0 else np.nan


def sharpe(t0, r):
    d = pd.Series(r).groupby(np.asarray(t0) // 86400).sum().reindex(DAYS, fill_value=0.0)
    return float(d.mean() / d.std() * np.sqrt(365)) if d.std() > 0 else np.nan


def trades(p):
    up = p >= 0.5; ps = np.where(up, p, 1 - p)
    ask = np.where(up, D.ask_up, D.ask_dn).astype(float); sz = np.where(up, D.sz_up, D.sz_dn).astype(float)
    fee = np.where(D.coin == "BTC", 0.05, 0.01) * ask * (1 - ask); won = np.where(up, D.up == 1, D.up == 0).astype(float)
    a = np.nan_to_num(ask, nan=9.0)
    rule = (ps >= a + fee + 0.03) & (a > 0) & (a <= 0.60)
    cover = np.nan_to_num(sz, nan=0.0) * a >= 3.0                       # rule 3: size at the best ask covers a $3 stake
    T = D.assign(side=np.where(up, "Up", "Down"), ps=ps, ask=ask, won=won, ret=won / (ask + fee) - 1)
    return T[rule & cover].copy(), int((rule & ~cover).sum())


def line(T, nm):
    if len(T) == 0: return f"{nm}: trades 0"
    return (f"{nm}: trades {len(T)}, won {T.won.mean():.1%}, mean ask {T.ask.mean():.3f}, {T.ret.mean():+.1%} a trade, total {T.ret.sum():+.1f} stakes, "
            f"t {block_t(T.t0.values, T.ret.values):.2f}; Up {int((T.side == 'Up').sum())} / Down {int((T.side == 'Down').sum())}")


print("== rules 3 - 6: buy the model's side when side chance >= ask + fee + 0.03 and 0 < ask <= 0.60; fee rate 0.05 BTC / 0.01 others; "
      "size at the best ask covers $3; hold to the official result; t = mean a trade / hour-block bootstrap SE (10,000 draws)")
VER = {}
for k in ORDER:
    T, short = trades(P[k]); n = len(T); m = T.ret.mean() if n else np.nan; t = block_t(T.t0.values, T.ret.values) if n else np.nan
    sh = sharpe(T.t0.values, T.ret.values) if n else np.nan
    tbar = 1.5 if k == "N2" else 2.0; ok = n >= 50 and m >= 0.04 and t >= tbar
    VER[k] = ok
    lab = ("MAIN MODEL - PASS" if ok else "MAIN MODEL - NO PASS") if k == "N2" else ("COUNTS (clears 50+ / +4% / t >= 2.0)" if ok else "candidate only")
    print(f"-- {k}: {line(T, 'all four')}; daily Sharpe {sh:.2f}; skipped for size {short} -> {lab}")
    for c in COINS: print("      " + line(T[T.coin == c], c))
    print("      " + line(T[T.coin.isin(["BTC", "ETH"])], "BTC + ETH") + "  |  " + line(T[T.coin.isin(["SOL", "XRP"])], "SOL + XRP"))
    print(f"      bar: 50+ trades, mean >= +4% a trade, t >= {tbar}")


# ---------------------------------------------------------------- rule 7: information test on every book window (no price rule)
def logit_offset_cluster(y, x, off, g):
    """y ~ b0 + b1 x with off as a fixed offset; Newton steps; window-clustered sandwich covariance (G / (G - 1) correction)."""
    X = np.column_stack([np.ones_like(x), x]); b = np.zeros(2)
    for _ in range(100):
        p = 1 / (1 + np.exp(-(X @ b + off))); H = X.T @ (X * (p * (1 - p))[:, None]); step = np.linalg.solve(H, X.T @ (y - p)); b += step
        if np.abs(step).max() < 1e-10: break
    p = 1 / (1 + np.exp(-(X @ b + off))); H = X.T @ (X * (p * (1 - p))[:, None]); Hi = np.linalg.inv(H)
    _, gi = np.unique(g, return_inverse=True); G = gi.max() + 1
    Sg = np.zeros((G, 2)); np.add.at(Sg, gi, X * (y - p)[:, None])
    V = Hi @ (Sg.T @ Sg * G / (G - 1)) @ Hi; se = math.sqrt(V[1, 1]); z = b[1] / se
    return b[1], se, z, 0.5 * math.erfc(z / math.sqrt(2)), G


ok_b = (D.ask_up > 0) & (D.ask_up < 1) & (D.ask_dn > 0) & (D.ask_dn < 1)
mk = np.clip((D.ask_up + 1 - D.ask_dn) / 2, 0.01, 0.99).values; mlo = np.log(mk / (1 - mk))
y = D.up.values.astype(float)
print(f"== rule 7: information test on {int(ok_b.sum())} book coin-windows ({D[ok_b].t0.nunique()} windows; {int((~ok_b).sum())} without both asks): "
      "official result ~ model log-odds, market log-odds (mid of Up ask and 1 - Down ask) as a fixed offset, window-clustered SE")
INFO = {}
for k in ORDER:
    out = []
    for lab, m in (("all four", ok_b.values), ("BTC + ETH", (ok_b & D.coin.isin(["BTC", "ETH"])).values), ("SOL + XRP", (ok_b & D.coin.isin(["SOL", "XRP"])).values)):
        b1, se, z, p1, G = logit_offset_cluster(y[m], lo(P[k])[m], mlo[m], D.t0.values[m]); out.append(f"{lab} coef {b1:+.3f} (SE {se:.3f}, z {z:.2f}, p {p1:.4f})")
        if lab == "all four": INFO[k] = b1 > 0 and p1 <= 0.025
    print(f"-- {k}: {'KNOWS MORE THAN THE PRICE' if INFO[k] else 'not shown to know more than the price'} | " + "; ".join(out))

# ---------------------------------------------------------------- summary and rule 9
print("== summary")
print(f"   N2 (main): {'PASS' if VER['N2'] else 'NO PASS'}; information test {'yes' if INFO['N2'] else 'no'}")
for k in ORDER[1:]: print(f"   {k}: {'COUNTS' if VER[k] else 'candidate only'}; information test {'yes' if INFO[k] else 'no'}")
print("   Rule 9: a PASS is NOT a pilot. It earns ONE second forward week (16 - 22 Dec) for that single model under the same rules; "
      "the pilot is decided after it.")
if DRY: print("DRY RUN - coin-flip outcomes: nothing above says anything about the models.")
