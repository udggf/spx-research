"""
Persistent Paper-Trading Portfolio Engine for the 3-Pillar Crypto Perp CTA.

Tracks mark-to-market equity, per-coin positions, deadband-filtered rebalances,
taker fees, live funding accrual, and CSV trade/equity history.
"""
import csv
import json
import os
from datetime import datetime, timezone
from typing import Dict, List

from .config import CTAConfig


class PaperPortfolio:
    def __init__(self, cfg: CTAConfig, base_dir: str):
        self.cfg = cfg
        self.state_dir = os.path.join(base_dir, cfg.state_dir)
        os.makedirs(self.state_dir, exist_ok=True)
        self.state_path = os.path.join(self.state_dir, "portfolio_state.json")
        self.trades_csv = os.path.join(self.state_dir, "trades.csv")
        self.equity_csv = os.path.join(self.state_dir, "equity_curve.csv")
        self.state = self._load_or_init()

    def _load_or_init(self) -> dict:
        if os.path.exists(self.state_path):
            with open(self.state_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "last_bar_ts": None,
            "initial_equity_usd": self.cfg.initial_equity_usd,
            "equity_usd": self.cfg.initial_equity_usd,
            "peak_equity_usd": self.cfg.initial_equity_usd,
            "max_drawdown_pct": 0.0,
            "cumulative_fees_usd": 0.0,
            "cumulative_funding_usd": 0.0,
            "n_trades": 0,
            "positions": {
                sym: {"qty": 0.0, "last_price": 0.0, "notional_usd": 0.0, "weight": 0.0}
                for sym in self.cfg.symbols
            },
        }

    def save(self) -> None:
        tmp = self.state_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)
        os.replace(tmp, self.state_path)

    def _append_csv(self, path: str, fieldnames: List[str], row: dict) -> None:
        exists = os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not exists:
                writer.writeheader()
            writer.writerow(row)

    def step(
        self,
        bar_ts: int,
        targets: Dict[str, dict],
        funding_8h_map: Dict[str, float],
        source: str,
        dry_run: bool = False,
    ) -> dict:
        """
        Process one closed 4H bar:
          1. Mark existing positions to market & accrue 4H funding (0.5 * 8H rate per 4H bar elapsed).
          2. Compare target weights against current weights; rebalance if |delta_w| >= deadband
             (or target == 0) and |delta_notional| >= min_order_usd.
          3. Deduct taker fee (cfg.fee_bps) and persist state + CSV logs.
        """
        st = self.state
        if st["last_bar_ts"] is not None and bar_ts <= st["last_bar_ts"]:
            return {
                "skipped": True,
                "reason": f"Bar {bar_ts} already processed (last_bar_ts={st['last_bar_ts']}).",
                "orders": [],
                "equity_usd": st["equity_usd"],
            }

        # Number of 4H bars elapsed since last step (for funding scaling)
        if st["last_bar_ts"] is None:
            bars_elapsed = 0.0
        else:
            bars_elapsed = max(1.0, round((bar_ts - st["last_bar_ts"]) / 14400.0))

        # 1. Mark-to-market PnL and funding accrual
        mtm_pnl = 0.0
        funding_cost = 0.0
        for sym in self.cfg.symbols:
            pos = st["positions"].setdefault(
                sym, {"qty": 0.0, "last_price": 0.0, "notional_usd": 0.0, "weight": 0.0}
            )
            px = targets[sym]["close"]
            qty = pos["qty"]
            if qty != 0.0 and pos["last_price"] > 0.0:
                mtm_pnl += qty * (px - pos["last_price"])
                # Funding: positive funding_8h means longs pay shorts (0.5x per 4H bar)
                fr_4h = 0.5 * funding_8h_map.get(sym, 0.0001) * bars_elapsed
                notional_now = qty * px
                funding_cost += notional_now * fr_4h
            pos["last_price"] = px
            pos["notional_usd"] = qty * px

        equity = max(0.0, st["equity_usd"] + mtm_pnl - funding_cost)

        # Update current weights before rebalance
        for sym in self.cfg.symbols:
            pos = st["positions"][sym]
            pos["weight"] = (pos["notional_usd"] / equity) if equity > 0 else 0.0

        # 2. Evaluate deadband-filtered rebalances
        orders = []
        total_fees = 0.0
        bar_iso = datetime.fromtimestamp(bar_ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        for sym in self.cfg.symbols:
            pos = st["positions"][sym]
            px = targets[sym]["close"]
            cur_w = pos["weight"]
            tgt_w = targets[sym]["target_weight"]

            needs_rebal = (abs(tgt_w - cur_w) >= self.cfg.deadband) or (tgt_w == 0.0 and cur_w != 0.0)
            if not needs_rebal or equity <= 0:
                continue

            tgt_notional = tgt_w * equity
            delta_notional = tgt_notional - pos["notional_usd"]
            if abs(delta_notional) < self.cfg.min_order_usd:
                continue

            delta_qty = delta_notional / px
            fee_usd = abs(delta_notional) * (self.cfg.fee_bps / 10000.0)
            total_fees += fee_usd
            side = "BUY" if delta_notional > 0 else "SELL"

            order = {
                "bar_utc": bar_iso,
                "bar_ts": bar_ts,
                "symbol": sym,
                "side": side,
                "price": round(px, 6),
                "delta_qty": round(delta_qty, 8),
                "delta_notional_usd": round(delta_notional, 2),
                "old_weight": round(cur_w, 4),
                "new_weight": round(tgt_w, 4),
                "fee_usd": round(fee_usd, 4),
                "signal": round(targets[sym]["combined_signal"], 4),
                "source": source,
            }
            orders.append(order)

            if not dry_run:
                pos["qty"] = pos["qty"] + delta_qty
                pos["notional_usd"] = pos["qty"] * px
                pos["weight"] = pos["notional_usd"] / max(1e-9, equity - fee_usd)

        equity_after = max(0.0, equity - total_fees)
        gross_lev = sum(abs(st["positions"][s]["notional_usd"]) for s in self.cfg.symbols) / max(1e-9, equity_after)
        net_lev = sum(st["positions"][s]["notional_usd"] for s in self.cfg.symbols) / max(1e-9, equity_after)

        if not dry_run:
            st["last_bar_ts"] = bar_ts
            st["equity_usd"] = round(equity_after, 4)
            st["peak_equity_usd"] = round(max(st["peak_equity_usd"], equity_after), 4)
            dd_pct = (equity_after / st["peak_equity_usd"] - 1.0) * 100.0 if st["peak_equity_usd"] > 0 else 0.0
            st["max_drawdown_pct"] = round(min(st["max_drawdown_pct"], dd_pct), 4)
            st["cumulative_fees_usd"] = round(st["cumulative_fees_usd"] + total_fees, 4)
            st["cumulative_funding_usd"] = round(st["cumulative_funding_usd"] + funding_cost, 4)
            st["n_trades"] += len(orders)
            self.save()

            for o in orders:
                self._append_csv(self.trades_csv, list(o.keys()), o)

            eq_row = {
                "bar_utc": bar_iso,
                "bar_ts": bar_ts,
                "equity_usd": round(equity_after, 4),
                "mtm_pnl_usd": round(mtm_pnl, 4),
                "funding_usd": round(-funding_cost, 4),
                "fees_usd": round(-total_fees, 4),
                "gross_lev": round(gross_lev, 4),
                "net_lev": round(net_lev, 4),
                "drawdown_pct": round(dd_pct, 4),
                "n_orders": len(orders),
                "source": source,
            }
            self._append_csv(self.equity_csv, list(eq_row.keys()), eq_row)

        return {
            "skipped": False,
            "bar_utc": bar_iso,
            "source": source,
            "mtm_pnl_usd": mtm_pnl,
            "funding_cost_usd": funding_cost,
            "fees_usd": total_fees,
            "equity_usd": equity_after,
            "gross_lev": gross_lev,
            "net_lev": net_lev,
            "orders": orders,
        }
