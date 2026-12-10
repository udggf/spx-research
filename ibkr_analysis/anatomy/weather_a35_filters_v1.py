"""PREREG_2026-12-08_weather-a35-overnight-filters_v1.md, replay part (train: ~/a35x). Python with numpy + pandas."""
import numpy as np
import pandas as pd

R = "r12/root/runs"; DAYS = pd.date_range("2025-12-01", "2026-09-10").strftime("%Y-%m-%d")
H1 = DAYS[DAYS <= "2026-05-31"]; H2 = DAYS[DAYS >= "2026-06-01"]


def load(a):
    L = pd.read_csv(f"{R}/{a}/report_ledger.csv", low_memory=False); L["td"] = L.target_date.astype(str).str[:10]
    T = L[(L.shares > 0) & ~((L.station_id == "EGLC") & (L.td <= "2025-12-10")) & (L.td >= "2025-12-01") & (L.td <= "2026-09-10")].copy()
    T["net"] = T.pnl - T.fee_market_np.fillna(0.0); T["px"] = T.fill_price.fillna(T.ask_t)
    T["won_b"] = T.won.astype(str).str.lower().isin(["true", "1", "1.0"])
    return T


def daily(T): return T.groupby("td").net.sum().reindex(DAYS).fillna(0.0)


def st(T):
    d = daily(T); c = d.cumsum()
    return dict(n=len(T), wr=T.won_b.mean(), net=T.net.sum(), sharpe=d.mean() / d.std() * np.sqrt(365), drop=float((c.cummax() - c).max()),
                h1=d.reindex(H1).sum(), h2=d.reindex(H2).sum(), tape=1 - T.unsupported.astype(bool).mean())


def show(nm, s): print(f"  {nm:<12} trades {s['n']:4d} | won {s['wr']:.0%} | net {s['net']:+8.2f} | Sharpe {s['sharpe']:.2f} | drop {s['drop']:6.1f} | halves {s['h1']:+.1f} / {s['h2']:+.1f} | tape-backed {s['tape']:.0%}")


print("stage values in the a35 arm:", load("R12A_PE_A35_FULL").stage.value_counts().to_dict())
print("\nWEIGHT (daily Sharpe):")
for nm, a in (("0.20", "R12_PAPER_EXACT_HOLD"), ("0.35", "R12A_PE_A35_FULL"), ("0.50", "R12A_PE_A50_FULL")): show(nm, st(load(a)))

T = load("R12A_PE_A35_FULL"); A = T.stage.astype(str).str.upper() == "A"
print(f"\nstage-A trades {A.sum()}: won {T.won_b[A].mean():.0%}, net {T.net[A].sum():+.2f}; other trades {(~A).sum()}: won {T.won_b[~A].mean():.0%}, net {T.net[~A].sum():+.2f}")
base = st(T)
FILT = {"F10": T.px < 0.10, "R1.5": T.model_prob < 1.5 * T.ask_t, "F10+R1.5": (T.px < 0.10) | (T.model_prob < 1.5 * T.ask_t),
        "R1.25 (shown)": T.model_prob < 1.25 * T.ask_t, "R2.0 (shown)": T.model_prob < 2.0 * T.ask_t}
print("\nFILTERS on a35 (stage-A only):"); show("none", base)
passing = {}
for k, bad in FILT.items():
    drop = A & bad; K = T[~drop]; R_ = T[drop]; s = st(K)
    rh1, rh2 = daily(R_).reindex(H1).sum(), daily(R_).reindex(H2).sum()
    ok = s["sharpe"] > base["sharpe"] and s["net"] >= 0.9 * base["net"] and rh1 < 0 and rh2 < 0
    show(k, s)
    print(f"     removed {drop.sum()} trades: won {R_.won_b.mean() if len(R_) else float('nan'):.0%}, net {R_.net.sum():+.2f} (halves {rh1:+.1f} / {rh2:+.1f}) -> "
          f"{'PASS' if ok else 'fail'}{'' if 'shown' not in k else ' (not eligible)'}")
    if ok and "shown" not in k: passing[k] = s["sharpe"]
print("\nCHOSEN:", max(passing, key=passing.get) if passing else "none passes")
