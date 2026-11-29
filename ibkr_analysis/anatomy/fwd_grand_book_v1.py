"""Forward PAPER record of the grand book (PREREG_2026-11-26_grand-book_v1.md). No orders. Runs after the US close on train2 (after the
~/fwdTT recorder):  cd ~/fwdTT && ~/mm/venv/bin/python -I -W ignore fwd_grand_book_v1.py
Writes grand/grand_forward.csv (date, sleeve, pnl_bp; empty = idle that day) and grand/grand_forward_summary.txt. A (date, sleeve) row is
written once, when final, and never rewritten. Sleeve rules are those of the history test (grand_book_v1.py)."""
import datetime as dt, json, os, sys, time, urllib.request
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
HOME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HOME); sys.path.insert(0, os.path.expanduser("~/fwdV"))
from fwd_v20_tracker_v1 import signals  # noqa: E402

NY = ZoneInfo("America/New_York"); UA = {"User-Agent": "Mozilla/5.0"}; COST = 1.0
START, DIP_FROM = "2026-11-30", "2026-11-20"
G = os.path.join(HOME, "grand"); OUTF = os.path.join(G, "grand_forward.csv")
SLEEVES = ["DIP", "R1", "R2", "R3", "R4", "LITE", "CR1", "TK2", "GR2", "GR3", "NIGHT"]


def log(m):
    print(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}", flush=True)


def get(url):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            if k == 2:
                raise
            time.sleep(5 * (k + 1))


def chart(sym, interval, p1, p2):
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval={interval}")["chart"]["result"][0]
    if not r.get("timestamp"):
        return pd.DataFrame(columns=["ts", "d", "m", "open", "high", "low", "close", "volume"])
    q = r["indicators"]["quote"][0]
    x = pd.DataFrame(dict(ts=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY), open=q["open"], high=q["high"], low=q["low"], close=q["close"],
                          volume=q.get("volume"))).dropna(subset=["close"])
    x["d"] = x.ts.dt.strftime("%Y-%m-%d"); x["m"] = x.ts.dt.hour * 60 + x.ts.dt.minute
    return x


def first_hit(H, L, O, level, side, j0, j1=389):
    seg = H[j0:j1 + 1] >= level if side > 0 else L[j0:j1 + 1] <= level
    if not seg.any():
        return None
    j = j0 + int(np.argmax(seg)); return j, (max(level, O[j]) if side > 0 else min(level, O[j]))


def run(H, L, O, C, side, j_in, stop):
    for j in range(j_in + 1, 386):
        if (side > 0 and L[j] <= stop) or (side < 0 and H[j] >= stop):
            return min(stop, O[j]) if side > 0 else max(stop, O[j])
    return C[385]


def main():
    os.makedirs(G, exist_ok=True); now = int(time.time())
    have = set(map(tuple, pd.read_csv(OUTF)[["date", "sleeve"]].values)) if os.path.exists(OUTF) else set()
    rows = []

    def put(d, s, v):
        if d >= START and (d, s) not in have:
            rows.append(dict(date=d, sleeve=s, pnl_bp=(round(float(v), 3) if v is not None and np.isfinite(v) else "")))
            have.add((d, s))

    m1 = pd.concat([chart("SPY", "1m", now - (k + 1) * 6 * 86400, now - k * 6 * 86400) for k in range(2)]).drop_duplicates("ts")
    dd = chart("SPY", "1d", now - 2 * 365 * 86400, now).sort_values("ts").reset_index(drop=True)
    nny = dt.datetime.now(NY)
    if nny.hour < 16:
        dd = dd[dd.d < nny.strftime("%Y-%m-%d")].reset_index(drop=True)                                 # completed days only
    esf = pd.concat([chart("ES%3DF", "1m", now - (k + 1) * 6 * 86400, now - k * 6 * 86400) for k in range(2)]).drop_duplicates("ts").sort_values("ts")
    full = m1[(m1.m >= 570) & (m1.m <= 959)].groupby("d").m.agg(["count", "max"]); fdays = set(full[(full["count"] >= 380) & (full["max"] == 959)].index)
    ddl = list(dd.d); dO, dH, dL, dC = (dd[c].values.astype(float) for c in ("open", "high", "low", "close")); rng = dH - dL
    # ---- R1-R4 and LITE from the ~/fwdTT recorder (only days that recorder has finished)
    done_days = set(pd.read_csv(os.path.join(HOME, "days.csv")).d) if os.path.exists(os.path.join(HOME, "days.csv")) else set()
    T = pd.read_csv(os.path.join(HOME, "trades.csv")) if os.path.exists(os.path.join(HOME, "trades.csv")) else pd.DataFrame(columns=["d", "rule", "bp"])
    cf = pd.read_csv(os.path.join(HOME, "combo_forward.csv")) if os.path.exists(os.path.join(HOME, "combo_forward.csv")) else pd.DataFrame(columns=["d", "minute"])
    cut = json.load(open(os.path.join(HOME, "combo", "lite_cutoffs_v1.json")))
    for d in sorted(done_days):
        for s, rule in (("R1", "R1"), ("R2", "R2"), ("R3", "R3"), ("R4", "R4 |PRE| >= 10 bp")):
            t_ = T[(T.d == d) & (T.rule == rule)]
            put(d, s, (t_.bp - COST).mean() if len(t_) else None)
        c_ = cf[(cf.d == d) & (cf.minute >= 720)].sort_values("minute").head(1)
        v = None
        if len(c_):
            p, yc = float(c_.p_up_close.iloc[0]), float(c_.y_close.iloc[0])
            if np.isfinite(yc) and (p >= cut["hi"] or p <= cut["lo"]):
                v = (1 if p >= cut["hi"] else -1) * yc - COST
        put(d, "LITE", v)
    # ---- CR1, TK2 (intraday, from Yahoo 1-minute bars)
    r2_ = pd.Series(dH).rolling(2).max().values - pd.Series(dL).rolling(2).min().values; r3_ = pd.Series(dH).rolling(3).max().values - pd.Series(dL).rolling(3).min().values
    for d in sorted(fdays):
        if d < START or d not in ddl:
            continue
        i = ddl.index(d); pv = i - 1; x = m1[m1.d == d].set_index("m").sort_index().reindex(range(570, 960)).ffill()
        O, H, L, C, V = (x[c].values.astype(float) for c in ("open", "high", "low", "close", "volume")); V = np.nan_to_num(V)
        nr4 = rng[pv] < rng[pv - 3:pv].min(); nr7 = rng[pv] < rng[pv - 6:pv].min(); idd = dH[pv] < dH[pv - 1] and dL[pv] > dL[pv - 1]
        c2 = r2_[pv] < np.nanmin(r2_[pv - 20:pv]); c3 = r3_[pv] < np.nanmin(r3_[pv - 20:pv]); v = None
        if nr4 or nr7 or (idd and nr4) or c2 or c3:
            o = O[0]; a = first_hit(H, L, O, o * 1.003, 1, 0); c = first_hit(H, L, O, o * 0.997, -1, 0)
            if (a or c) and not (a and c and a[0] == c[0]):
                side, (j, e) = (1, a) if (c is None or (a is not None and a[0] < c[0])) else (-1, c)
                xx = run(H, L, O, C, side, j, o * 0.997 if side > 0 else o * 1.003); v = side * (xx / e - 1) * 1e4 - COST
        put(d, "CR1", v)
        tp = (H + L + C) / 3; vw = np.cumsum(tp * V) / np.maximum(np.cumsum(V), 1); below = (C[:30] < vw[:30]).any(); above = (C[:30] > vw[:30]).any(); v = None
        for j in range(30, 121):
            if below and C[j - 1] < vw[j - 1] and C[j] > vw[j]:
                v = (C[385] / C[j] - 1) * 1e4 - COST; break
            if above and C[j - 1] > vw[j - 1] and C[j] < vw[j]:
                v = -(C[385] / C[j] - 1) * 1e4 - COST; break
            below |= C[j] < vw[j]; above |= C[j] > vw[j]
        put(d, "TK2", v)
    # ---- GR2, GR3 (daily; booked on the signal day once the exit day exists)
    tr = np.maximum.reduce([rng, np.abs(dH - np.r_[dC[0], dC[:-1]]), np.abs(dL - np.r_[dC[0], dC[:-1]])])
    atr = pd.Series(tr).ewm(alpha=1 / 20, adjust=False).mean().values; ema = pd.Series(dC).ewm(span=20, adjust=False).mean().values
    for i, d in enumerate(ddl):
        if d < START:
            continue
        if i + 3 < len(ddl):
            up, dn = ema[i] + 2.25 * atr[i], ema[i] - 2.25 * atr[i]
            put(d, "GR2", (-(dC[i + 3] / dO[i + 1] - 1) * 1e4 - COST) if dC[i] > up else ((dC[i + 3] / dO[i + 1] - 1) * 1e4 - COST) if dC[i] < dn else None)
        if i + 1 < len(ddl):
            put(d, "GR3", ((dC[i + 1] / dC[i] - 1) * 1e4 - COST) if (np.diff(dC[i - 3:i + 1]) < 0).all() else None)
    # ---- NIGHT: long ES 20:15 (previous evening) -> 09:15
    t64 = esf.ts.dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64); ecl = esf.close.values
    for d in sorted(fdays):
        if d < START:
            continue
        D0 = np.datetime64(d, "m").astype(np.int64); a_, z_ = D0 - 360 + 135, D0 + 555
        ia, iz = np.searchsorted(t64, a_, side="right") - 1, np.searchsorted(t64, z_, side="right") - 1
        ok = ia >= 0 and iz >= 0 and a_ - t64[ia] <= 30 and z_ - t64[iz] <= 30
        put(d, "NIGHT", (ecl[iz] / ecl[ia] - 1) * 1e4 - COST if ok else None)
    # ---- DIP (same signals as ~/fwdV; SPY shares, marked to market daily, open trade from 20 Nov carried)
    px = pd.read_csv(os.path.expanduser("~/fwdD/data/SPY_daily_current.csv")); dv = pd.read_csv(os.path.expanduser("~/fwdD/data/SPY_div_current.csv"))
    vx = chart("%5EVIX", "1d", now - 3 * 365 * 86400, now); vmap = dict(zip(vx.d, vx.close))
    vix = np.array([vmap.get(x, np.nan) for x in px.date.astype(str).str[:10]])
    S = signals(px, dv, vix); gd, ac, ex5 = S["d"], S["ac"], S["ex5"]; pos = None; last_exit = -1; daily = {}
    for t in range(int(np.searchsorted(gd, DIP_FROM)), S["n"]):
        if pos is not None:
            daily[gd[t]] = daily.get(gd[t], 0.0) + (ac[t] / ac[t - 1] - 1) * 1e4; held = t - pos[0]
            if (held >= 5 if pos[1] == "A" else (bool(ex5[t]) or held >= 10)):
                daily[gd[t]] -= COST; pos = None; last_exit = t; continue
        if pos is None and t > last_exit:
            for tg in ("A", "B", "C"):
                if S[tg][t]:
                    pos = (t, tg); break
    dset = set(ddl)
    for d in gd:
        if d >= START and d in dset:
            put(d, "DIP", daily.get(d))
    if rows:
        pd.DataFrame(rows).to_csv(OUTF, mode="a", header=not os.path.exists(OUTF), index=False)
    # ---- summary
    if os.path.exists(OUTF):
        F = pd.read_csv(OUTF); W = F.pivot_table(index="date", columns="sleeve", values="pnl_bp", aggfunc="first").reindex(columns=SLEEVES)
        sc = json.load(open(os.path.join(G, "grand_scales_v1.json")))["scale"]; Z = W.fillna(0.0)
        risk = (Z * pd.Series(sc)).mean(1); cap = Z.mean(1)
        txt = [f"grand book forward from {START}: {len(W)} day(s)", f"capital-equal mean {cap.mean():+.3f} bp a day; risk-equal mean {risk.mean():+.4f}",
               "per sleeve (active days, mean bp when on): " + ", ".join(f"{s} {int(W[s].notna().sum())} {W[s].mean():+.1f}" for s in SLEEVES if W[s].notna().any())]
        open(os.path.join(G, "grand_forward_summary.txt"), "w").write("\n".join(txt) + "\n"); log(" | ".join(txt))
    log(f"wrote {len(rows)} row(s)")


if __name__ == "__main__":
    main()
