"""All of the owner's IBKR trades as one local page, grouped by ticker -> year -> month (local only).
python -I build_trades_page.py <fills.jsonl>  -> trades_by_ticker.html + trades_all.csv"""
import collections
import html
import json
import sys
from datetime import datetime

import pandas as pd

rows = []
for l in open(sys.argv[1], encoding="utf-8"):
    if not l.strip():
        continue
    f = json.loads(l)["fill"]
    r = f["raw"]
    t = pd.Timestamp(datetime.strptime(f["date_time"], "%Y%m%d;%H%M%S")).tz_localize("Australia/Brisbane")
    rows.append(dict(kindc=f["asset_category"], und=(f["underlying"] or f["symbol"]), sym=f["symbol"], conid=f["conid"], t=t,
                     qty=float(f["quantity"]), px=float(f["price"]), oc=f["open_close"], right=f["put_call"] or "",
                     strike=f["strike"], exp=str(f["expiry"] or ""), cur=f["currency"], fx=float(r.get("fxRateToBase") or 1.0),
                     pnl=float(f["fifo_pnl_realized"] or 0) * float(r.get("fxRateToBase") or 1.0),
                     comm=float(f["commission"] or 0) * float(r.get("fxRateToBase") or 1.0), code=f["codes"] or ""))
d = pd.DataFrame(rows).sort_values("t")
fx = d[d["kindc"] == "CASH"]
d = d[d["kindc"] != "CASH"]

lots = collections.defaultdict(collections.deque); out = []
for _, x in d.iterrows():
    if x.oc == "O" or (x.oc not in ("C",) and not lots[x.conid]):
        lots[x.conid].append([x.qty, x.t, x.px]); continue
    rem = abs(x.qty)
    while rem > 1e-9 and lots[x.conid]:
        lot = lots[x.conid][0]; take = min(rem, abs(lot[0])); sh = take / abs(x.qty)
        ny = lot[1].tz_convert("America/New_York")
        mins = (x.t - lot[1]).total_seconds() / 60
        if x.kindc in ("OPT", "FOP"):
            contract = f"{x.exp[2:]} {x.right} {x.strike:g}"
            dte = (pd.Timestamp(x.exp).date() - lot[1].date()).days if x.exp else ""
        else:
            contract = f"{x.sym}" + (f" (exp {x.exp[2:]})" if x.exp else ""); dte = ""
        out.append(dict(ticker=x.und, kind=x.kindc, year=lot[1].year, month=lot[1].strftime("%Y-%m"),
                        opened_brisbane=lot[1].strftime("%Y-%m-%d %H:%M"), ny=ny.strftime("%a %d %b %H:%M"), contract=contract,
                        dte=dte, side="buy" if lot[0] > 0 else "sell", qty=round(take, 4), cur=x.cur, px_in=lot[2], px_out=x.px,
                        held=(f"{mins:.0f} min" if mins < 120 else f"{mins / 60:.1f} h" if mins < 2880 else f"{mins / 1440:.1f} d"),
                        pnl_usd=round(x.pnl * sh, 2), note="expired" if "Ep" in x.code else ("assigned/exercised" if ("A" in x.code or "Ex" in x.code) else "")))
        lot[0] -= (1 if lot[0] > 0 else -1) * take; rem -= take
        if abs(lot[0]) < 1e-9:
            lots[x.conid].popleft()
T = pd.DataFrame(out)
T.to_csv("trades_all.csv", index=False)
open_lots = [(c, l) for c, q in lots.items() for l in q]


def money(v):
    return f"{'+' if v > 0 else '−' if v < 0 else ''}${abs(v):,.0f}"


KIND = {"OPT": "options", "STK": "shares", "FUT": "futures", "FOP": "futures options"}
order = T.groupby("ticker")["pnl_usd"].sum().sort_values()
idx = ['<table class="idx"><thead><tr><th>Ticker</th><th>Type</th><th class="n">Trades</th><th class="n">Win %</th><th class="n">P&amp;L (USD)</th></tr></thead><tbody>']
body = []
for tk in order.index:
    g = T[T["ticker"] == tk]; tot = g["pnl_usd"].sum(); w = (g["pnl_usd"] > 0).mean() * 100
    kinds = ", ".join(sorted({KIND.get(k, k) for k in g["kind"]}))
    cls = "pos" if tot > 0 else "neg" if tot < 0 else ""
    idx.append(f'<tr><td><a href="#t-{html.escape(tk)}">{html.escape(tk)}</a></td><td>{kinds}</td><td class="n">{len(g)}</td>'
               f'<td class="n">{w:.0f}</td><td class="n {cls}">{money(tot)}</td></tr>')
    body.append(f'<details id="t-{html.escape(tk)}"><summary><b>{html.escape(tk)}</b> <span class="sub">{kinds} · {len(g)} trades · '
                f'{w:.0f}% winners · <span class="{cls}">{money(tot)}</span></span></summary>')
    for y, gy in g.groupby("year"):
        body.append(f'<h3>{y} <span class="sub">{len(gy)} trades · {money(gy["pnl_usd"].sum())}</span></h3>')
        body.append('<div class="wrap"><table><thead><tr><th>Opened (Brisbane)</th><th>New York</th><th>Contract</th><th class="n">DTE</th>'
                    '<th>Side</th><th class="n">Qty</th><th class="n">In</th><th class="n">Out</th><th>Cur</th><th class="n">Held</th>'
                    '<th class="n">P&amp;L USD</th><th>Note</th></tr></thead><tbody>')
        for _, r in gy.iterrows():
            c = "pos" if r.pnl_usd > 0 else "neg" if r.pnl_usd < 0 else ""
            body.append(f'<tr><td>{r.opened_brisbane}</td><td>{r.ny}</td><td>{html.escape(str(r.contract))}</td><td class="n">{r.dte}</td>'
                        f'<td>{r.side}</td><td class="n">{r.qty:g}</td><td class="n">{r.px_in:,.2f}</td><td class="n">{r.px_out:,.2f}</td>'
                        f'<td>{r.cur}</td><td class="n">{r.held}</td><td class="n {c}">{money(r.pnl_usd)}</td><td>{r.note}</td></tr>')
        body.append("</tbody></table></div>")
    body.append("</details>")
idx.append("</tbody></table>")
fxs = fx.groupby("und").agg(n=("qty", "size")).reset_index()
fx_line = ", ".join(f"{r.und} ×{r.n}" for r in fxs.itertuples())
page = f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Trades by Ticker</title><style>
:root{{--bg:#fbfaf8;--fg:#1d1c1a;--mut:#6b675f;--line:#e4e0d8;--pos:#1f7a4a;--neg:#b2392b;--head:#f1eee8;--card:#fff}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1918;--fg:#ecebe7;--mut:#a29d93;--line:#34322e;--pos:#5cc48b;--neg:#ef7a6b;--head:#24221f;--card:#211f1d}}}}
body{{background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,Segoe UI,sans-serif;margin:0 auto;max-width:1200px;padding:24px 16px}}
h1{{font-size:22px;margin:0 0 4px}} h3{{margin:14px 0 6px;font-size:15px}} a{{color:inherit}}
.sub{{color:var(--mut);font-weight:400;font-size:13px}} .wrap{{overflow-x:auto}}
details{{background:var(--card);border:1px solid var(--line);border-radius:8px;margin:8px 0;padding:8px 12px}} summary{{cursor:pointer;font-size:15px}}
table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}} th,td{{padding:4px 8px;border-bottom:1px solid var(--line);white-space:nowrap;text-align:left}}
th{{background:var(--head);font-weight:600;font-size:12px}} .n{{text-align:right}} .pos{{color:var(--pos)}} .neg{{color:var(--neg)}}
table.idx{{width:auto;margin:14px 0 18px}}
</style></head><body><h1>All trades, by ticker</h1>
<div class="sub">{len(T)} closed pieces (partial fills split), {T.opened_brisbane.min()[:10]} to {T.opened_brisbane.max()[:10]} ·
total {money(T.pnl_usd.sum())} after commissions, in USD at IBKR's own FX rates (prices in each market's currency) ·
open positions not shown: {len(open_lots)} · currency conversions (no P&amp;L) not listed: {fx_line}. Local file only. Click a ticker to expand.</div>
{''.join(idx)}{''.join(body)}</body></html>"""
open("trades_by_ticker.html", "w", encoding="utf-8").write(page)
print(order.round(0).to_string())
print("total", round(T.pnl_usd.sum()), "| pieces", len(T), "| open lots", len(open_lots))
