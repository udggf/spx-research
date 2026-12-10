"""Own dealer-gamma state from the daily 09:40 SPY chain open-interest snapshot (rules: PREREG_2026-12-10_own-dealer-gamma-state_v1.md).

Modes:
  check   hand-worked and synthetic checks (a, b), plus the vendor-gamma comparison (c) on the recorded chains
  build   write rec/own_gamma/state.csv, one row per recorded day (reads only the 09:40 chain file and daily bars before that day)
Computes no outcome.
"""
import math, os, sys, glob, json
import numpy as np
import pandas as pd

REC = os.path.expanduser("~/mm/gex_live/rec")
CHAIN = os.path.join(REC, "chainoi")
DAILY = os.path.join(REC, "optsnap2", "SPY_daily.csv")
OUT = os.path.join(REC, "own_gamma")
FIRST = "2026-12-09"                       # first recorded session of the forward record


def t_years(expiry, snap_ts):
    """Years of 365 days from the snapshot to 16:00 New York on the expiry date (both naive New York times)."""
    end = pd.Timestamp(str(expiry)[:10] + " 16:00")
    return (end - pd.Timestamp(snap_ts)).total_seconds() / (365.0 * 86400.0)


def bs_gamma(S, K, sigma, T):
    """Black-Scholes gamma, rate and dividend 0. Arrays allowed."""
    S, K, sigma, T = (np.asarray(x, float) for x in (S, K, sigma, T))
    sq = sigma * np.sqrt(T)
    d1 = (np.log(S / K) + 0.5 * sigma ** 2 * T) / sq
    return np.exp(-0.5 * d1 ** 2) / np.sqrt(2 * np.pi) / (S * sq)


def usable(ch):
    """Rows the rules use: iv > 0, oi > 0, T > 0."""
    ch = ch.copy()
    ch["T"] = [t_years(e, r) for e, r in zip(ch["expiry"], ch["recv_ny"])]
    ch["sig"] = ch["iv"].astype(float) / 100.0
    ok = (ch["sig"] > 0) & (ch["oi"].astype(float) > 0) & (ch["T"] > 0)
    ch = ch[ok].reset_index(drop=True)
    ch["sgn"] = np.where(ch["type"].str.upper().str.startswith("C"), 1.0, -1.0)
    return ch


def m1_at(ch, S):
    """Naive net dealer gamma in $ per 1% move at spot S: calls minus puts, oi * gamma * 100 * S^2 * 0.01."""
    g = bs_gamma(S, ch["strike"].to_numpy(float), ch["sig"].to_numpy(), ch["T"].to_numpy())
    return float(np.sum(ch["sgn"].to_numpy() * ch["oi"].to_numpy(float) * g * 100.0 * S * S * 0.01))


def flip_level(ch, S):
    """Spot S* on 0.90 S .. 1.10 S (0.1% steps) where M1 changes sign, nearest to S; None if no sign change."""
    grid = S * (1 + np.arange(-100, 101) / 1000.0)
    vals = np.array([m1_at(ch, s) for s in grid])
    best = None
    for i in range(len(grid) - 1):
        if vals[i] == 0 or np.sign(vals[i]) != np.sign(vals[i + 1]):
            # linear interpolation between the two grid points
            x = grid[i] if vals[i] == 0 else grid[i] - vals[i] * (grid[i + 1] - grid[i]) / (vals[i + 1] - vals[i])
            if best is None or abs(x - S) < abs(best - S): best = float(x)
    return best


def day_state(path, daily):
    raw = pd.read_csv(path)
    snap = raw["recv_ny"].iloc[0]; day = str(snap)[:10]
    if not str(snap)[11:16] <= "09:59": raise SystemExit(f"{path}: snapshot {snap} is not the 09:40 file")
    S = float(raw["spy"].iloc[0]); ch = usable(raw)
    m1 = m1_at(ch, S)
    same = ch[ch["expiry"].astype(str).str[:10] == day]
    m1_same = m1_at(same, S) if len(same) else 0.0
    prev = daily[daily["date"] < day].tail(20)                     # sessions before this day only
    adv = float((prev["close"] * prev["volume"]).mean()) if len(prev) == 20 else float("nan")
    fl = flip_level(ch, S)
    state = ("NEG" if S < fl else "POS") if fl is not None else ("POS" if m1 > 0 else "NEG")
    return dict(date=day, snap=str(snap), spot=S, rows_used=len(ch), M1=m1, adv20=adv, M2=m1 / adv if adv == adv else float("nan"),
                flip=fl, state=state, M4_same_share=(m1_same / m1 if m1 != 0 else float("nan")))


def load_daily():
    d = pd.read_csv(DAILY, usecols=["time_key", "close", "volume"]).rename(columns={"time_key": "date"})
    d["date"] = d["date"].astype(str).str[:10]
    d = d[d["date"] >= FIRST]                 # [fill] recorder sessions only: nothing before the forward record starts (closed period)
    return d.sort_values("date").reset_index(drop=True)


def check():
    out = {}
    # (a) hand-worked: S=100, three contracts; gamma by the closed form written out separately
    S = 100.0
    rows = pd.DataFrame(dict(recv_ny=["2026-01-05 09:40:00"] * 3, expiry=["2026-01-05", "2026-01-12", "2026-01-12"],
                             type=["CALL", "PUT", "CALL"], strike=[100.0, 95.0, 105.0], oi=[1000, 2000, 500], iv=[20.0, 25.0, 18.0]))
    ch = usable(rows)
    exp = 0.0
    for _, r in ch.iterrows():
        T = r["T"]; s = r["sig"]; K = r["strike"]
        d1 = (math.log(S / K) + 0.5 * s * s * T) / (s * math.sqrt(T))
        g = math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (S * s * math.sqrt(T))
        exp += r["sgn"] * r["oi"] * g * 100 * S * S * 0.01
    got = m1_at(ch, S)
    out["a_hand"] = dict(expected=exp, got=got, ok=abs(got - exp) <= 1e-9 * max(1, abs(exp)))
    # (b) two strikes, one call above and one put below with equal size: M1 positive above the midpoint, negative below
    two = usable(pd.DataFrame(dict(recv_ny=["2026-01-05 09:40:00"] * 2, expiry=["2026-01-12"] * 2, type=["CALL", "PUT"],
                                   strike=[102.0, 98.0], oi=[1000, 1000], iv=[20.0, 20.0])))
    fl = flip_level(two, 100.0)
    out["b_flip"] = dict(flip=fl, ok=fl is not None and 99.5 < fl < 100.5 and m1_at(two, 103) > 0 and m1_at(two, 97) < 0)
    # (c) recorded chains: BS gamma vs vendor gamma where both are non-zero
    comp = []
    for p in sorted(glob.glob(os.path.join(CHAIN, "*_SPY_chain.csv"))):
        raw = pd.read_csv(p); ch = usable(raw); S = float(raw["spy"].iloc[0])
        g = bs_gamma(S, ch["strike"].to_numpy(float), ch["sig"].to_numpy(), ch["T"].to_numpy())
        v = ch["gamma"].to_numpy(float); m = (v > 0) & (g > 0)
        comp.append(dict(file=os.path.basename(p), rows=int(m.sum()), median_ratio=float(np.median(g[m] / v[m])) if m.any() else None,
                         vendor_zero_but_bs_positive=int(((v <= 0) & (g > 1e-6)).sum())))
    out["c_vendor"] = comp
    out["all_ok"] = out["a_hand"]["ok"] and out["b_flip"]["ok"]
    print(json.dumps(out, indent=1))
    return out


def build():
    os.makedirs(OUT, exist_ok=True)
    daily = load_daily()
    rows = [day_state(p, daily) for p in sorted(glob.glob(os.path.join(CHAIN, "*_SPY_chain.csv")))]
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "state.csv"), index=False)
    print(pd.DataFrame(rows).to_string())


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "check": check()
    elif mode == "build": build()
    else: raise SystemExit("mode: check | build")
