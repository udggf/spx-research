"""
CLI entrypoint for the 3-Pillar Crypto Perpetual Futures CTA paper-trading engine.

Usage:
  python -m crypto_perp_cta.run --once --equity 2000 --target-vol 0.25
  python -m crypto_perp_cta.run --dry-run
  python -m crypto_perp_cta.run --status
  python -m crypto_perp_cta.run --daemon
"""
import argparse
import os
import time
from datetime import datetime, timezone

from .config import CTAConfig
from .feed import fetch_4h_universe
from .paper_engine import PaperPortfolio
from .signals import compute_latest_targets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def print_dashboard(bar_ts: int, targets: dict, funding_map: dict, result: dict, port: PaperPortfolio) -> None:
    bar_str = datetime.fromtimestamp(bar_ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    st = port.state
    print("=" * 98)
    print(f"3-PILLAR CRYPTO PERP CTA | Bar: {bar_str} | Feed: {result.get('source', 'n/a')} | Equity: ${st['equity_usd']:,.2f}")
    print("=" * 98)
    print(f"{'Symbol':8s} | {'Price':>10s} | {'Donch':>6s} | {'EWMAC':>6s} | {'ATR':>6s} | {'Comb':>6s} | {'RV%':>5s} | {'CurW':>6s} | {'TgtW':>6s} | {'Fund8h':>7s}")
    print("-" * 98)
    for sym, t in targets.items():
        cur_w = st["positions"].get(sym, {}).get("weight", 0.0)
        fr = funding_map.get(sym, 0.0) * 100.0
        print(
            f"{sym:8s} | {t['close']:10.4f} | {t['donchian']:+6.2f} | {t['ewmac']:+6.2f} | "
            f"{t['atr_keltner']:+6.2f} | {t['combined_signal']:+6.2f} | {t['rv_ann']*100:4.0f}% | "
            f"{cur_w:+6.2f} | {t['target_weight']:+6.2f} | {fr:+6.3f}%"
        )
    print("-" * 98)
    if result.get("skipped"):
        print(f"Status: SKIPPED ({result['reason']})")
    else:
        print(
            f"Step PnL: MTM=${result['mtm_pnl_usd']:+.2f} | Funding=${-result['funding_cost_usd']:+.2f} | "
            f"Fees=${-result['fees_usd']:+.2f} | GrossLev={result['gross_lev']:.2f}x | NetLev={result['net_lev']:+.2f}x | "
            f"MaxDD={st['max_drawdown_pct']:.2f}%"
        )
        if result["orders"]:
            print("Orders Executed:")
            for o in result["orders"]:
                print(
                    f"  {o['side']:4s} {o['symbol']:8s} | delta=${o['delta_notional_usd']:+8.2f} "
                    f"({o['old_weight']:+.2f} -> {o['new_weight']:+.2f}) @ {o['price']} | fee=${o['fee_usd']:.3f}"
                )
        else:
            print("Orders Executed: NONE (all coins within deadband)")
    print("=" * 98)


def print_status(port: PaperPortfolio) -> None:
    st = port.state
    ret_pct = (st["equity_usd"] / st["initial_equity_usd"] - 1.0) * 100.0 if st["initial_equity_usd"] > 0 else 0.0
    print("=" * 78)
    print("3-PILLAR CRYPTO PERP CTA — PAPER PORTFOLIO STATUS")
    print("=" * 78)
    print(f"  Created UTC     : {st['created_utc']}")
    print(f"  Last Bar TS     : {st['last_bar_ts']}")
    print(f"  Initial Equity  : ${st['initial_equity_usd']:,.2f}")
    print(f"  Current Equity  : ${st['equity_usd']:,.2f} ({ret_pct:+.2f}%)")
    print(f"  Peak / MaxDD    : ${st['peak_equity_usd']:,.2f} / {st['max_drawdown_pct']:.2f}%")
    print(f"  Cum Fees / Fund : ${st['cumulative_fees_usd']:.2f} / ${st['cumulative_funding_usd']:.2f}")
    print(f"  Total Orders    : {st['n_trades']}")
    print("-" * 78)
    for sym, p in st["positions"].items():
        print(
            f"  {sym:8s} | qty={p['qty']:+12.6f} | last={p['last_price']:10.4f} | "
            f"notional=${p['notional_usd']:+9.2f} | weight={p['weight']:+.3f}"
        )
    print("=" * 78)


def run_cycle(cfg: CTAConfig, port: PaperPortfolio, dry_run: bool = False) -> None:
    bars_map, funding_map, source = fetch_4h_universe(cfg.symbols, limit=cfg.warmup_bars)
    bar_ts, targets = compute_latest_targets(bars_map, cfg)
    result = port.step(bar_ts, targets, funding_map, source=source, dry_run=dry_run)
    print_dashboard(bar_ts, targets, funding_map, result, port)


def seconds_until_next_4h_close(buffer_sec: int = 15) -> float:
    now = time.time()
    next_close = ((int(now) // 14400) + 1) * 14400 + buffer_sec
    return max(5.0, next_close - now)


def main() -> None:
    parser = argparse.ArgumentParser(description="3-Pillar Crypto Perp CTA Paper-Trading Engine")
    parser.add_argument("--once", action="store_true", help="Run a single 4H evaluation cycle and exit.")
    parser.add_argument("--dry-run", action="store_true", help="Fetch live data and print targets without mutating state.")
    parser.add_argument("--daemon", action="store_true", help="Run continuously, waking up 15s after each 4H UTC close.")
    parser.add_argument("--status", action="store_true", help="Print saved paper portfolio status and exit.")
    parser.add_argument("--equity", type=float, default=2000.0, help="Initial paper equity in USD (default: 2000).")
    parser.add_argument("--target-vol", type=float, default=0.25, help="Target annualized vol (default: 0.25; aggressive: 0.35).")
    parser.add_argument("--fee-bps", type=float, default=8.0, help="One-way taker fee in bps (default: 8.0).")
    parser.add_argument("--deadband", type=float, default=0.10, help="Rebalance weight deadband (default: 0.10).")
    parser.add_argument("--state-dir", type=str, default="state", help="Relative directory for JSON/CSV state files.")
    args = parser.parse_args()

    cfg = CTAConfig(
        initial_equity_usd=args.equity,
        target_vol=args.target_vol,
        fee_bps=args.fee_bps,
        deadband=args.deadband,
        state_dir=args.state_dir,
    )
    port = PaperPortfolio(cfg, BASE_DIR)

    if args.status:
        print_status(port)
        return

    if args.daemon:
        print(f"Starting 3-Pillar Crypto Perp CTA daemon (target_vol={cfg.target_vol:.0%}, fee={cfg.fee_bps}bp)...")
        while True:
            try:
                run_cycle(cfg, port, dry_run=args.dry_run)
            except Exception as exc:
                print(f"[ERROR] {datetime.now(timezone.utc).isoformat()} — {exc!r}")
            sleep_s = seconds_until_next_4h_close(buffer_sec=15)
            print(f"Sleeping {sleep_s/60.0:.1f} min until next 4H UTC close...")
            time.sleep(sleep_s)
    else:
        run_cycle(cfg, port, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
