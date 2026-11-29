"""Replay of the shipped ensemble_spy rule (real EnsembleSpy.decide, settings read from agent/rule.yaml) with label pricing.

  dev    : the 165 development nights of the research event file. Validates the harness: entries must be the first
           research event of the night that the frozen model scores at or above the threshold, priced like the label.
  sealed : the 79 sealed nights (2026-07-10 .. 2026-10-29). ONE SHOT. Refuses to run without --sealed-go and the
           pre-registration file next to this script.
Read-only on every input. Pricing: buy the rule's leg at the ask (quote <= 120 s old), sell at the bid 45 minutes later
(<= 120 s old), $0.65 a contract each way.
"""
from __future__ import annotations

import csv
import math
import sqlite3
import sys
import time as _t
from datetime import date, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
WT = r"C:/Users/ZheZheng Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository"
sys.path.insert(0, WT)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402
from core import eventlog, history  # noqa: E402
from core.decision import ensemble as E  # noqa: E402
from core.decision import rule  # noqa: E402
from core.market_hours import Xnys  # noqa: E402

HERE = Path(__file__).parent
PREREG = HERE / "PREREG_2026-11-18_system-b-sealed-test.md"
EVENTS = r"D:/0dte/market_data/spy_opra_ml_events.csv"
COMM, AGE = 0.65, 120_000_000
mode = sys.argv[1]
assert mode in ("dev", "sealed")
if mode == "sealed":
    assert "--sealed-go" in sys.argv and PREREG.exists(), "sealed run needs --sealed-go and the pre-registration file"

block = yaml.safe_load(open(WT + "/agent/rule.yaml", encoding="utf-8"))["ensemble_spy"]
cfg = {"name": "ensemble_spy", "ensemble_spy": block}
print("rule settings:", block, flush=True)
conn = sqlite3.connect("file:D:/0dte/databento/databento.db?mode=ro", uri=True)
hours = Xnys()

if mode == "dev":
    ev = pd.read_csv(EVENTS)
    nights = sorted(ev.night.unique())
    assert max(nights) <= "2026-07-09"
else:
    exp = sorted({r[0] for r in conn.execute("select distinct expiry from contracts where symbol='SPY' and expiry>'20260709' and expiry<='20261029'")})
    nights = [f"{e[:4]}-{e[4:6]}-{e[6:]}" for e in exp]
print(mode, "nights:", len(nights), nights[0], "..", nights[-1], flush=True)

cache: dict = {}


def bars_of(d):
    if d not in cache:
        try:
            cache[d] = history.session_bars(conn, d, "SPY", hours, 60)
        except Exception:  # noqa: BLE001
            cache[d] = None
    return cache[d]


def hist(day, n):
    found = []; d = day
    for _ in range(40):
        if len(found) >= n:
            break
        d -= timedelta(days=1)
        try:
            if hours.hours(d) is None:
                continue
        except Exception:  # noqa: BLE001
            break
        b = bars_of(d)
        if b:
            found.append(b)
    found.reverse()
    return [x for bs in found for x in bs]


def quote(cid, us):
    return conn.execute("select received_us,bid,ask from quotes where con_id=? and received_us<=? and received_us>=? and data_type=1 "
                        "and bid is not null and ask is not null order by received_us desc limit 1", (cid, us, us - AGE)).fetchone()


rows = []; t0 = _t.time()
for n in nights:
    day = date.fromisoformat(n)
    hb = hist(day, int(block["history_sessions"])); today = bars_of(day)
    if not today:
        print(n, "no bars", flush=True); rows.append(dict(night=n, status="no_bars")); continue
    ch = [(r[0], float(r[1]), r[2]) for r in conn.execute("select con_id,strike,option_right from contracts where symbol='SPY' and expiry=?", (day.strftime("%Y%m%d"),))]
    cid_of = {(k, rt): cid for cid, k, rt in ch}
    r = rule.from_data(cfg, "v"); r.warm(hb)
    done = []; rec = dict(night=n, status="no_entry")
    for b in today:
        done.append(b); now = b.start + timedelta(seconds=60); hm = now.strftime("%H:%M")
        opts = []
        if "10:00" <= hm <= "14:45":
            us = eventlog.micros(now); spot = float(b.close)
            for cid, k, rt in ch:
                if abs(k - spot) <= 4:
                    q = quote(cid, us)
                    if q is not None:
                        opts.append({"right": rt, "strike": k, "bid": q[1], "ask": q[2], "age_seconds": (us - q[0]) / 1e6})
        snap = {"now": now.isoformat(timespec="seconds"), "bars": [[f"{x.start:%H:%M:%S}", x.open, x.high, x.low, x.close, x.quotes] for x in done[-5:]],
                "underlying": {"mid": b.close}, "options": opts, "positions": []}
        a = r.decide(snap, "SPY")
        if a["action"] == "enter":
            leg = a["enter"]["legs"][0]; k = float(leg["strike"]); rt = leg["right"]; us = eventlog.micros(now)
            cid = cid_of.get((k, rt))
            qi = quote(cid, us) if cid else None
            qo = quote(cid, us + 45 * 60_000_000) if cid else None
            rec = dict(night=n, status="entered", time_et=hm, right=rt, strike=k, spot=float(b.close), reason=str(a.get("reason") or a.get("rationale") or "")[:160])
            if qi and qo and qi[2] > 0:
                cost = qi[2] * 100 + COMM; pnl = (qo[1] * 100 - COMM) - cost
                rec.update(status="priced", ask_in=qi[2], bid_out=qo[1], cost=round(cost, 2), pnl=round(pnl, 2), ror=round(pnl / cost * 100, 4))
            else:
                rec.update(status="unpriced")
            break
    rows.append(rec)
    print(n, rec.get("status"), rec.get("time_et", ""), rec.get("right", ""), rec.get("ror", ""), round(_t.time() - t0), flush=True)

out = pd.DataFrame(rows); out.to_csv(HERE / f"sealed_test_{mode}_trades.csv", index=False)
tr = out[out.status == "priced"].copy()
print(f"\nnights {len(out)}; entered {int(out.status.isin(['priced', 'unpriced']).sum())}; priced {len(tr)}; unpriced {int((out.status == 'unpriced').sum())}; no entry {int((out.status == 'no_entry').sum())}; no bars {int((out.status == 'no_bars').sum())}")

if mode == "dev":
    model = E.load_model(); feats = model["features"]; thr = float(block["min_score"])
    ev["score"] = [E.score_vector([float(v) for v in row], model) for row in ev[feats].to_numpy()]
    ev = ev[(ev.time_et >= block["entry_from"]) & (ev.time_et < block["entry_until"]) & (ev.score >= thr)]
    exp = ev.sort_values(["night", "time_et", "score"], ascending=[True, True, False]).groupby("night").first().reset_index()
    exp["right_exp"] = np.where(exp["sign"] > 0, "C", "P")
    m = exp[["night", "time_et", "right_exp", "ror_atm_45", "score"]].merge(out, on="night", how="outer", suffixes=("_exp", ""))
    both = m[m.time_et_exp.notna() & m.time_et.notna()]
    same = both[(both.time_et_exp == both.time_et) & (both.right_exp == both.right)]
    print(f"research expects an entry on {int(m.time_et_exp.notna().sum())} nights; replay entered on {int(m.time_et.notna().sum())}; both {len(both)}; same minute and side {len(same)}")
    print(f"replay-only nights {int((m.time_et_exp.isna() & m.time_et.notna()).sum())}; research-only nights {int((m.time_et_exp.notna() & m.time_et.isna()).sum())}")
    d = (same["ror"] - same["ror_atm_45"]).abs()
    print(f"on matched entries: max |replay return - file return| = {d.max():.4f} points; mean file {same['ror_atm_45'].mean():+.2f}, replay {same['ror'].mean():+.2f}")
    m.to_csv(HERE / "sealed_test_dev_compare.csv", index=False)
else:
    x = tr["ror"].to_numpy(); nn = len(x)
    rng = np.random.default_rng(7); bm = np.array([rng.choice(x, nn).mean() for _ in range(10000)])
    half = nights[len(nights) // 2]
    srt = np.sort(x)
    print(f"trades {nn}: mean {x.mean():+.2f}% median {np.median(x):+.2f}% sd {x.std(ddof=1):.1f} t {x.mean() / (x.std(ddof=1) / math.sqrt(nn)):.2f} win {(x > 0).mean() * 100:.0f}%")
    print(f"bootstrap P(mean<=0) {float((bm <= 0).mean()):.4f}; 95% {np.quantile(bm, .025):+.2f} .. {np.quantile(bm, .975):+.2f}")
    print(f"without best 2: {srt[:-2].mean():+.2f}%; halves {tr[tr.night < half]['ror'].mean():+.2f}% (n={int((tr.night < half).sum())}) / {tr[tr.night >= half]['ror'].mean():+.2f}% (n={int((tr.night >= half).sum())})")
    print(f"one contract: total ${tr['pnl'].sum():+.0f}, mean ${tr['pnl'].mean():+.1f}, mean cost ${tr['cost'].mean():.0f}; calls {int((tr.right == 'C').sum())} puts {int((tr.right == 'P').sum())}")
    nightly = np.zeros(len(nights)); nightly[: nn] = x
    print(f"nightly Sharpe (zeros on no-trade nights): {nightly.mean() / nightly.std(ddof=1) * math.sqrt(252):.2f}")
