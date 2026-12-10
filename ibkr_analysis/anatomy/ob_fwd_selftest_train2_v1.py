#!/usr/bin/env python3
"""Self-test of the forward option book wrapper on made-up rows in a temp folder (review 8 Dec 2026, item 2 findings 3, 4, 5, 7). No network, no spend, touches nothing real."""
import json, os, sys, tempfile
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ob_fwd_options_train2_v1 as W
tmp = tempfile.mkdtemp(); hb, dia, spy = (os.path.join(tmp, n) for n in ("hb.csv", "dia.csv", "spy.parquet")); D = 20300102
W.OB = os.path.join(tmp, "ob"); W.HOURS = os.path.join(W.OB, "ob_hours.csv"); W.SPY = spy; W.SRC = ((hb, "U2", "spy1", "spy2"), (dia, "D2", "dia1", "dia2")); assert (W.M.CAP_TOTAL, W.M.CAP_RUN) == (0.10, 0.05)
pd.DataFrame(dict(d=[D, D, D], t=[635, 755, 755], U2=[0, 1, 1])).to_csv(hb, index=False); pd.DataFrame(dict(d=[D], t=[695], D2=[0])).to_csv(dia, index=False)
pd.DataFrame(dict(date=["2030-01-02"] * 2, m=[636, 756], close=[500.0, 501.0])).to_parquet(spy)
h = W.hours(); assert len(h) == 2 and W.NOBAR == [(D, 695)], (h, W.NOBAR); assert list(h.entry) == [500.0, 501.0] and list(h.spy2) == [0, 1] and list(h.dia1) == [0, 0]
assert len(pd.read_csv(os.path.join(W.OB, "hc_trades.csv"))) == 2
# second run: DIA now also has 635 (2 points), the 695 bar has arrived, the stored 635 bar "changed": flags follow, the listed entry does not
pd.DataFrame(dict(d=[D, D], t=[695, 635], D2=[0, 1])).to_csv(dia, index=False); pd.DataFrame(dict(date=["2030-01-02"] * 3, m=[636, 696, 756], close=[999.0, 500.5, 501.0])).to_parquet(spy)
h = W.hours().set_index("t"); assert len(h) == 3 and W.NOBAR == []; assert h.entry[635] == 500.0 and h.dia1[635] == 1 and h.dia2[635] == 1 and h.spy1[635] == 1 and h.spy1[695] == 0 and h.entry[695] == 500.5
# look: 635 priced +10%, 695 exit missing (counts at zero), 755 still waiting -> part 4 is read up to 635 only
assert W.read() is None
pd.DataFrame([dict(d=D, t=635, why="", ITM=10.0, ITM_at0=10.0, ITM_usd=50.0, ITM_ask=5.0), dict(d=D, t=695, why="", ITM=np.nan, ITM_at0=-100.26, ITM_usd=np.nan, ITM_ask=5.0, ITM_miss="exit")]).reindex(columns=W.M.COLS).to_csv(os.path.join(W.OB, "hc_options.csv"), index=False)
G = tuple((nm, f, 1, 2) for nm, f, a, b in W.GROUPS); o = W.read(G); k = [g[0] for g in G]
assert o[k[0]]["listed"] == 2 and o[k[0]]["settled"] == 1 and o[k[0]]["priced"] == 1 and o[k[0]]["ITM_pct"] == 10.0, o[k[0]]
assert o[k[3]]["priced"] == 1 and o[k[3]]["ITM_pct"] == -100.26 and o[k[3]]["exits_missing"] == 1 and abs(o[k[3]]["usd"] - (-501.3)) < 1e-9, o[k[3]]
# an earlier hour priced late must not change a group already read: the keys were fixed at the first look
Hh = pd.read_csv(W.HOURS); Hh = pd.concat([pd.DataFrame([dict(d=D - 1, t=635, spy1=1, spy2=0, dia1=0, dia2=0, entry=499.0)]), Hh], ignore_index=True); Hh.to_csv(W.HOURS, index=False)
Pp = pd.read_csv(os.path.join(W.OB, "hc_options.csv")); Pp = pd.concat([pd.DataFrame([dict(d=D - 1, t=635, ITM=-50.0, ITM_at0=-50.0, ITM_usd=-250.0, ITM_ask=5.0)]), Pp], ignore_index=True).reindex(columns=W.M.COLS); Pp.to_csv(os.path.join(W.OB, "hc_options.csv"), index=False)
G5 = tuple((nm, f, 1, 5) for nm, f, a, b in W.GROUPS); o = W.read(G5); assert o[k[0]]["ITM_pct"] == 10.0 and o[k[0]]["priced"] == 2 and o[k[0]]["read_on_first"] == 1, o[k[0]]
assert all("ITM_pct" not in v for v in W.read().values())                                    # under the real counts nothing is shown
sp = os.path.join(W.OB, "hc_options_summary.json"); W.M.save(sp, dict(rows=2, ITM_pct=5.0, usd=3.0, win_pct=50, ATM_pct=1.0, ITM_exit_missing_at_zero=-1.0)); assert json.load(open(sp)) == dict(rows=2)
print("SELFTEST PASS", tmp)
