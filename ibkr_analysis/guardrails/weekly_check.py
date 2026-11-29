"""Weekly trading check (local only): flags the habits that cost money in the owner's own record and shows what each cost.

Reads the IBKR fills the V.01 Dashboard imports (%LOCALAPPDATA%\\TradingDecisionWorkbench\\fupan\\fills.jsonl), groups them
into positions (flat -> flat per contract), and flags:
  OVERNIGHT   held past the trading day it was opened (options / futures; shares listed separately)
  ADDED_LOWER added to a long position below the first buy (or above it for a short) by more than 2%
  TRADE_3PLUS the third or later position opened that trading day
  AFTER_LOSS  opened after another position closed at a loss earlier the same trading day
  SPX_OFFHRS  SPX option opened outside 09:30-16:00 New York
  EXPIRED     option held to expiry and expired
  SIZE_JUMP   position size more than 2x the median of the previous 20 positions
  FADE        long SPX call / put bought against the move since the open AND against the day trend (VWAP), SPY chart (spy_chart.py)
  FADE_HELD   a FADE held 15 minutes or more (added 27 Nov 2026, forward test)
  SPX_HELD15  any SPX option position held 15 minutes or more, or still open (added 27 Nov 2026, forward test)
  WEEK_LIMIT  opened after that week's closed losses passed the limit = half of the previous 4 weeks' profit, or $1,000 when those
              4 weeks made nothing (added 27 Nov 2026 after the give-back weeks of Aug / Oct 2025; owner can change WEEK_LIMIT_FLOOR)
python -I weekly_check.py [fills.jsonl] [weeks_to_show]"""
import collections
import html
import json
import os
import sys
from datetime import datetime

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FILLS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("LOCALAPPDATA", ""), "TradingDecisionWorkbench", "fupan", "fills.jsonl")
WEEKS = int(sys.argv[2]) if len(sys.argv) > 2 else 8
HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL_TZ = "Australia/Brisbane"
FLAGS = ["OVERNIGHT", "ADDED_LOWER", "TRADE_3PLUS", "AFTER_LOSS", "SPX_OFFHRS", "EXPIRED", "SIZE_JUMP", "FADE", "FADE_HELD", "SPX_HELD15", "WEEK_LIMIT"]
WHY = {"OVERNIGHT": "held past the day it was opened", "ADDED_LOWER": "added to a losing position",
       "TRADE_3PLUS": "3rd+ position of the day", "AFTER_LOSS": "opened after a loss the same day",
       "SPX_OFFHRS": "SPX outside US market hours", "EXPIRED": "held to expiry", "SIZE_JUMP": "size > 2x usual",
       "FADE": "SPX bought against the day's move and trend", "FADE_HELD": "that fade held 15 min or more",
       "SPX_HELD15": "SPX option held 15 min or more",
       "WEEK_LIMIT": "opened after the week's loss limit was hit"}

rows = []
for line in open(FILLS, encoding="utf-8"):
    if not line.strip():
        continue
    f = json.loads(line)["fill"]
    if f["asset_category"] == "CASH":
        continue
    r = f["raw"]; fx = float(r.get("fxRateToBase") or 1.0)
    t = pd.Timestamp(datetime.strptime(f["date_time"], "%Y%m%d;%H%M%S")).tz_localize(LOCAL_TZ)
    rows.append(dict(conid=f["conid"], kind=f["asset_category"], tk=f["underlying"] or f["symbol"], sym=f["symbol"], t=t,
                     tdate=str(r.get("tradeDate") or t.strftime("%Y%m%d")), qty=float(f["quantity"]), px=float(f["price"]),
                     mult=float(f["multiplier"] or 1), fx=fx, oc=f["open_close"], code=f["codes"] or "",
                     pnl=float(f["fifo_pnl_realized"] or 0) * fx, exp=str(f["expiry"] or ""), right=f["put_call"] or "", strike=f["strike"]))
d = pd.DataFrame(rows).sort_values("t").reset_index(drop=True)

# ---- positions: flat -> flat per contract ----
pos = []
state = {}
for _, x in d.iterrows():
    s = state.get(x.conid)
    if s is None:
        s = state[x.conid] = dict(conid=x.conid, kind=x.kind, tk=x.tk, sym=x.sym, open_t=x.t, open_date=x.tdate, q=0.0,
                                  first_px=x.px, side=np.sign(x.qty), notional=0.0, pnl=0.0, added_lower=False, expired=False,
                                  exp=x.exp, right=x.right, strike=x.strike, max_q=0.0)
    if (x.oc == "O" or s["q"] == 0) and np.sign(x.qty) == s["side"]:
        if s["q"] != 0 and ((s["side"] > 0 and x.px < s["first_px"] * 0.98) or (s["side"] < 0 and x.px > s["first_px"] * 1.02)):
            s["added_lower"] = True
        s["notional"] += abs(x.qty * x.px * x.mult * x.fx)
    s["q"] += x.qty; s["max_q"] = max(s["max_q"], abs(s["q"])); s["pnl"] += x.pnl
    s["expired"] = s["expired"] or ("Ep" in x.code)
    if abs(s["q"]) < 1e-9:
        s.update(close_t=x.t, close_date=x.tdate, open_now=False); pos.append(s); del state[x.conid]
for s in state.values():
    s.update(close_t=pd.NaT, close_date="", open_now=True); pos.append(s)
P = pd.DataFrame(pos).sort_values("open_t").reset_index(drop=True)

# ---- flags ----
ny = P.open_t.dt.tz_convert("America/New_York"); mny = ny.dt.hour * 60 + ny.dt.minute
deriv = P.kind.isin(["OPT", "FOP", "FUT"])
P["OVERNIGHT"] = deriv & ((P.close_date > P.open_date) | P.open_now)
P["ADDED_LOWER"] = P.added_lower
P["SPX_OFFHRS"] = (P.tk == "SPX") & ((mny < 570) | (mny >= 960))
P["EXPIRED"] = P.expired
med = P.notional.rolling(20, min_periods=5).median().shift(1)
P["SIZE_JUMP"] = P.notional > 2 * med
P["TRADE_3PLUS"] = False; P["AFTER_LOSS"] = False
for day, g in P.groupby("open_date"):
    for n, (k, y) in enumerate(g.sort_values("open_t").iterrows()):
        P.at[k, "TRADE_3PLUS"] = n >= 2
        earlier_loss = P[(P.close_date == day) & (P.close_t < y.open_t) & (P.pnl < 0)]
        P.at[k, "AFTER_LOSS"] = len(earlier_loss) > 0
# FADE / FADE_HELD (owner 27 Nov "Yes to test it out"; PREREG_2026-11-27_owner-trades-chart-tags_v1.md): long SPX calls / puts only
spx_long = (P.tk == "SPX") & (P.kind == "OPT") & (P.side > 0) & P.right.isin(["C", "P"])
P["FADE"] = False; P["FADE_HELD"] = False; P["NO_CHART"] = False
if spx_long.any():
    sys.path.insert(0, HERE); from spy_chart import fade_flags  # noqa: E402
    fz = fade_flags(P.loc[spx_long, ["open_t"]].rename(columns={"open_t": "t"}).assign(dr=np.where(P.loc[spx_long, "right"] == "C", 1, -1)))
    P.loc[fz.index, "FADE"] = fz.fillna(False).astype(bool); P.loc[fz.index, "NO_CHART"] = fz.isna()
    held_min = (P.close_t - P.open_t).dt.total_seconds() / 60
    P["FADE_HELD"] = P.FADE & ((held_min >= 15) | P.open_now)
P["SPX_HELD15"] = (P.tk == "SPX") & (P.kind == "OPT") & ((((P.close_t - P.open_t).dt.total_seconds() / 60) >= 15) | P.open_now)
WEEK_LIMIT_FLOOR = 1000.0
P["cweek"] = P.close_t.dt.tz_localize(None).dt.to_period("W-SUN").dt.start_time
_wk = P[~P.open_now].groupby("cweek").pnl.sum()
_ow = P.open_t.dt.tz_localize(None).dt.to_period("W-SUN").dt.start_time
P["WEEK_LIMIT"] = False; P["week_limit_usd"] = np.nan
for k in P.index:
    w = _ow[k]; prior = _wk[(_wk.index < w) & (_wk.index >= w - pd.Timedelta(weeks=4))].sum()
    lim = 0.5 * prior if prior > 0 else WEEK_LIMIT_FLOOR
    run = P.pnl[(P.cweek == w) & (P.close_t < P.open_t[k])].sum()
    P.at[k, "week_limit_usd"] = lim; P.at[k, "WEEK_LIMIT"] = bool(run < -lim)
P["flaglist"] = P[FLAGS].apply(lambda r: [f for f in FLAGS if r[f]], axis=1)
P["clean"] = P["flaglist"].map(len) == 0
P["week"] = P.open_t.dt.tz_localize(None).dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")


def money(v):
    return f"{'+' if v > 0 else '−' if v < 0 else ''}${abs(v):,.0f}"


def cls(v):
    return "pos" if v > 0 else "neg" if v < 0 else ""


closed = P[~P.open_now]
lines = []
weeks = sorted(P.week.unique())[-WEEKS:]
this = weeks[-1] if weeks else None
W = closed[closed.week == this]
print(f"Weekly trading check - week starting {this} (Brisbane)")
print(f"  positions closed {len(W)} | P&L {money(W.pnl.sum())} | rule-following {int(W.clean.sum())} ({money(W[W.clean].pnl.sum())}) | "
      f"with a flag {int((~W.clean).sum())} ({money(W[~W.clean].pnl.sum())})")
for f in FLAGS:
    g = W[W[f]]
    if len(g):
        print(f"    {f:12s} {len(g):3d} positions, {money(g.pnl.sum())}  ({WHY[f]})")
openp = P[P.open_now]
if len(openp):
    print(f"  STILL OPEN: {len(openp)} positions, oldest opened {openp.open_t.min():%Y-%m-%d %H:%M}")

# ---- page ----
def week_table():
    out = ['<table><thead><tr><th>Week (Mon)</th><th class="n">Positions</th><th class="n">P&amp;L</th><th class="n">Rule-following</th>'
           '<th class="n">Flagged</th><th class="n">Cost of flagged</th></tr></thead><tbody>']
    for w in weeks:
        g = closed[closed.week == w]
        out.append(f'<tr><td>{w}</td><td class="n">{len(g)}</td><td class="n {cls(g.pnl.sum())}">{money(g.pnl.sum())}</td>'
                   f'<td class="n {cls(g[g.clean].pnl.sum())}">{int(g.clean.sum())} · {money(g[g.clean].pnl.sum())}</td>'
                   f'<td class="n">{int((~g.clean).sum())}</td><td class="n {cls(g[~g.clean].pnl.sum())}">{money(g[~g.clean].pnl.sum())}</td></tr>')
    out.append("</tbody></table>")
    return "".join(out)


def flag_table(df, title):
    out = [f"<h3>{title}</h3>", '<table><thead><tr><th>Habit</th><th class="n">Positions</th><th class="n">Their P&amp;L</th>'
           '<th class="n">Avg</th><th class="n">Win %</th></tr></thead><tbody>']
    for f in FLAGS:
        g = df[df[f]]
        if len(g):
            out.append(f'<tr><td>{WHY[f]}</td><td class="n">{len(g)}</td><td class="n {cls(g.pnl.sum())}">{money(g.pnl.sum())}</td>'
                       f'<td class="n">{money(g.pnl.mean())}</td><td class="n">{100 * (g.pnl > 0).mean():.0f}</td></tr>')
    c = df[df.clean]
    out.append(f'<tr class="tot"><td>no flags (rule-following)</td><td class="n">{len(c)}</td><td class="n {cls(c.pnl.sum())}">{money(c.pnl.sum())}</td>'
               f'<td class="n">{money(c.pnl.mean()) if len(c) else ""}</td><td class="n">{100 * (c.pnl > 0).mean() if len(c) else 0:.0f}</td></tr>')
    out.append("</tbody></table><p class='sub'>A position can carry several flags, so the rows overlap.</p>")
    return "".join(out)


def trades_table(df):
    out = ['<table><thead><tr><th>Opened (Brisbane)</th><th>Ticker</th><th>Contract</th><th class="n">Size</th><th>Held</th>'
           '<th class="n">P&amp;L</th><th>Flags</th></tr></thead><tbody>']
    for _, y in df.sort_values("open_t", ascending=False).iterrows():
        held = "open" if y.open_now else (lambda m: f"{m:.0f} min" if m < 120 else f"{m / 60:.1f} h" if m < 2880 else f"{m / 1440:.1f} d")(
            (y.close_t - y.open_t).total_seconds() / 60)
        con = f"{y.exp[2:]} {y.right} {y.strike:g}" if y.kind in ("OPT", "FOP") else y.sym
        fl = ", ".join(WHY[f] for f in y.flaglist) if y.flaglist else "—"
        out.append(f'<tr><td>{y.open_t:%Y-%m-%d %H:%M}</td><td>{html.escape(str(y.tk))}</td><td>{html.escape(str(con))}</td>'
                   f'<td class="n">{y.max_q:g}</td><td>{held}</td><td class="n {cls(y.pnl)}">{money(y.pnl)}</td>'
                   f'<td class="{"flag" if y.flaglist else ""}">{fl}</td></tr>')
    out.append("</tbody></table>")
    return "".join(out)


cur = P[P.week == this]
page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Weekly Trading Check</title><style>
:root{{--bg:#fbfaf8;--fg:#1d1c1a;--mut:#6b675f;--line:#e4e0d8;--pos:#1f7a4a;--neg:#b2392b;--head:#f1eee8;--flag:#9a5b00}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1918;--fg:#ecebe7;--mut:#a29d93;--line:#34322e;--pos:#5cc48b;--neg:#ef7a6b;--head:#24221f;--flag:#e0a650}}}}
body{{background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,Segoe UI,sans-serif;margin:0 auto;max-width:1100px;padding:24px 16px}}
h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:18px;margin:26px 0 8px}} h3{{font-size:15px;margin:18px 0 6px}}
.sub{{color:var(--mut);font-size:13px}} table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;margin-bottom:6px}}
th,td{{padding:4px 8px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}} th{{background:var(--head);font-size:12px}}
.n{{text-align:right}} .pos{{color:var(--pos)}} .neg{{color:var(--neg)}} .flag{{color:var(--flag);white-space:normal}} .tot td{{font-weight:600}}
.wrap{{overflow-x:auto}}
</style></head><body><h1>Weekly trading check</h1>
<div class="sub">Built {pd.Timestamp.now(tz=LOCAL_TZ):%Y-%m-%d %H:%M} from the IBKR fills your dashboard imported (latest fill {d.t.max():%Y-%m-%d %H:%M}).
P&amp;L in USD after commissions. Local file only.</div>
<h2>This week (from {this})</h2><div class="wrap">{flag_table(cur[~cur.open_now], "Habits this week")}</div>
<h3>Positions this week</h3><div class="wrap">{trades_table(cur)}</div>
<h2>Last {len(weeks)} weeks</h2><div class="wrap">{week_table()}</div>
<h2>All time</h2><div class="wrap">{flag_table(closed, "What each habit has cost since " + f"{P.open_t.min():%b %Y}")}</div>
</body></html>"""
out = os.path.join(HERE, "weekly_check.html")
open(out, "w", encoding="utf-8").write(page)
print("page:", out)
