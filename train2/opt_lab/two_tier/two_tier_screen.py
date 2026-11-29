"""Two-tier screen on the 50 discovery nights only (see PREREG_2026-11-18_two-tier-screen.md). Read-only on all inputs."""
from __future__ import annotations

import bisect
import math
import sqlite3
from datetime import datetime, time as dtime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ET = ZoneInfo("America/New_York")
FAC = Path(r"D:\0dte\factors.csv")
DB = Path(r"D:\0dte\databento\databento.db")
OUT = Path(__file__).parent
LAST_NIGHT = "2026-01-14"  # hard cap: discovery only
COMM, MAX_AGE = 0.65, 120_000_000
HOLDS = (45, 60)


class Night:
    def __init__(self, conn, day: str, lo_k: float, hi_k: float):
        cur = conn.cursor()
        cur.execute("SELECT con_id, strike, option_right FROM contracts WHERE symbol='SPY' AND expiry=?", (day.replace("-", ""),))
        keys = {int(c): (float(s), str(r)) for c, s, r in cur.fetchall() if lo_k <= float(s) <= hi_k}
        self.rows: dict = {}
        if not keys:
            return
        d = datetime.strptime(day, "%Y-%m-%d").date()
        lo = int(datetime.combine(d, dtime(9, 30), tzinfo=ET).timestamp() * 1e6)
        hi = int(datetime.combine(d, dtime(16, 0), tzinfo=ET).timestamp() * 1e6)
        for cid, k in keys.items():
            cur.execute("SELECT received_us, bid, ask FROM quotes WHERE con_id=? AND received_us>=? AND received_us<=? AND data_type=1 ORDER BY received_us", (cid, lo, hi))
            ts, q = [], []
            for t, b, a in cur.fetchall():
                if b is None or a is None or b < 0 or a <= 0 or a < b:
                    continue
                ts.append(int(t)); q.append((float(b), float(a)))
            self.rows[k] = (ts, q)

    def at(self, strike: float, right: str, us: int):
        s = self.rows.get((strike, right))
        if not s or not s[0]:
            return None
        i = bisect.bisect_right(s[0], us) - 1
        if i < 0 or us - s[0][i] > MAX_AGE:
            return None
        return s[1][i]


def boot_p(df: pd.DataFrame, stat, n=4000, seed=7):
    """Night-cluster bootstrap: returns (point, P(stat<=0), 2.5%, 97.5%)."""
    rng = np.random.default_rng(seed)
    groups = [g for _, g in df.groupby("night")]
    vals = []
    for _ in range(n):
        pick = rng.integers(0, len(groups), len(groups))
        v = stat(pd.concat([groups[i] for i in pick], ignore_index=True))
        if v is not None and not math.isnan(v):
            vals.append(v)
    vals = np.array(vals)
    return stat(df), float((vals <= 0).mean()), float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))


def main() -> None:
    fac = pd.read_csv(FAC)
    fac = fac[(fac["set"] == "discovery") & (fac["night"] <= LAST_NIGHT)].copy()
    assert fac["night"].max() <= LAST_NIGHT
    hh = fac["time_et"].str.slice(0, 2).astype(int); mm = fac["time_et"].str.slice(3, 5).astype(int)
    fac["mo"] = (hh - 9) * 60 + (mm - 30)
    nights = sorted(fac["night"].unique())
    print(f"discovery nights: {len(nights)} ({nights[0]} .. {nights[-1]})")
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = []
    for day in nights:
        g = fac[fac["night"] == day].sort_values("mo")
        spy = dict(zip(g["mo"], g["spy"].astype(float)))
        nq = Night(conn, day, math.floor(g["spy"].min()) - 3, math.ceil(g["spy"].max()) + 3)
        d = datetime.strptime(day, "%Y-%m-%d").date()
        gi = g.set_index("mo")
        for mo in range(45, 316, 15):  # 10:15 .. 14:45
            if mo not in spy:
                continue
            closes = [spy.get(mo - j) for j in range(30, -1, -1)]
            if any(c is None for c in closes):
                continue
            lr = np.diff(np.log(closes))
            rv = max(0.05, float(np.std(lr)) * math.sqrt(252 * 390))
            r = gi.loc[mo]
            iv = float(r["atm_iv"]) if pd.notna(r["atm_iv"]) else float("nan")
            s0 = spy[mo]; K = float(round(s0))
            u = int(datetime.combine(d, dtime(9, 30), tzinfo=ET).timestamp() * 1e6) + mo * 60_000_000
            rec = dict(night=day, mo=mo, spy=s0, iv=iv, rv=rv, R=iv / rv if iv == iv else float("nan"))
            up = (r.get("trend_15m_up") == 1) and (r.get("trend_1h_up") == 1) and (r.get("above_open") == 1)
            dn = (r.get("trend_15m_down") == 1) and (r.get("trend_1h_down") == 1) and (r.get("below_open") == 1)
            rec["call_dir"] = 1 if up else (-1 if dn else 0)
            qc, qp = nq.at(K, "C", u), nq.at(K, "P", u)
            for h in HOLDS:
                rec[f"mv{h}"] = (spy[mo + h] - s0) if (mo + h) in spy else float("nan")
                xc, xp = nq.at(K, "C", u + h * 60_000_000), nq.at(K, "P", u + h * 60_000_000)
                if qc and qp and xc and xp:
                    cost = (qc[1] + qp[1]) * 100 + 2 * COMM
                    rec[f"strad{h}"] = ((xc[0] + xp[0]) * 100 - 2 * COMM - cost) / cost * 100
                    rec[f"c{h}"] = ((xc[0] * 100 - COMM) - (qc[1] * 100 + COMM)) / (qc[1] * 100 + COMM) * 100
                    rec[f"p{h}"] = ((xp[0] * 100 - COMM) - (qp[1] * 100 + COMM)) / (qp[1] * 100 + COMM) * 100
                else:
                    rec[f"strad{h}"] = rec[f"c{h}"] = rec[f"p{h}"] = float("nan")
            rows.append(rec)
    conn.close()
    df = pd.DataFrame(rows)
    # Tier 1 label: R below the median of R on earlier nights in the same half-hour (>= 5 earlier nights)
    df["bucket"] = df["mo"] // 30
    df["cheap"] = np.nan
    for i, day in enumerate(nights):
        prior = df[df["night"].isin(nights[:i]) & df["R"].notna()]
        if prior["night"].nunique() < 5:
            continue
        med = prior.groupby("bucket")["R"].median()
        m = (df["night"] == day) & df["R"].notna() & df["bucket"].isin(med.index)
        df.loc[m, "cheap"] = (df.loc[m, "R"] < df.loc[m, "bucket"].map(med)).astype(float)
    df.to_csv(OUT / "two_tier_samples.csv", index=False)
    half = nights[len(nights) // 2]
    print(f"samples {len(df)}; straddle priced 45m {df['strad45'].notna().sum()}, unpriced {df['strad45'].isna().sum()}; R missing {df['R'].isna().sum()}")

    for h in HOLDS:
        tag = "PRIMARY" if h == 45 else "reported only"
        print(f"\n===== TIER 1 (option pricing), {h}-minute hold [{tag}] =====")
        t1 = df[df["cheap"].notna() & df[f"strad{h}"].notna()].copy()
        col = f"strad{h}"
        allm = t1[col].mean()
        ch, ex = t1[t1.cheap == 1][col], t1[t1.cheap == 0][col]
        diff = lambda d: (d[d.cheap == 1][col].mean() - d[d.cheap == 0][col].mean()) if (d.cheap == 1).any() and (d.cheap == 0).any() else float("nan")
        pt, p, lo, hi = boot_p(t1, diff)
        h1, h2 = diff(t1[t1.night < half]), diff(t1[t1.night >= half])
        print(f"nights {t1.night.nunique()}, samples {len(t1)}; all straddles mean {allm:+.2f}%")
        print(f"CHEAP n={len(ch)} mean {ch.mean():+.2f}% win {(ch>0).mean()*100:.0f}% | EXPENSIVE n={len(ex)} mean {ex.mean():+.2f}% win {(ex>0).mean()*100:.0f}%")
        print(f"cheap minus expensive {pt:+.2f} pts, P(<=0) {p:.3f}, 95% {lo:+.2f}..{hi:+.2f}; halves {h1:+.2f} / {h2:+.2f}; cheap minus all {ch.mean()-allm:+.2f}")
        if h == 45:
            ok1 = pt > 0 and p < 0.10 and h1 > 0 and h2 > 0 and (ch.mean() - allm) >= 2
            print("TIER 1 VERDICT:", "PASS" if ok1 else "FAIL")

        print(f"\n===== TIER 2 (underlying trend), {h}-minute move [{tag}] =====")
        t2a = df[df[f"mv{h}"].notna()].copy()
        t2 = t2a[t2a.call_dir != 0].copy()
        t2["sm"] = t2[f"mv{h}"] * t2["call_dir"]
        cov = len(t2) / len(t2a)
        sm = lambda d: d["sm"].mean() if len(d) else float("nan")
        pt, p, lo, hi = boot_p(t2, sm)
        h1, h2 = sm(t2[t2.night < half]), sm(t2[t2.night >= half])
        hit = (t2["sm"] > 0).mean()
        print(f"samples {len(t2a)}, with a call {len(t2)} ({cov*100:.0f}%): up {int((t2.call_dir==1).sum())}, down {int((t2.call_dir==-1).sum())}; nights with a call {t2.night.nunique()}")
        print(f"hit rate {hit*100:.1f}%; mean signed move ${pt:+.3f}, P(<=0) {p:.3f}, 95% {lo:+.3f}..{hi:+.3f}; halves {h1:+.3f} / {h2:+.3f}")
        print(f"base: SPY up in {(t2a[f'mv{h}']>0).mean()*100:.1f}% of all samples, mean move ${t2a[f'mv{h}'].mean():+.3f}")
        if h == 45:
            ok2 = cov >= 0.20 and hit > 0.5 and pt > 0 and p < 0.10 and h1 > 0 and h2 > 0
            print("TIER 2 VERDICT:", "PASS" if ok2 else "FAIL")

    print("\n===== sanity =====")
    print(f"single ATM call 45m mean {df['c45'].mean():+.2f}%, put {df['p45'].mean():+.2f}%, straddle {df['strad45'].mean():+.2f}% (blind buying; expect a few points negative)")
    if ok1 and ok2:
        both = df[(df.cheap == 1) & (df.call_dir != 0)].copy()
        both["ror"] = np.where(both.call_dir == 1, both["c45"], both["p45"])
        both = both[both["ror"].notna()]
        print(f"\nBOTH TIERS (description only): n={len(both)} on {both.night.nunique()} nights, mean {both['ror'].mean():+.2f}%, win {(both['ror']>0).mean()*100:.0f}%")
    else:
        print("\nCombined rule not reported: at least one tier failed its screen.")


if __name__ == "__main__":
    main()
