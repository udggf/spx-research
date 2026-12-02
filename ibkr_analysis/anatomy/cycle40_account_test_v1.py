"""Cycle 40 (design: CYCLE_LOG_0dte_v1.md, "Cycle 40 design"; committed to git BEFORE the first run). The account test: no new data, no cost.
What does the one surviving lead (the overnight call after a dip-buy v2.0 signal, bought at the 16:01 ask, sold at the 15:55 bid next session)
do to a $5,000 account? Real trade lists already computed:
  2016-01 .. 2022-04  cycle 30, SPY options (84 signals; the next listed expiry, which is 1-5 days out in those years), ~/mm/conf_v1/c30/cycle30_sessions_v1.csv
  2022-05 .. 2026-11  cycle 33, SPX options (62 signals; next-session expiry), ~/mm/conf_v1/cycle33_sessions_v1.csv, converted to an SPY-sized
                      contract: premium / 10, and the commission changed from $2.60 on the SPX premium to $1.40 on the SPY-sized premium
Two forms, both available in both periods: the at-the-money call, and the call about 1% in the money.
Account: $5,000 at the start; each signal stakes a fixed share of the CURRENT account (5 / 10 / 20 / 35 / 50%; 50% is the owner's ceiling) in
WHOLE contracts (a signal that cannot buy one contract is skipped and counted); no other income, no interest, no tax.
Also: 5,000 resampled years (14 trades drawn with replacement from the pooled list of both periods) per form and stake.
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle40_account_test_v1.py"""
import json, os
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(20261202); START = 5000.0; STAKES = (0.05, 0.10, 0.20, 0.35, 0.50)
A = pd.read_csv(os.path.join(H, "mm", "conf_v1", "c30", "cycle30_sessions_v1.csv")); A = A[A.tg.notna()]
B = pd.read_csv(os.path.join(H, "mm", "conf_v1", "cycle33_sessions_v1.csv")); B = B[B.grp == "DIP"]


def spy_sized(ret_pct, prem_spx):
    """an SPX trade as an SPY-sized contract: a tenth of the premium, $1.40 instead of $2.60 commission"""
    p = prem_spx / 10; return ret_pct + (0.026 / prem_spx - 0.014 / p) * 100, p


T = {}
for nm, ca, cp, cb, cbp in (("at the money", "r1601", "r1601_prem", "ATM", "ATM_ask"), ("1% in the money", "ritm", "ritm_prem", "ITM1", "ITM1_ask")):
    a = A[["date", ca, cp]].dropna().rename(columns={ca: "ret", cp: "prem"}); b = B[["date", cb, cbp]].dropna().rename(columns={cb: "ret", cbp: "prem"})
    b["ret"], b["prem"] = spy_sized(b.ret.to_numpy(float), b.prem.to_numpy(float)); T[nm] = pd.concat([a, b], ignore_index=True).sort_values("date").reset_index(drop=True)


def run(tr, f, start=START):
    """compound whole contracts through a trade list -> equity after each trade, skipped signals"""
    eq = start; path = []; skipped = 0
    for ret, prem in zip(tr.ret.to_numpy(float), tr.prem.to_numpy(float)):
        n = int(f * eq // (prem * 100))
        if n < 1: skipped += 1; path.append(eq); continue
        eq += n * prem * 100 * ret / 100; path.append(eq)
    return np.array(path), skipped


def describe(tr, f):
    path, skipped = run(tr, f); eq = np.concatenate([[START], path]); peak = np.maximum.accumulate(eq); yrs = (pd.Timestamp(tr.date.iloc[-1]) - pd.Timestamp(tr.date.iloc[0])).days / 365.25
    yr = tr.date.str[:4].to_numpy(); by = {}
    for y in sorted(set(yr)):
        i0 = np.flatnonzero(yr == y)[0]; i1 = np.flatnonzero(yr == y)[-1]; by[y] = round(float((eq[i1 + 1] / eq[i0] - 1) * 100), 0)
    return dict(final_usd=round(float(eq[-1])), growth_a_year_pct=round(float(((eq[-1] / START) ** (1 / yrs) - 1) * 100), 1) if eq[-1] > 0 else -100.0, worst_drop_pct=round(float(((eq / peak) - 1).min() * 100), 1),
                signals=int(len(tr)), skipped_too_small=int(skipped), worst_year_pct=min(by.values()), best_year_pct=max(by.values()), losing_years=int(sum(v < 0 for v in by.values())), years=len(by), by_year_pct=by)


def one_year(tr, f, draws=5000, k=14):
    r, p = tr.ret.to_numpy(float), tr.prem.to_numpy(float); out = np.empty(draws)
    for j in range(draws):
        ix = rng.integers(0, len(r), k); eq = START
        for i in ix:
            n = int(f * eq // (p[i] * 100))
            if n >= 1: eq += n * p[i] * 100 * r[i] / 100
        out[j] = eq
    g = (out / START - 1) * 100
    return dict(median_pct=round(float(np.median(g)), 0), p10_pct=round(float(np.percentile(g, 10)), 0), p90_pct=round(float(np.percentile(g, 90)), 0), chance_of_a_losing_year_pct=round(float((g < 0).mean() * 100), 0),
                chance_of_losing_half_pct=round(float((g <= -50).mean() * 100), 1), chance_of_doubling_pct=round(float((g >= 100).mean() * 100), 1), chance_of_ten_times_pct=round(float((out >= 10 * START).mean() * 100), 2))


res = {}
for nm, tr in T.items():
    old, new = tr[tr.date < "2022-05-01"], tr[tr.date >= "2022-05-01"]
    res[nm] = dict(trades=int(len(tr)), mean_ret_pct=dict(all=round(float(tr.ret.mean()), 1), y2016_2022=round(float(old.ret.mean()), 1), y2022_2026=round(float(new.ret.mean()), 1)),
                   median_premium_usd=dict(y2016_2022=round(float(old.prem.median() * 100)), y2022_2026=round(float(new.prem.median() * 100))), stakes={})
    print("\n== " + nm, {k_: v for k_, v in res[nm].items() if k_ != "stakes"}, flush=True)
    for f in STAKES:
        d = dict(whole_history_2016_2026=describe(tr, f), from_2016_to_apr_2022=describe(old.reset_index(drop=True), f), from_may_2022=describe(new.reset_index(drop=True), f), one_resampled_year=one_year(tr, f))
        res[nm]["stakes"][f"{int(f * 100)}% of the account a signal"] = d
        w = d["whole_history_2016_2026"]; o = d["one_resampled_year"]
        print(f"stake {int(f * 100):>2d}%: $5,000 -> ${w['final_usd']:,} ({w['growth_a_year_pct']}% a year), worst drop {w['worst_drop_pct']}%, worst year {w['worst_year_pct']}%, losing years {w['losing_years']} of {w['years']}, skipped {w['skipped_too_small']}"
              f" | 2016-22 {d['from_2016_to_apr_2022']['growth_a_year_pct']}% a year, 2022-26 {d['from_may_2022']['growth_a_year_pct']}% a year"
              f" | one year: median {o['median_pct']}%, 10th-90th {o['p10_pct']}% .. {o['p90_pct']}%, losing year {o['chance_of_a_losing_year_pct']}%, lose half {o['chance_of_losing_half_pct']}%, double {o['chance_of_doubling_pct']}%, ten times {o['chance_of_ten_times_pct']}%", flush=True)
json.dump(res, open(os.path.join(HERE, "cycle40_results_v1.json"), "w"), indent=1)
