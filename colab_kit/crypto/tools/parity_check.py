"""Weekly parity check: does the train2 paper trader do what the backtest assumes? (paper only, read-only on its state)

Run on train2 from ~/crypto_perp_cta_live:
    /home/replay/venv/bin/python parity_check.py            # report to stdout + parity/ files
Checks, on every 4H bar the paper trader processed:
  1. Coverage: no missing or late bars (each bar should be processed once, ~2 min after it closes).
  2. Replay: re-fetch the same closed bars from Binance, recompute the targets with the package's own code on the same
     480-bar window, step a fresh paper engine, and compare orders, weights and equity with what the trader recorded.
  3. Backtest view: the same targets on a long history (1,500 bars, as the 2021-26 backtest sees them), so the effect of
     the live 480-bar window is measured.
  4. Funding: the trader charges the latest quoted 8H rate x bars elapsed; compare with Binance's settled funding
     events for the positions actually held.
Verdict OK / WARN / FAIL. Writes parity/parity_report_<UTC date>.txt and appends one line to parity/parity.log.
Public Binance endpoints only (no keys).
"""
import csv
import json
import os
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from crypto_perp_cta.config import CTAConfig  # noqa: E402
from crypto_perp_cta.paper_engine import PaperPortfolio  # noqa: E402
from crypto_perp_cta.signals import compute_latest_targets  # noqa: E402

STATE = os.path.join(HERE, "state")
OUT = os.path.join(HERE, "parity")
H4 = 14400
# Must match the crontab line of the paper trader
CFG = CTAConfig(initial_equity_usd=2000.0, target_vol=0.25, fee_bps=8.0, deadband=0.10)
LONG_BARS = 1500


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "cta-parity/1.0"})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode())
        except Exception:
            if i == 3:
                raise
            time.sleep(2 + 3 * i)


def klines(sym, start_s, end_s):
    rows, t = [], start_s * 1000
    while t <= end_s * 1000:
        raw = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval=4h&startTime={t}&limit=1500")
        if not raw:
            break
        for r in raw:
            if int(r[6]) < time.time() * 1000:  # closed bars only
                rows.append({"ts": int(r[0]) // 1000, "open": float(r[1]), "high": float(r[2]), "low": float(r[3]),
                             "close": float(r[4]), "volume": float(r[5])})
        t = int(raw[-1][0]) + H4 * 1000
        if len(raw) < 1500:
            break
    df = pd.DataFrame(rows).drop_duplicates("ts").set_index("ts").sort_index()
    return df[df.index <= end_s]


def funding_events(sym, start_s):
    out, t = [], start_s * 1000
    while True:
        raw = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={t}&limit=1000")
        if not raw:
            break
        out += [(int(r["fundingTime"]) // 1000, float(r["fundingRate"]),
                 float(r["markPrice"]) if r.get("markPrice") not in (None, "") else np.nan) for r in raw]
        if len(raw) < 1000:
            break
        t = int(raw[-1]["fundingTime"]) + 1
    return out


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    now = int(time.time())
    eq_rows = read_csv(os.path.join(STATE, "equity_curve.csv"))
    tr_rows = read_csv(os.path.join(STATE, "trades.csv"))
    st = json.load(open(os.path.join(STATE, "portfolio_state.json")))
    lines, warn, fail = [], [], []
    say = lines.append
    if not eq_rows:
        print("No processed bars yet.")
        return
    bars_done = [int(r["bar_ts"]) for r in eq_rows]
    first, last = bars_done[0], bars_done[-1]
    fmt = lambda s: datetime.fromtimestamp(s, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    say(f"3-Pillar paper parity check, run {fmt(now)}; bars processed {len(bars_done)} ({fmt(first)} .. {fmt(last)})")

    # 1. coverage and lateness
    expected = list(range(first, last + 1, H4))
    missing = sorted(set(expected) - set(bars_done))
    dup = len(bars_done) - len(set(bars_done))
    newest_closed = (now // H4) * H4 - H4  # open time of the newest closed bar
    behind = (newest_closed - last) // H4
    say(f"1. Coverage: expected {len(expected)}, missing {len(missing)}, duplicates {dup}, newest closed bar not yet "
        f"processed: {max(0, behind)}")
    if missing:
        warn.append(f"{len(missing)} missing bars (first {fmt(missing[0])})")
    if dup:
        fail.append(f"{dup} duplicated bars")
    if behind >= 2 or (behind == 1 and now - (newest_closed + H4) > 30 * 60):
        fail.append(f"trader is {behind} bar(s) behind (cron not running?)")

    # 2./3. replay on the same bars
    syms = CFG.symbols
    start = first - (LONG_BARS + 5) * H4
    data = {s: klines(s, start, last) for s in syms}
    fund = {s: funding_events(s, first - 8 * 3600) for s in syms}
    tmp = tempfile.mkdtemp(prefix="cta_parity_")
    rep = PaperPortfolio(CTAConfig(**{**CFG.__dict__, "state_dir": tmp}), tmp)
    rep_long = PaperPortfolio(CTAConfig(**{**CFG.__dict__, "state_dir": tmp + "_long"}), tmp)
    max_wdiff, max_long_diff, ord_mismatch = 0.0, 0.0, 0
    actual_orders = {}
    for r in tr_rows:
        actual_orders.setdefault(int(r["bar_ts"]), {})[r["symbol"]] = float(r["new_weight"])
    eq_actual = {int(r["bar_ts"]): float(r["equity_usd"]) for r in eq_rows}
    worst_eq = 0.0
    for b in bars_done:
        win = {s: data[s][data[s].index <= b].iloc[-CFG.warmup_bars:] for s in syms}
        win_long = {s: data[s][data[s].index <= b].iloc[-LONG_BARS:] for s in syms}
        ts, tg = compute_latest_targets(win, CFG)
        _, tg_long = compute_latest_targets(win_long, CFG)
        if ts != b:
            fail.append(f"bar {fmt(b)} not found in re-fetched data (latest {fmt(ts)})")
            continue
        fmap = {}
        for s in syms:  # latest settled rate known when the trader ran (~2 min after the bar closed)
            ev = [r for (t, r, _) in fund[s] if t <= b + H4 + 120]
            fmap[s] = ev[-1] if ev else 0.0001
        res = rep.step(b, tg, fmap, source="replay")
        rep_long.step(b, tg_long, fmap, source="replay_long")
        mine = {o["symbol"]: o["new_weight"] for o in res["orders"]}
        theirs = actual_orders.get(b, {})
        if set(mine) != set(theirs):
            ord_mismatch += 1
        for s in set(mine) & set(theirs):
            max_wdiff = max(max_wdiff, abs(mine[s] - theirs[s]))
        max_long_diff = max(max_long_diff, max(abs(tg[s]["target_weight"] - tg_long[s]["target_weight"]) for s in syms))
        if b in eq_actual and eq_actual[b] > 0:
            worst_eq = max(worst_eq, abs(rep.state["equity_usd"] / eq_actual[b] - 1))
    say(f"2. Replay (same 480-bar window): order sets differ on {ord_mismatch} bar(s); max new-weight difference "
        f"{max_wdiff:.4f}; max equity difference {worst_eq:.3%}")
    if ord_mismatch or max_wdiff > 0.01:
        fail.append("replay does not reproduce the recorded orders")
    elif worst_eq > 0.0025:
        warn.append(f"replay equity differs by {worst_eq:.2%} (funding rate quotes differ)")
    say(f"3. Backtest view (1,500-bar history): max target difference vs the live window {max_long_diff:.4f}; "
        f"equity live-window ${rep.state['equity_usd']:,.2f} vs long-history ${rep_long.state['equity_usd']:,.2f}")
    if max_long_diff > 0.05:
        warn.append(f"live 480-bar window moves targets by up to {max_long_diff:.3f} vs the backtest's full history")

    # 4. funding: settled events vs the trader's approximation. The trader charges funding for the bars elapsed when it
    # processes the next bar, so only events up to the close of the last processed bar are comparable.
    qty = {s: 0.0 for s in syms}
    held = []  # (from_time, qty dict copy)
    tr_by_bar = {}
    for r in tr_rows:
        tr_by_bar.setdefault(int(r["bar_ts"]), []).append(r)
    for b in bars_done:
        for r in tr_by_bar.get(b, []):
            qty[r["symbol"]] += float(r["delta_qty"])
        held.append((b + H4, dict(qty)))  # rebalanced when bar b closed
    true_cost = 0.0
    for s in syms:
        for (t, rate, mark) in fund[s]:
            if t <= first + H4 or t > last + H4:
                continue
            q = [h for (t0, h) in held if t0 < t]  # a rebalance at a bar close happens just after that close
            if not q:
                continue
            px = mark if np.isfinite(mark) else float(data[s]["close"].iloc[-1])
            true_cost += q[-1][s] * px * rate
    paper_cost = float(st.get("cumulative_funding_usd", 0.0))
    say(f"4. Funding: trader charged ${paper_cost:+.2f}; Binance settled events on the same positions ${true_cost:+.2f} "
        f"(positive = paid)")
    if abs(paper_cost - true_cost) > max(1.0, 0.25 * abs(true_cost)):
        warn.append(f"funding approximation off by ${paper_cost - true_cost:+.2f}")

    eq0 = st["initial_equity_usd"]
    say(f"Paper equity ${st['equity_usd']:,.2f} ({st['equity_usd'] / eq0 - 1:+.2%}), max drawdown "
        f"{st['max_drawdown_pct']:.2f}%, orders {st['n_trades']}, fees ${st['cumulative_fees_usd']:.2f}")
    verdict = "FAIL" if fail else "WARN" if warn else "OK"
    say(f"VERDICT: {verdict}" + ("" if verdict == "OK" else " | " + "; ".join(fail + warn)))

    os.makedirs(OUT, exist_ok=True)
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with open(os.path.join(OUT, f"parity_report_{day}.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(OUT, "parity.log"), "a") as f:
        f.write(f"{fmt(now)} | bars {len(bars_done)} | equity {st['equity_usd']:.2f} | {lines[-1]}\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
