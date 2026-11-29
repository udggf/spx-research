"""Is this model fast enough, and does it answer in the decision format? Asks it a few realistic decisions.

    python tools/model_check.py --calls 5 --deadline 60
    python tools/model_check.py --calls 5 --deadline 60 --config config/preview.yaml   # with your own limits
    python tools/model_check.py --calls 3 --deadline 20 --allow-cost                  # a paid model: costs cents

It uses the model in `agent/profile.yaml` (or `--profile`), the real instructions, and a made-up SPY night: the
prices are invented for this check only and never reach a trading decision. For each call it prints how long the
answer took and whether it is a valid decision; then the slowest answer, which your `agent.deadline_seconds` must
beat, with room to spare. A model with token prices above zero is called only with `--allow-cost`.
"""
from __future__ import annotations

import argparse
import math
from dataclasses import replace
import statistics
import sys
import tempfile
import time as systime
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters.broker import OptionContract, Quote  # noqa: E402
from core import config  # noqa: E402
from core.clock import ET, at_et  # noqa: E402
from core.decision import agent, bundle, menu, profile, rule, validate  # noqa: E402
from core.market import Market  # noqa: E402

DAY = date(2026, 11, 2)
SPY = 1

# Made-up limits so the check can run before your config is filled. Illustration only: never used for trading.
SAMPLE = {
    "mode": "preview", "underlyings": ["SPY"], "eventlog": None,
    "gateway": {"host": "localhost", "port": 1, "engine_client_id": 1, "watchdog_client_id": 2, "order_client_id": 3,
                "daily_restart": "23:30"},
    "session": {"entry_start": "09:45", "no_new_entries": "15:00", "flatten": "15:30", "flatten_margin_minutes": 10},
    "gate": {"trading_capital_usd": 1000, "trading_capital_since": "2026-11-02", "trading_capital_floor_usd": 500,
             "max_loss_per_trade_fraction": 0.1,
             "max_loss_per_trade": 100, "max_open_positions": 1, "max_trades_per_session": 3,
             "daily_loss_stop_fraction": 0.3, "daily_loss_stop": 300,
             "allowed_structures": ["call_debit_spread", "put_debit_spread"], "max_entry_above_mid": 0.02,
             "max_quote_spread": 0.05, "max_quote_age_seconds": 10, "halt_quote_age_seconds": 60,
             "commission_per_contract": 0.65, "max_friction_fraction": 0.5},
    "data": {"market_data_type": "real_time", "strike_band_half_width": 4, "recentre_move": 1,
             "max_market_data_lines": 100, "record_from": "09:30"},
    "agent": {"decision_interval_seconds": 60, "deadline_seconds": 30, "max_spend_per_night_usd": 1,
              "max_consecutive_failures": 3, "on_repeated_failure": "stand_aside",
              "max_waiting_entries": 2},  # a plan may leave two waiting entries (the plan-ahead prompt asks for plans)
    "orders": {"requote_seconds": 5, "max_requotes": 2},
    "watchdog": {"heartbeat_seconds": 5, "stale_seconds": 30},
    "events": {"calendar": None, "rules": {"cpi": {"mode": "flag_only"}}},
}


# A made-up setup for a profile that picks from the rule menu (`decides: menu`). Illustration only: never traded.
SAMPLE_SETUP = rule.RangeSettings(time(9, 30), time(10, 0), "debit_spread", Decimal("0.5"), Decimal("2"),
                                  time(15, 0))


def sample_offer(snap: dict, n: int) -> tuple[menu.Offer, ...]:
    """One made-up offer of the opening-range setup's trade, up and down in turn, built by the setup's own code."""
    mid = Decimal(repr(float(snap["underlying"]["mid"])))
    up = n % 2 == 1
    enter = rule._entry(snap, SAMPLE_SETUP, mid, "long" if up else "short", "C" if up else "P",
                        mid - 1 if up else mid + 1)
    return () if enter is None else (menu.Offer("opening_range", enter, f"Made-up break {'up' if up else 'down'}."),)


def sample_config(folder: Path) -> config.Config:
    calendar = folder / "events.yaml"
    calendar.write_text("complete_through: 2099-12-31\nevents: []\n")
    data = {**SAMPLE, "eventlog": str(folder / "model-check.db"),  # absolute on Windows too; never opened
            "events": {**SAMPLE["events"], "calendar": str(calendar)}}
    path = folder / "preview.yaml"
    path.write_text(yaml.safe_dump(data))
    return config.load(path, "preview").config


class MadeUpNight:
    """SPY drifting around 585 from the entry start, quoted every 5 seconds, with every option in the band priced off
    it (intrinsic value plus a time value that fades away from the money)."""

    def __init__(self, cfg: config.Config, prof: profile.Profile):
        self.cfg = cfg
        self.contracts = [OptionContract(s * 10 + (1 if r == "C" else 2), "SPY", DAY.strftime("%Y%m%d"), float(s), r,
                                         "SPY", "100", "16:00:00", "US/Eastern", 0.01)
                          for s in range(570, 601) for r in "CP"]
        self.market = Market(SPY, self.contracts, prof.bar_seconds)
        self.start = at_et(DAY, cfg.session.entry_start)
        self.second = 0

    def run_until(self, until: datetime) -> None:
        while self.start + timedelta(seconds=self.second) <= until:
            now = self.start + timedelta(seconds=self.second)
            spy = 585 + 1.5 * math.sin(self.second / 900) + 0.3 * math.sin(self.second / 97)
            band = [c for c in self.contracts if abs(c.strike - spy) <= float(self.cfg.data.strike_band_half_width)]
            self.market.streamed = frozenset(c.con_id for c in band)
            quotes = [Quote(SPY, None, round(spy - 0.01, 2), round(spy + 0.01, 2), 1, 1, None, None, 1)]
            for c in band:
                intrinsic = max(0.0, spy - c.strike if c.right == "C" else c.strike - spy)
                value = intrinsic + 0.6 * math.exp(-abs(spy - c.strike) / 1.5)
                bid = max(0.01, round(value - 0.01, 2))
                quotes.append(Quote(c.con_id, None, bid, round(bid + 0.02, 2), 1, 1, None, None, 1))
            self.market.update(quotes, now)
            self.second += 5


def main(argv: list[str] | None = None, backend_factory=None) -> int:
    parser = argparse.ArgumentParser(description="Ask a model a few made-up decisions; time and check its answers.")
    parser.add_argument("--calls", type=int, required=True, help="how many decisions to ask")
    parser.add_argument("--deadline", type=float, required=True, help="seconds to wait for each answer")
    parser.add_argument("--profile", type=Path, default=ROOT / "agent" / "profile.yaml")
    parser.add_argument("--config", type=Path, help="your config (default: made-up limits, for this check only)")
    parser.add_argument("--allow-cost", action="store_true", help="call a model that charges per token")
    parser.add_argument("--model", help="try another model than the profile's, e.g. qwen3.5:4b")
    args = parser.parse_args(argv)
    try:
        prof = profile.load(args.profile, ROOT)
        if args.model:
            prof = replace(prof, model=args.model)
        cfg = config.load(args.config, "preview").config if args.config else sample_config(Path(tempfile.mkdtemp()))
    except config.ConfigError as exc:
        print(f"MODEL CHECK NOT RUN: {exc}", file=sys.stderr)
        return 1
    paid = any(v > 0 for v in (prof.prices.input, prof.prices.output, prof.prices.cache_read))
    if paid and not args.allow_cost:
        worst = Decimal(args.calls) * (Decimal(2500) * prof.prices.input + prof.max_tokens * prof.prices.output) / 10**6
        print(f"MODEL CHECK NOT RUN: {prof.model} charges per token (at most about US${worst:.2f} for {args.calls} "
              "calls); add --allow-cost to go ahead", file=sys.stderr)
        return 1
    try:
        backend = (backend_factory or agent.backend_for)(prof)
    except agent.BackendError as exc:
        print(f"MODEL CHECK NOT RUN: {exc}", file=sys.stderr)
        return 1
    night = MadeUpNight(cfg, prof)
    market = night.market
    warm_up = timedelta(seconds=prof.bar_seconds * prof.bars_lookback)  # enough complete bars for the look-back
    moments = [night.start + warm_up + timedelta(minutes=n) for n in range(args.calls)]
    system = [prof.prompt, bundle.box(cfg, "SPY", market.multiplier, at_et(DAY, cfg.session.flatten))]
    extra = getattr(backend, "extra_system", None)
    if extra:
        system.append(extra)
    print(f"{prof.provider} · {prof.model} · {args.calls} made-up decisions, deadline {args.deadline:g} s")
    if hasattr(backend, "prompt_tokens_at_most"):
        night.run_until(moments[0])
        sample = bundle.render(bundle.snapshot(moments[0], cfg, market, prof.bars_lookback, [], None,
                                               bundle.SessionView("trading", 0, Decimal(0), Decimal(0))))
        print(f"Prompt up to about {backend.prompt_tokens_at_most(system, sample):,} tokens, answer up to "
              f"{prof.max_tokens:,}; the model's context is {prof.context_tokens:,} tokens.")
    times, valid, tokens_in, tokens_out = [], 0, 0, 0
    for n, now in enumerate(moments, 1):
        night.run_until(now)
        ctx = validate.Context(now, "SPY", market.underlying_mid(), frozenset(), cfg.session.no_new_entries,
                               cfg.session.flatten, cfg.agent.waiting_entries)
        snap = bundle.snapshot(now, cfg, market, prof.bars_lookback, [], None,
                               bundle.SessionView("trading", 0, Decimal(0), Decimal(0)))
        if prof.decides == "menu":  # the menu's pick: a made-up offer for the model to take or pass on
            offers = sample_offer(snap, n)
            snap["setups"] = menu.view([menu.Note(o.setup, True, o.why) for o in offers], list(offers))
            ctx = validate.Context(ctx.now, ctx.underlying, ctx.price, ctx.position_ids, ctx.no_new_entries,
                                   ctx.flatten, ctx.max_waiting, offers)
        user = bundle.render(snap)
        started = systime.perf_counter()
        try:
            reply = backend.ask(system, user, args.deadline, now)
        except agent.BackendError as exc:
            took = systime.perf_counter() - started
            times.append(took)
            print(f"  {n}. {took:6.1f} s  FAILED: {exc}")
            continue
        took = systime.perf_counter() - started
        times.append(took)
        checked = validate.check(reply.text, ctx)
        tokens_in += reply.input_tokens or 0
        tokens_out += reply.output_tokens or 0
        verdict = checked.decision.action if checked.decision and checked.usable else f"NOT USABLE ({checked.status})"
        valid += checked.usable
        speed = f", {reply.output_tokens / took:.0f} tokens/s" if reply.output_tokens and took > 0 else ""
        first = "  (includes loading the model)" if n == 1 else ""
        print(f"  {n}. {took:6.1f} s  {verdict}{speed}{first}")
        if not checked.usable:
            print(f"       {'; '.join(checked.problems)[:200]}")
    if not times:
        return 1
    later = times[1:] or times
    print(f"Answers usable: {valid} of {len(times)}. Typical {statistics.median(later):.1f} s, slowest "
          f"{max(later):.1f} s (not counting the first, which loads the model).")
    print(f"Tokens: {tokens_in:,} sent, {tokens_out:,} back. Cost: about US$"
          f"{prof.cost(tokens_in, tokens_out, 0, 0):.4f}.")
    print("Your agent.deadline_seconds must be comfortably above the slowest answer, and the decision interval at "
          "least the deadline.")
    return 0 if valid == len(times) else 2


if __name__ == "__main__":
    sys.exit(main())
