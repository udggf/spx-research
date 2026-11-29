"""The 15:00 and 15:30 short $2 butterfly again, valued three ways: at intrinsic from the 16:00 close (the SPX stand-in of the
price map), and closed in the market at the 15:59 and 16:00 books (what a SPY holder must do to carry nothing past the close)."""
import os
import numpy as np, pandas as pd
MM = os.path.expanduser("~/mm"); OPTD = f"{MM}/in/opra_0dte"
src = open(f"{MM}/zdte_price_map_v1.py").read()
ns = {}
exec(compile("import os, sys, json\nimport numpy as np\nimport pandas as pd\nOPTD=%r\nNS=392\nLOOKBACK=2\n" % OPTD + src[src.index("def load_day"):src.index("flags = pd.read_csv")], "fn", "exec"), ns)
load_day, quote, px = ns["load_day"], ns["quote"], ns["px"]
pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "close"]); pan["d"] = pan.d.astype(str)
PX = {d: g.set_index("m").close.to_dict() for d, g in pan.groupby("d")}
rows = []
for date in sorted(f[:-8] for f in os.listdir(OPTD) if f.endswith(".parquet")):
    D = load_day(date); pxd = PX.get(date)
    if D is None or pxd is None or 959 not in pxd:
        continue
    close = pxd[959]
    for T in (900, 930):
        S = pxd.get(T - 1)
        if S is None:
            continue
        K = int(round(S)); s = T + 1 - 570
        q = [quote(D, 0, K, s), quote(D, 1, K, s), quote(D, 0, K + 2, s), quote(D, 1, K - 2, s)]
        if any(x is None for x in q):
            continue
        for f in (1.0, 0.0):
            cred = px(q[0], False, f) + px(q[1], False, f) - px(q[2], True, f) - px(q[3], True, f)
            if cred < 0.05 or 2 - cred < 0.05:
                continue
            r = dict(date=date, T=T, f=f, year=int(date[:4]), cred=cred, intr=cred - min(abs(close - K), 2.0))
            for nm, xs in (("x1559", 959 - 570), ("x1600", 960 - 570)):
                e = [quote(D, 0, K, xs), quote(D, 1, K, xs), quote(D, 0, K + 2, xs), quote(D, 1, K - 2, xs)]
                if e[0] is None or e[1] is None:
                    r[nm] = np.nan; continue
                back = px(e[0], True, f) + px(e[1], True, f) - sum(px(x, False, f) if x is not None else 0.0 for x in e[2:])
                r[nm] = cred - min(max(back, 0.0), 2.0)
            rows.append(r)
R = pd.DataFrame(rows)
print("entry | fills | days | credit | settled at intrinsic (16:00 close) | closed at the 15:59 book | closed at the 16:00 book | years + (15:59 book)")
for (T, f), g in R.groupby(["T", "f"]):
    y = (g.groupby("year").x1559.mean() > 0).sum()
    print(f"{T // 60:02d}:{T % 60:02d} | {'spread crossed both ways' if f == 1 else 'middle prices'} | {len(g)} | {g.cred.mean() * 100:5.1f} | {g.intr.mean() * 100:+6.2f} | {g.x1559.mean() * 100:+6.2f} (n {g.x1559.notna().sum()}) | {g.x1600.mean() * 100:+6.2f} (n {g.x1600.notna().sum()}) | {y} of 8")
