"""2022-2024 pipeline on Hugging Face trade bars (PREREG_2026-11-18_hf-2022-2024.md). Real EnsembleSpy rule, minute by minute.
Usage: hf_pipeline.py <year> [max_days]   -> hf_events_<year>.csv, hf_entries_<year>.csv   (read-only on inputs)"""
from __future__ import annotations

import sys
import time as _t
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True
WT = r"C:/Users/ZheZheng Xin/.gemini/antigravity/worktrees/0dte-workbench/read_github_repository"
sys.path.insert(0, WT)
import pandas as pd  # noqa: E402
import yaml  # noqa: E402
from core.decision import ensemble as E  # noqa: E402
from core.decision import rule  # noqa: E402

HERE = Path(__file__).parent
ET = ZoneInfo("America/New_York")
COMM = 0.65
year = int(sys.argv[1]); max_days = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
assert 2022 <= year <= 2024

block = yaml.safe_load(open(WT + "/agent/rule.yaml", encoding="utf-8"))["ensemble_spy"]
cfg = {"name": "ensemble_spy", "ensemble_spy": block}
model = E.load_model(); FEATS = list(model["features"])

s = pd.read_csv(HERE / "hf_stock_2021q4_2024.csv", dtype={"d": str, "hm": str})
s = s[(s.d >= f"{year - 1}-12-01") & (s.d <= f"{year}-12-31")]
days_all = sorted(s.d.unique())
bars_by_day = {}
for d, g in s.groupby("d"):
    g = g.sort_values("hm")
    bars_by_day[d] = [SimpleNamespace(start=datetime.strptime(f"{d} {hm}", "%Y-%m-%d %H:%M").replace(tzinfo=ET), hm=hm,
                                      open=Decimal(str(o)), high=Decimal(str(h)), low=Decimal(str(lo)), close=Decimal(str(c)))
                      for hm, o, h, lo, c in zip(g.hm, g.open, g.high, g.low, g.close)]
z = pd.read_csv(HERE / f"hf_0dte_{year}.csv", dtype={"d": str, "hm": str})
opt_days = sorted(z.d.unique())
print(year, "stock days", len([d for d in days_all if d.startswith(str(year))]), "option days", len(opt_days), flush=True)


def add(hm: str, k: int) -> str:
    t = int(hm[:2]) * 60 + int(hm[3:]) + k
    return f"{t // 60:02d}:{t % 60:02d}"


def ror(buy: float, sell: float) -> float:
    cost = (buy + 0.01) * 100 + COMM
    return ((max(0.0, sell - 0.01) * 100 - COMM) - cost) / cost * 100


events = []; entries = []; t0 = _t.time()
for n_done, day in enumerate(opt_days[:max_days]):
    zi = z[z.d == day]
    px = dict(zip(zip(zi.hm, zi.strike, zi.right), zi.close))
    i = days_all.index(day)
    hist = [b for d in days_all[max(0, i - int(block["history_sessions"])):i] for b in bars_by_day[d]]
    r = rule.from_data(cfg, "v"); r.warm(hist)
    today = bars_by_day[day]; done = []; entered = False

    def exit_px(label: str, k: float, rt: str):
        for back in (0, 1):                      # the bar ending at the exit time, else the one before it (<= 2 minutes old)
            v = px.get((add(label, 45 - back), k, rt))
            if v is not None:
                return v
        return None

    for b in today:
        done.append(b); now = b.start + timedelta(seconds=60); T = now.strftime("%H:%M")
        opts = []
        if "10:00" <= T <= "14:45":
            spot = float(b.close)
            for k in range(int(round(spot)) - 4, int(round(spot)) + 5):
                for rt in ("C", "P"):
                    c = px.get((b.hm, float(k), rt))          # the option bar ENDING at T (labelled T minus 1 minute)
                    if c is not None:
                        opts.append({"right": rt, "strike": float(k), "bid": max(0.0, c - 0.005), "ask": c + 0.005})
        snap = {"now": now.isoformat(timespec="seconds"), "bars": [[f"{x.start:%H:%M:%S}", x.open, x.high, x.low, x.close, 0] for x in done[-5:]],
                "underlying": {"mid": b.close}, "options": opts, "positions": []}
        a = r.decide(snap, "SPY")
        if block["entry_from"] <= T < block["entry_until"] and len(r.session_closes) >= 31:
            spot = float(r.session_closes[-1]); K = float(round(spot))
            cin = {rt: px.get((b.hm, K, rt)) for rt in ("C", "P")}
            cout = {rt: exit_px(b.hm, K, rt) for rt in ("C", "P")}
            rr = {rt: (ror(cin[rt], cout[rt]) if cin[rt] is not None and cout[rt] is not None and cin[rt] + 0.005 >= 0.25 else None) for rt in ("C", "P")}
            for right, _direction, is_rev, is_mom in r._bar_candidates:
                fmap = E.extract_features(r.state, snap, now, right, is_rev, is_mom, session_closes=[float(c) for c in r.session_closes])
                sc = E.score_vector([float(fmap[c]) for c in FEATS], model) if fmap is not None and all(c in fmap for c in FEATS) else None
                rec = dict(night=day, time_et=T, right=right, strike=K, spot=spot, score=sc, c_in=cin[right], c_out=cout[right],
                           ror=rr[right], ror_call=rr["C"], ror_put=rr["P"])
                if fmap:
                    rec.update(fmap)
                events.append(rec)
        if a["action"] == "enter" and not entered:
            entered = True; leg = a["enter"]["legs"][0]; k = float(leg["strike"]); rt = leg["right"]
            ci, co = px.get((b.hm, k, rt)), exit_px(b.hm, k, rt)
            cc, cp = (px.get((b.hm, k, "C")), exit_px(b.hm, k, "C")), (px.get((b.hm, k, "P")), exit_px(b.hm, k, "P"))
            entries.append(dict(night=day, time_et=T, right=rt, strike=k, spot=float(b.close), c_in=ci, c_out=co,
                                status="priced" if ci is not None and co is not None else "unpriced",
                                ror=ror(ci, co) if ci is not None and co is not None else None,
                                cost=(ci + 0.01) * 100 + COMM if ci is not None else None,
                                pnl=((max(0.0, co - 0.01) * 100 - COMM) - ((ci + 0.01) * 100 + COMM)) if ci is not None and co is not None else None,
                                ror_call=ror(*cc) if None not in cc else None, ror_put=ror(*cp) if None not in cp else None,
                                reason=str(a.get("reason") or a.get("rationale") or "")[:120]))
    if n_done % 10 == 0:
        print(day, "events", len(events), "entries", len(entries), round(_t.time() - t0), flush=True)

sfx = f"{year}" if max_days > 10**8 else f"{year}_test"
pd.DataFrame(events).to_csv(HERE / f"hf_events_{sfx}.csv", index=False)
pd.DataFrame(entries).to_csv(HERE / f"hf_entries_{sfx}.csv", index=False)
print("done", year, "days", min(len(opt_days), max_days), "events", len(events), "entries", len(entries), "seconds", round(_t.time() - t0))
