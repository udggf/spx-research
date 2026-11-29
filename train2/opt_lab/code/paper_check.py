"""The paper checks (`docs/ARCHITECTURE.md` §3): how IBKR really handles the orders the engine sends, tried once on
the paper account before the first Preview night.

    python paper_check.py --env preview --contracts 2 --closeout-after-minutes 3
    python paper_check.py --env preview --contracts 2 --closeout-after-minutes 3 --stop-test

Run it during the US session (paper fills only happen then). It refuses anything but the preview config, a paper
account on both connections, and an account with no SPY position or open order, so everything it touches is its
own. It buys a SPY 0DTE call debit spread on two adjacent strikes just above SPY (the quantity you give), with
exactly the bracket a trading night sends (`core/orders.py`), and reports:

1. the bracket is accepted as one group: entry, target, combo stop, and close-out (no rejection);
2. the entry fills, and its exits come alive after it;
3. the close-out held at IBKR wakes at its good-after time (here: the minutes you give, instead of the flatten
   time) and sells the spread;
4. the close-out filling cancels the target and the stop (one OCA group with three children);
5. the exits of an unfilled bracket accept a smaller quantity (what the engine does after a partial fill; a real
   partial fill cannot be forced on paper), with `--contracts` of 2 or more;
6. with `--stop-test`: a combo stop placed one tick under the spread's bid triggers and sells.

Each line is PASS, FAIL or INCONCLUSIVE (the market did not give the chance). Whatever happens, it then cancels its
orders and sells anything it holds, and checks the account is flat. Paste the output to Claude.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, replace
from datetime import timedelta
from pathlib import Path
from typing import Callable

from adapters.broker import BrokerDisconnected, MarketData, OrderLeg, Orders
from adapters.ibkr import IbkrMarketData, IbkrOrders
from core import config, eventlog
from core.clock import Clock, SystemClock
from core.emergency import Emergency
from core.gate import ExitPlan, Leg
from core.market import Market
from core.orders import bracket

ROOT = Path(__file__).resolve().parent
POLL_SECONDS = 1.0
SETTLE_SECONDS = 10  # this diagnostic's patience for an acknowledgement; not a trading limit


class Refused(RuntimeError):
    """The check will not run here."""


@dataclass
class Result:
    name: str
    verdict: str  # PASS, FAIL or INCONCLUSIVE
    detail: str

    def line(self) -> str:
        return f"{self.verdict:<12} {self.name}: {self.detail}"


class Check:
    def __init__(self, source: MarketData, broker: Orders, clock: Clock, market: Market, underlying: int,
                 symbol: str, contracts: int, closeout_after: timedelta, stop_test: bool,
                 log: Callable[[str], None]):
        self.source, self.broker, self.clock, self.market = source, broker, clock, market
        self.underlying, self.symbol = underlying, symbol
        self.contracts, self.closeout_after, self.stop_test = contracts, closeout_after, stop_test
        self.log = log
        self.results: list[Result] = []
        self.tag = clock.now().strftime("%Y%m%d%H%M%S")

    def wait(self, seconds: float = POLL_SECONDS) -> None:
        batch = self.source.wait(seconds)
        self.market.update(batch.quotes, self.clock.now())

    def states(self) -> dict:
        return {s.ref: s for s in self.broker.states()}

    def until(self, done: Callable[[dict], bool], limit: timedelta) -> dict:
        end = self.clock.now() + limit
        while True:
            states = self.states()
            if done(states) or self.clock.now() >= end:
                return states
            self.wait()

    def spread(self) -> tuple[tuple[Leg, Leg], tuple[OrderLeg, OrderLeg]]:
        mid = self.market.underlying_mid()
        strikes = sorted({k[1] for k in self.market.chain if k[0] == "C" and k[1] >= mid})
        if len(strikes) < 2:
            raise Refused("no two call strikes above SPY today")
        legs = (Leg("C", strikes[0], "buy"), Leg("C", strikes[1], "sell"))
        return legs, tuple(OrderLeg(self.market.con_of[leg.key], leg.side) for leg in legs)

    def record(self, name: str, verdict: str, detail: str) -> None:
        self.results.append(Result(name, verdict, detail))
        self.log(self.results[-1].line())

    def run(self) -> list[Result]:
        tick = self.market.min_tick
        if tick is None:
            raise Refused("today's options have no single minimum tick")
        legs, order_legs = self.spread()
        for leg in legs:
            self.source.subscribe(self.market.con_of[leg.key])
        self.market.streamed = frozenset(self.market.con_of[leg.key] for leg in legs)
        self.until(lambda s: self.market.cost_to_open(legs) is not None, timedelta(seconds=SETTLE_SECONDS))
        far = self.market.cost_to_open(legs)
        if far is None:
            raise Refused("no two-sided quotes on the spread")
        width = legs[1].strike - legs[0].strike
        self._closeout_test(legs, order_legs, far, width, tick)
        if self.contracts >= 2:
            self._resize_test(order_legs, width, tick)
        else:
            self.record("5. exits accept a smaller quantity", "INCONCLUSIVE", "needs --contracts 2 or more")
        if self.stop_test:
            self._stop_test(legs, order_legs, width, tick)
        return self.results

    def _closeout_test(self, legs, order_legs, far, width, tick) -> None:
        at = self.clock.now() + self.closeout_after
        plan = ExitPlan(stop_premium=tick, target_premium=width, time_exit=at.time())
        tickets = bracket(f"check{self.tag}-a", order_legs, self.contracts, far, plan, tick, at)
        self.log(f"bracket A: buy {self.contracts} × {legs[0].strike}/{legs[1].strike} call spread at {far}; target "
                 f"{width}, stop {tick}, close-out at {at:%H:%M:%S} ET")
        self.broker.place(list(tickets.values()))
        refs = {role: t.ref for role, t in tickets.items()}
        states = self.until(lambda s: all(r in s and s[r].status not in ("PendingSubmit", "ApiPending")
                                          for r in refs.values()), timedelta(seconds=SETTLE_SECONDS))
        refused = [f"{role} {states[r].status}" for role, r in refs.items() if r in states and states[r].status
                   in ("Inactive", "Cancelled", "ApiCancelled")]
        self.record("1. bracket accepted (entry, target, combo stop, close-out)", "FAIL" if refused else "PASS",
                    ", ".join(refused) or ", ".join(f"{role} {states[r].status}" for role, r in refs.items()
                                                    if r in states))
        if refused:
            return
        states = self.until(lambda s: s[refs["entry"]].status == "Filled", self.closeout_after)
        if states[refs["entry"]].status != "Filled":
            self.record("2. entry fills, exits come alive", "INCONCLUSIVE", f"entry {states[refs['entry']].status}"
                        " before the close-out time; the market moved away")
            for role in ("3. close-out wakes at its time and sells", "4. close-out cancels target and stop"):
                self.record(role, "INCONCLUSIVE", "the entry did not fill")
            return
        self.wait(SETTLE_SECONDS)
        states = self.states()
        alive = {role: states[refs[role]].status for role in ("target", "stop")}
        ok = all(v in ("Submitted", "PreSubmitted") for v in alive.values())
        self.record("2. entry fills, exits come alive", "PASS" if ok else "FAIL",
                    f"entry filled at {states[refs['entry']].avg_fill_price}; " + ", ".join(
                        f"{k} {v}" for k, v in alive.items()))
        states = self.until(lambda s: s[refs["closeout"]].done, self.closeout_after + timedelta(seconds=60))
        close = states[refs["closeout"]]
        woke = close.status == "Filled" and self.clock.now() >= at
        self.record("3. close-out wakes at its time and sells", "PASS" if woke else "FAIL",
                    f"close-out {close.status} at {self.clock.now():%H:%M:%S} ET (due {at:%H:%M:%S})"
                    + (f", sold at {close.avg_fill_price}" if close.avg_fill_price else ""))
        self.wait(SETTLE_SECONDS)
        states = self.states()
        others = {role: states[refs[role]].status for role in ("target", "stop")}
        cancelled = all(v in ("Cancelled", "ApiCancelled") for v in others.values())
        self.record("4. close-out cancels target and stop", "PASS" if cancelled and woke else
                    ("INCONCLUSIVE" if not woke else "FAIL"), ", ".join(f"{k} {v}" for k, v in others.items()))

    def _resize_test(self, order_legs, width, tick) -> None:
        later = self.clock.now() + self.closeout_after
        plan = ExitPlan(stop_premium=tick, target_premium=width, time_exit=later.time())
        tickets = bracket(f"check{self.tag}-b", order_legs, self.contracts, tick, plan, tick, later)  # never fills
        self.broker.place(list(tickets.values()))
        self.wait(SETTLE_SECONDS)
        for role in ("target", "stop", "closeout"):
            self.broker.modify(replace(tickets[role], quantity=self.contracts - 1))
        self.wait(SETTLE_SECONDS)
        states = self.states()
        statuses = {role: states[t.ref].status for role, t in tickets.items() if t.ref in states}
        bad = [f"{role} {v}" for role, v in statuses.items() if v in ("Inactive", "Cancelled", "ApiCancelled")]
        self.record("5. exits accept a smaller quantity", "FAIL" if bad else "PASS",
                    ", ".join(bad) or f"{self.contracts} → {self.contracts - 1}: " + ", ".join(
                        f"{k} {v}" for k, v in statuses.items()))
        self.broker.cancel(tickets["entry"].ref)
        self.wait(SETTLE_SECONDS)

    def _stop_test(self, legs, order_legs, width, tick) -> None:
        far = self.market.cost_to_open(legs)
        later = self.clock.now() + self.closeout_after
        tickets = bracket(f"check{self.tag}-c", order_legs, 1, far,
                          ExitPlan(stop_premium=tick, target_premium=width, time_exit=later.time()), tick, later)
        self.broker.place(list(tickets.values()))
        states = self.until(lambda s: s[tickets["entry"].ref].status == "Filled", self.closeout_after)
        if states[tickets["entry"].ref].status != "Filled":
            self.record("6. a combo stop triggers and sells", "INCONCLUSIVE", "the entry did not fill")
            return
        bid = self.market.value_to_close(legs)
        if bid is None or bid - tick <= 0:
            self.record("6. a combo stop triggers and sells", "INCONCLUSIVE", "no bid on the spread to stop under")
            return
        stop = replace(tickets["stop"], stop_price=bid - tick)
        self.broker.modify(stop)
        self.log(f"bracket C: stop moved to {stop.stop_price}, one tick under the spread's bid {bid}")
        states = self.until(lambda s: s[stop.ref].done or s[tickets["closeout"].ref].done, self.closeout_after)
        st = states[stop.ref]
        verdict = "PASS" if st.status == "Filled" else "INCONCLUSIVE"
        self.record("6. a combo stop triggers and sells", verdict, f"stop {st.status}"
                    + (f", sold at {st.avg_fill_price}" if st.avg_fill_price else "; the spread never fell to it"))


def run(env: str, config_path: Path, clock: Clock, source_for: Callable, orders_for: Callable, contracts: int,
        closeout_minutes: int, stop_test: bool, log: Callable[[str], None] = print) -> list[Result]:
    if env != "preview":
        raise Refused("the paper checks run on the preview (paper) config only")
    if contracts < 1 or closeout_minutes < 1:
        raise Refused("--contracts and --closeout-after-minutes must be at least 1")
    cfg = config.load_for_recording(config_path, env).config
    if cfg.gateway.order_client_id is None:
        raise Refused("gateway.order_client_id is not set in the config")
    symbol = cfg.underlyings[0]
    source = source_for(cfg)
    source.connect()
    broker: Orders | None = None
    conn = eventlog.open_log(cfg.eventlog)
    check: Check | None = None
    try:
        underlying = source.underlying(symbol)
        contracts_today = source.options_expiring(symbol, clock.now().date())
        if not contracts_today:
            raise Refused(f"no {symbol} options expire today")
        market = Market(underlying, contracts_today, 60)
        broker = orders_for(cfg, market)
        broker.connect()
        kinds = {source.account_kind(), broker.account_kind()}
        if kinds != {"paper"}:
            raise Refused(f"both connections must be on a paper account; they reach {sorted(kinds)}")
        held = [p for p in broker.positions() if p.symbol == symbol and p.quantity]
        if held or broker.open_orders():
            raise Refused(f"the paper account must hold no {symbol} position and no open order before the check")
        source.subscribe(underlying)
        check = Check(source, broker, clock, market, underlying, symbol, contracts,
                      timedelta(minutes=closeout_minutes), stop_test, log)
        check.until(lambda s: market.underlying_mid() is not None, timedelta(seconds=SETTLE_SECONDS))
        if market.underlying_mid() is None:
            raise Refused(f"no {symbol} quote")
        check.run()
        return check.results
    finally:
        if broker is not None and check is not None and check.market.min_tick is not None:
            log("cleaning up: cancelling the check's orders and selling anything it holds")
            em = Emergency(broker, conn, clock.now().date(), env, symbol, check.market.min_tick, SETTLE_SECONDS,
                           "paper_check")
            end = clock.now() + timedelta(minutes=closeout_minutes)
            flat = False
            while not flat and clock.now() < end:
                try:
                    flat = em.step(clock.now())
                    if not flat:
                        check.wait()
                except BrokerDisconnected:
                    break
            log("account flat after the check" if flat else "NOT FLAT after the check: close the paper position by "
                                                            "hand in TWS")
        source.close()
        if broker is not None:
            broker.close()
        conn.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Try the engine's order types once on the paper account.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--contracts", type=int, required=True, help="spreads to buy (2 or more also runs check 5)")
    parser.add_argument("--closeout-after-minutes", type=int, required=True,
                        help="when the test close-out wakes, in minutes from now")
    parser.add_argument("--stop-test", action="store_true", help="also check that a combo stop triggers")
    args = parser.parse_args(argv)
    config_path = args.config or ROOT / "config" / f"{args.env}.yaml"

    def source_for(cfg):
        return IbkrMarketData(cfg.gateway, cfg.gateway.engine_client_id, config.DATA_TYPE_CODES["real_time"])

    def orders_for(cfg, market):
        return IbkrOrders(cfg.gateway, cfg.underlyings[0])

    try:
        results = run(args.env, config_path, SystemClock(), source_for, orders_for, args.contracts,
                      args.closeout_after_minutes, args.stop_test)
    except (Refused, config.ConfigError, BrokerDisconnected) as exc:
        print(f"PAPER CHECK NOT RUN: {exc}", file=sys.stderr)
        return 1
    print("\nSummary")
    for r in results:
        print("  " + r.line())
    return 0 if all(r.verdict != "FAIL" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
