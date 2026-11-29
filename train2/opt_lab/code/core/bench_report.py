"""The research bench's reports (core/bench.py runs the nights; this module only reads their results).

Kept apart so a change to how results are shown never changes the bench's code fingerprint (core/release.py
READS_ONLY): kept nights are re-run only when code that can change a night's result changes (owner, 3 November 2026:
"stop running over and over again").
"""
from __future__ import annotations

import sqlite3
from datetime import date, time
from decimal import Decimal
from typing import TYPE_CHECKING, Iterable

from adapters.replay import ReplayError, load_night
from core import eventlog, gate
from core.clock import at_et

if TYPE_CHECKING:  # only for the annotations: core/bench.py imports this module
    from core.bench import Result

TRADING_DAYS = 252  # the usual count of a year's trading days: puts a night's figures on a yearly scale


def risk_stats(r: Result) -> dict:
    """Beyond the balance (reviewer point 3, owner 31 October): Sharpe and Sortino from each night's return on the
    balance it started with, on a yearly scale, and the average winning and losing night with their ratio."""
    returns, balance = [], r.starting_balance
    for n in r.nights:
        if balance > 0:
            returns.append(float(n.net / balance))
        balance = n.balance_after
    out: dict = {"sharpe": None, "sortino": None}
    if len(returns) > 1:
        mean = sum(returns) / len(returns)
        sd = (sum((x - mean) ** 2 for x in returns) / (len(returns) - 1)) ** 0.5
        down = (sum(min(x, 0.0) ** 2 for x in returns) / len(returns)) ** 0.5
        out["sharpe"] = mean / sd * TRADING_DAYS ** 0.5 if sd > 0 else None
        out["sortino"] = mean / down * TRADING_DAYS ** 0.5 if down > 0 else None
    wins = [n.net for n in r.nights if n.trades and n.net > 0]
    losses = [-n.net for n in r.nights if n.trades and n.net < 0]
    out["avg_win"] = sum(wins) / len(wins) if wins else None
    out["avg_loss"] = sum(losses) / len(losses) if losses else None
    out["payoff"] = out["avg_win"] / out["avg_loss"] if wins and losses else None
    return out


def night_tags(source: sqlite3.Connection, days: Iterable[date], symbol: str, calendar) -> dict[date, dict]:
    """What each night was like: its weekday, its market events, and SPY's range in the session (high less low, as
    a share of its first price)."""
    out = {}
    for day in days:
        tags = {"weekday": f"{day:%a}", "events": ", ".join(sorted({e.type for e in calendar.on(day)})) or "none",
                "range": None}
        try:
            u = load_night(source, day, symbol).underlying_con_id
        except ReplayError:
            out[day] = tags
            continue
        lo, hi = eventlog.micros(at_et(day, time(9, 30))), eventlog.micros(at_et(day, time(16, 0)))
        mids = [(b + a) / 2 for b, a in source.execute(
            "SELECT bid, ask FROM quotes WHERE con_id = ? AND received_us >= ? AND received_us <= ? AND bid > 0"
            " AND ask >= bid ORDER BY received_us", (u, lo, hi))]
        if mids:
            tags["range"] = (max(mids) - min(mids)) / mids[0]
        out[day] = tags
    return out


def breakdown(r: Result, tags: dict[date, dict]) -> dict[str, list[tuple[str, int, int, Decimal]]]:
    """(group, nights, trades, net) by weekday, by market events, and by SPY's range in thirds of these nights:
    quiet, middle, big move."""
    ranges = sorted(t["range"] for n in r.nights if (t := tags.get(n.night)) and t["range"] is not None)
    cut = (ranges[len(ranges) // 3], ranges[2 * len(ranges) // 3]) if len(ranges) >= 3 else None

    def size(t: dict) -> str:
        if cut is None or t["range"] is None:
            return "unknown"
        return "quiet" if t["range"] < cut[0] else "middle" if t["range"] < cut[1] else "big move"
    out: dict[str, dict[str, list]] = {"weekday": {}, "events": {}, "range": {}}
    for n in r.nights:
        t = tags.get(n.night, {"weekday": f"{n.night:%a}", "events": "none", "range": None})
        for kind, group in (("weekday", t["weekday"]), ("events", t["events"]), ("range", size(t))):
            row = out[kind].setdefault(group, [0, 0, Decimal(0)])
            row[0] += 1
            row[1] += n.trades
            row[2] += n.net
    order = {"weekday": ["Mon", "Tue", "Wed", "Thu", "Fri"], "range": ["quiet", "middle", "big move", "unknown"]}
    result = {}
    for kind, groups in out.items():
        keys = [k for k in order.get(kind, sorted(groups)) if k in groups] + sorted(set(groups) - set(order.get(kind, [])))
        result[kind] = [(k, *groups[k]) for k in dict.fromkeys(keys)]
    if cut is not None:
        result["range_cuts"] = [(f"{cut[0]:.2%}", 0, 0, Decimal(0)), (f"{cut[1]:.2%}", 0, 0, Decimal(0))]
    return result


def frequency(r: Result) -> tuple[Decimal, Decimal, int]:
    """(trades per 21 nights, about a month; the share of nights with a trade; the longest run of nights without
    one): a strategy that rarely trades leaves the fund idle (owner, 3 November 2026)."""
    if not r.nights:
        return Decimal(0), Decimal(0), 0
    trades = sum(n.trades for n in r.nights)
    traded = sum(1 for n in r.nights if n.trades)
    longest = run = 0
    for n in r.nights:
        run = 0 if n.trades else run + 1
        longest = max(longest, run)
    return Decimal(trades) * 21 / len(r.nights), Decimal(traded) / len(r.nights), longest


def trades_and_return(r: "Result") -> tuple[list, float | None, list]:
    """Does trading more pay (owner, 3 November 2026: "I am interested to see number of trades and return, I think it
    would be negatively correlated")? (nights grouped by their number of trades with the average net of each group;
    the correlation between a night's trades and its net; each trade's average net by its order in the night: the
    1st, the 2nd ...)."""
    groups: dict[int, list[Decimal]] = {}
    for n in r.nights:
        groups.setdefault(n.trades, []).append(n.net)
    by_count = [(k, len(v), sum(v) / len(v)) for k, v in sorted(groups.items())]
    xs, ys = [float(n.trades) for n in r.nights], [float(n.net) for n in r.nights]
    corr = None
    if len(xs) > 2 and len(set(xs)) > 1 and len(set(ys)) > 1:
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        corr = cov / (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    orders: dict[int, list[Decimal]] = {}
    for n in r.nights:
        for k, net in enumerate(n.trade_nets, 1):
            orders.setdefault(k, []).append(net)
    by_order = [(k, len(v), sum(v) / len(v)) for k, v in sorted(orders.items())]
    return by_count, corr, by_order


def against_cash(r: Result, rate: Decimal | None, fixed_month: Decimal | None) -> tuple[Decimal, Decimal, int] | None:
    """(what the starting balance would have become in the bank at `rate` a year over the run's calendar days; the
    candidate's ending balance less the fixed costs of those days; the days), or None without the owner's numbers or
    nights. The bar a strategy has to clear: idle money earns interest, and running the bot costs money."""
    if (rate is None and fixed_month is None) or not r.nights:
        return None
    days = (r.nights[-1].night - r.nights[0].night).days + 1
    years = Decimal(days) / Decimal("365.25")
    cash = r.starting_balance * Decimal(repr((1 + float(rate or 0)) ** float(years)))
    after = r.ending_balance - (fixed_month or Decimal(0)) * years * 12
    return cash.quantize(Decimal("0.01")), after.quantize(Decimal("0.01")), days


def _nth(k: int) -> str:
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(k, f"{k}th")


def report(results: list[Result], night_set: str, trials: int, tags: dict[date, dict] | None = None,
           cash_rate: Decimal | None = None, fixed_costs_month: Decimal | None = None) -> str:
    kind = "sealed: counted trials" if night_set == "evaluation" else "tuned on these nights: not evidence"
    lines = [f"Research bench, {night_set} nights ({kind})"]
    for r in results:
        t = r.totals()
        lines += ["", f"{r.candidate.name} (spec {r.candidate.sha256[:12]}), starting balance {r.starting_balance} USD"
                  + (f"; sells {', '.join(r.candidate.bench_structures)}: {gate.BENCH_LABEL}"
                     if r.candidate.bench_structures else "")]
        for n in r.nights:
            lines.append(f"  {n.night}  max loss/trade {n.max_loss_used:.2f}: {n.trades} trades, P&L {n.gross:+.2f} at the far"
                         f" side, commissions {n.commissions}, AI {n.agent_cost:.4f}: net {n.net:+.2f} → balance"
                         f" {n.balance_after:.2f}  ({n.final_state})")
        pf = "no losing trades" if t["gross_losses"] == 0 else f"{t['gross_wins'] / t['gross_losses']:.2f}"
        lines.append(f"  ending balance {t['ending_balance']:.2f} USD ({t['return']:+.2%}); largest drawdown "
                     f"{t['max_drawdown_usd']:.2f} USD ({t['max_drawdown']:.2%}); worst night {t['worst_night']:+.2f};"
                     f" {t['trades']} trades, profit factor {pf}; commissions {t['commissions']:.2f}, AI"
                     f" {t['agent_cost']:.2f}")
        per_month, share, gap = frequency(r)
        lines.append(f"  how often: {per_month:.1f} trades a month (21 nights), a trade on {share:.0%} of nights, the "
                     f"longest stretch without a trade {gap} nights")
        by_count, corr, by_order = trades_and_return(r)
        if any(k for k, _, _ in by_count):
            lines.append("  trades and return: " + "; ".join(f"{k} trade{'s' if k != 1 else ''} on {n} nights, "
                                                              f"average net {v:+.2f}" for k, n, v in by_count)
                         + ("" if corr is None else f"; correlation of a night's trades with its net {corr:+.2f}"))
            lines.append("  by order in the night: " + "; ".join(f"{_nth(k)} trades {n}, average net {v:+.2f}"
                                                                 for k, n, v in by_order))
        bar = against_cash(r, cash_rate, fixed_costs_month)
        if bar is not None:
            cash, after, days = bar
            gap_usd = after - cash
            lines.append(f"  against cash over {days} calendar days: the bank at {float(cash_rate or 0):.2%} a year "
                         f"would hold {cash:.2f} USD; this candidate {after:.2f} USD after fixed costs of "
                         f"{fixed_costs_month or 0} USD a month: {abs(gap_usd):.2f} USD "
                         f"{'better than cash' if gap_usd > 0 else 'worse than cash'}")
        s = risk_stats(r)
        fmt = lambda v, f="{:.2f}": "n/a" if v is None else f.format(v)  # noqa: E731
        lines.append(f"  Sharpe {fmt(s['sharpe'])}, Sortino {fmt(s['sortino'])} (yearly scale, {TRADING_DAYS} trading"
                     f" days); average winning night {fmt(s['avg_win'], '{:+.2f}')}, average losing night "
                     f"{fmt(None if s['avg_loss'] is None else -s['avg_loss'], '{:+.2f}')}, payoff "
                     f"{fmt(s['payoff'])}")
        if tags:
            b = breakdown(r, tags)
            for kind, title in (("weekday", "by weekday"), ("events", "by market events"),
                                ("range", "by SPY's move that day")):
                lines.append(f"  {title}: " + "; ".join(f"{g} {n} nights, {t} trades, net {v:+.2f}"
                                                       for g, n, t, v in b[kind]))
            if "range_cuts" in b:
                lines.append(f"    (quiet: a range under {b['range_cuts'][0][0]}; big move: {b['range_cuts'][1][0]} or "
                             "more; each a third of these nights)")
        if r.stopped:
            lines.append(f"  STOPPED: {r.stopped}")
    complete = [r for r in results if not r.stopped and r.nights]
    if len(complete) > 1:
        lines += ["", "By ending balance (the owner's objective; read the drawdown beside it):"]
        for rank, r in enumerate(sorted(complete, key=lambda x: x.ending_balance, reverse=True), 1):
            t = r.totals()
            bar = against_cash(r, cash_rate, fixed_costs_month)
            lines.append(f"  {rank}. {r.candidate.name}: {t['ending_balance']:.2f} USD, drawdown "
                         f"{t['max_drawdown']:.2%}, worst night {t['worst_night']:+.2f}"
                         + ("" if bar is None else f"; after fixed costs {bar[1]:.2f}, cash {bar[0]:.2f}"))
    if night_set == "evaluation":
        lines += ["", f"Counted trials on the evaluation nights so far, all candidates: {trials}. The best of many "
                      "looks better than it is; a pick then starts docs/PROMOTION.md from zero."]
    return "\n".join(lines)
