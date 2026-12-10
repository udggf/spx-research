"""PREREG_2026-12-08_weather-overnight-resting-bid_v1.md: overnight-only resting-bid book (ORB) on the replay ledgers (train ~/a35x)."""
import numpy as np
import pandas as pd

R = "r12/root/runs"; DAYS = pd.date_range("2025-12-01", "2026-09-10").strftime("%Y-%m-%d")
H1, H2 = DAYS[DAYS <= "2026-05-31"], DAYS[DAYS >= "2026-06-01"]
ARMS = {"0.20": "R12_PAPER_EXACT_HOLD", "0.35": "R12A_PE_A35_FULL", "0.50": "R12A_PE_A50_FULL"}


def orb(a, band):
    L = pd.read_csv(f"{R}/{a}/report_ledger.csv", low_memory=False); L["td"] = L.target_date.astype(str).str[:10]
    L = L[~((L.station_id == "EGLC") & (L.td <= "2025-12-10")) & (L.td >= "2025-12-01") & (L.td <= "2026-09-10")]
    L = L[L.stage.astype(str).str.upper() == "A"]
    sh, co = (L.maker_fill_shares_strict, L.maker_fill_cost_strict) if band == "strict" else (L.maker_fill_shares, L.maker_fill_cost)
    sh, co = sh.fillna(0.0), co.fillna(0.0)
    paid = L.won.astype(str).str.lower().isin(["true", "1", "1.0"])
    T = pd.DataFrame(dict(td=L.td, shares=sh, cost=co, paid=paid))[sh > 0]
    T["net"] = T.shares * T.paid - T.cost
    return T


def daily(T): return T.groupby("td").net.sum().reindex(DAYS).fillna(0.0)


def st(T):
    d = daily(T); c = d.cumsum()
    return f"trades {len(T):4d}, won {T.paid.mean():.0%}, staked {T.cost.sum():7.0f}, net {T.net.sum():+8.2f} ({T.net.sum() / max(T.cost.sum(), 1e-9):+.0%}), " \
           f"Sharpe {d.mean() / d.std() * np.sqrt(365):.2f}, drop {float((c.cummax() - c).max()):6.1f}, halves {d.reindex(H1).sum():+.1f} / {d.reindex(H2).sum():+.1f}", d


def boot(x):
    v = x.to_numpy(); r = np.random.default_rng(11); bs = np.array([v[r.integers(0, len(v), len(v))].sum() for _ in range(4000)])
    return v.sum(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


for band in ("strict", "optimistic (shown)"):
    print(f"\n=== ORB, {band} fills ===")
    D = {}
    for w, a in ARMS.items():
        s, D[w] = st(orb(a, band.split()[0])); print(f"  w {w}: {s}")
    for x, y in (("0.35", "0.20"), ("0.50", "0.35")):
        t, lo, hi = boot(D[x] - D[y]); print(f"  {x} minus {y}: {t:+.2f} [{lo:+.1f}, {hi:+.1f}]")
    if band == "strict":
        d = D["0.35"]; sh = d.mean() / d.std() * np.sqrt(365); t, lo, _ = boot(D["0.35"] - D["0.20"])
        ok = d.reindex(H1).sum() > 0 and d.reindex(H2).sum() > 0 and lo > 0 and sh >= 4.06
        print(f"  VERDICT ORB at 0.35: {'PASS' if ok else 'FAIL'} (halves > 0: {d.reindex(H1).sum() > 0 and d.reindex(H2).sum() > 0}; "
              f"paired interval above 0: {lo > 0}; Sharpe {sh:.2f} vs 4.06: {sh >= 4.06})")
