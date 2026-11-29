"""Check on the 15:00 / 15:30 lead: how much premium is STILL in the SPY straddle in the last minutes? SPY options can be exercised
on news after the 16:00 close (until 17:30); SPX options settle at the close. Whatever a SPY straddle is still 'too dear' by at
15:59 is premium an SPX option would not carry."""
import os, sys
import numpy as np, pandas as pd
sys.argv = ["x", os.path.expanduser("~/mm"), "--check", "0"]
MM = os.path.expanduser("~/mm"); OPTD = f"{MM}/in/opra_0dte"; NS = 392; LOOKBACK = 2
src = open(f"{MM}/zdte_price_map_v1.py").read().split("flags = pd.read_csv")[0].replace("LOOKBACK = 5", "LOOKBACK = 2")
exec(compile(src.split('MM = os.path.expanduser')[0] + "\n" + "def _noop(): pass\n", "hdr", "exec"))
ns = {}
exec(compile("import os, sys, json\nimport numpy as np\nimport pandas as pd\nOPTD=%r\nNS=392\nLOOKBACK=2\n" % OPTD + src[src.index("def load_day"):], "fn", "exec"), ns)
load_day, quote = ns["load_day"], ns["quote"]
pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "close"]); pan["d"] = pan.d.astype(str)
PX = {d: g.set_index("m").close.to_dict() for d, g in pan.groupby("d")}
days = sorted(f[:-8] for f in os.listdir(OPTD) if f.endswith(".parquet"))
rows = []
for date in days:
    D = load_day(date); pxd = PX.get(date)
    if D is None or pxd is None or 959 not in pxd:
        continue
    close = pxd[959]
    for T in (900, 930, 945, 955, 958, 959, 960):                 # stamp = T (the book AT that time), no one-minute delay here
        S = pxd.get(T - 1)
        if S is None:
            continue
        K = int(round(S)); c, p = quote(D, 0, K, T - 570), quote(D, 1, K, T - 570)
        if c is None or p is None:
            continue
        mid = 0.5 * (c[0] + c[1]) + 0.5 * (p[0] + p[1]); bid = c[0] + p[0]; ask = c[1] + p[1]
        rows.append(dict(date=date, T=T, year=int(date[:4]), mid=mid, bid=bid, ask=ask, intr=abs(close - K), now_intr=abs(S - K)))
R = pd.DataFrame(rows)
print("book time | days | straddle mid | bid | ask | intrinsic at that moment | value at the 16:00 close | mid minus close value | bid minus close value | years mid>close value")
for T, g in R.groupby("T"):
    y = (g.assign(x=g.mid - g.intr).groupby("year").x.mean() > 0).sum()
    print(f"{T // 60:02d}:{T % 60:02d} | {len(g):4d} | {g.mid.mean() * 100:6.1f} | {g.bid.mean() * 100:6.1f} | {g.ask.mean() * 100:6.1f} | {g.now_intr.mean() * 100:6.1f} | {g.intr.mean() * 100:6.1f} | "
          f"{(g.mid - g.intr).mean() * 100:+6.2f} | {(g.bid - g.intr).mean() * 100:+6.2f} | {y} of {g.year.nunique()}")
