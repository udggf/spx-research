"""Order path for a crypto pilot (owner 20 Nov 2026: "fail hard, fail quick, turnaround quick"). DRY RUN ONLY by default.

What it does now (dry run): when the pilot's head-start book (hs50p until v1.12; hs50 from headstart_paper v1.13) decides to buy, an order intent is built exactly as a
real pilot order would be (limit = min(best ask + 1c, cap), pilot stake), the favoured side's book is re-read at once - the
moment a real order would reach the exchange - and the fill that order would have got is computed from that fresh book.
Everything goes to data/live_dryrun/intents.csv. No order is sent, no key is used.

The real path (SignerExecutor, v2 20 Nov 2026 for the owner's pilot "Pilot start monday 20 dollar") runs only when the OWNER
sets CRYPTO_LIVE_ENABLED=true and gives the process SAFE_PASSAGE_IPC_TOKEN; the signer vault must also accept the crypto
labels (SAFE_PASSAGE_CRYPTO_ENABLED, owner) and its caps must allow the stake. It posts a marketable GTC BUY at the limit,
cancels any remainder after CANCEL_AFTER_S, reads the exchange's matched size back (get_order) and settles P&L from the
market's resolution, so the daily loss stop works on real money. Ledger: data/live_pilot/intents.csv.
Hard limits in code: one order per coin and window, stake <= PILOT_MAX_STAKE, daily loss stop, HALT file.
A pilot sends real orders only if the owner also names it in CRYPTO_LIVE_STRATEGIES (headstart, v42, m3).
"""
from __future__ import annotations

import asyncio
import csv
import math
import os
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

PILOT_STAKE = float(os.getenv("CRYPTO_PILOT_STAKE_USDC", "10"))
PILOT_MAX_STAKE = 25.0                      # code ceiling: no pilot order above this, whatever the environment says
# settled pilot loss per UTC day that stops new orders (owner's setting; never above 4 x the code ceiling)
DAILY_LOSS_STOP = min(float(os.getenv("CRYPTO_PILOT_DAILY_STOP_USDC", "40")), 4 * PILOT_MAX_STAKE)
# owner 20 Nov 2026 ("I can't lose 20"): both stops count money still in OPEN bets as already lost, so the day's loss can
# never pass the daily stop and the pilot's loss can never pass its budget. The budget latches (HALT file) until a person clears it.
TOTAL_LOSS_STOP = float(os.getenv("CRYPTO_PILOT_TOTAL_STOP_USDC", "50"))
# owner 8 Dec 2026 ("I agree switch to alarm"): the DAILY stop no longer blocks orders; in its place Page's CUSUM on settled results (58% working edge
# against 50% dead) latches HALT at 2.0 (about one false alarm a month at 25 bets a day; a dead edge is found in about 110 - 140 bets).
# research/NOTE_2026-12-08_carbon-loss-minimisation-read_v1.md. The total stop (budget) stays as the hard floor. After the owner removes HALT the
# alarm counts again from the first result after the one that set it (EDGE_ALARM_FROM file holds that window start).
EDGE_ALARM_AT, EDGE_P_WORK, EDGE_P_DEAD = 2.0, 0.58, 0.50


def edge_cusum(rows: list, after_t0: int = 0) -> float:
    """Page's Bernoulli CUSUM over settled live results in window order, counting only windows after after_t0."""
    s = 0.0
    done = sorted((r for r in rows if r.get("mode") == "live" and r.get("pnl") not in ("", None) and int(r["t0"]) > after_t0),
                  key=lambda r: (int(r["t0"]), r.get("coin", "")))
    for r in done:
        win = float(r["pnl"]) > 0
        s = max(0.0, s + (math.log(EDGE_P_DEAD / EDGE_P_WORK) if win else math.log((1 - EDGE_P_DEAD) / (1 - EDGE_P_WORK))))
    return s
VAULT_URL = os.getenv("SAFE_PASSAGE_VAULT_URL", "http://127.0.0.1:8788")
SLIP, CAP = 0.01, 0.56
MIN_SHARES = 5.0                            # the 15-minute markets' orderMinSize (read 20 Nov 2026)
CANCEL_AFTER_S = 2.0                        # live mode: cancel any unfilled remainder this long after sending
SETTLE_AFTER_S = 20                         # a result is looked for from this long after the window ends (was 120; the winner was named at 29-65 s, 7 Dec 2026)
PENDING_STALE_S = 60.0                      # startup recovery: PENDING rows older than this become POST_UNKNOWN
REREAD_AFTER_S = 0.75                       # live mode: an order read that shows less than the full size is read once more after this
OPEN_BET_S = 3600.0                         # an unsettled order younger than this still counts in today's stop after midnight UTC
REQUIRED_PILOT_ENV = ("CRYPTO_PILOT_STAKE_USDC", "CRYPTO_PILOT_DAILY_STOP_USDC", "CRYPTO_PILOT_TOTAL_STOP_USDC")
# 24 Nov 2026: CRYPTO_LIVE_ENABLED alone used to switch on every pilot that read the same settings file (head start, v4.2
# and M3, each with its own budget). The owner now also NAMES the pilots that may send real orders: a comma list of
# "headstart", "v42", "m3". Unset or empty = none; a pilot that is not named stays paper only.
LIVE_STRATEGIES_ENV = "CRYPTO_LIVE_STRATEGIES"
# 25 Nov 2026 (owner: "trade during the day"): optional trading hours for REAL orders, by the UTC hour the window starts in.
# "20-13" = from 20:00 UTC up to (not including) 13:00 UTC, wrapping midnight (06:00-23:00 AEST); several ranges with commas.
# Unset or empty = every hour (as before). A value that cannot be read blocks every hour (fail closed). Owner's setting.
HOURS_ENV = "CRYPTO_PILOT_HOURS_UTC"
HOURS_REASON = "outside trading hours"
STRATEGIES = ("headstart", "v42", "m3", "newrule")   # pkg_nr1 copy (7 Dec 2026): + newrule (newrule_paper.py); nothing else changed
STANDARD_EXCHANGE = "0xE111180000d2663C0091e4f400237545B87B996B"  # polymarket.environments.PRODUCTION standard_exchange (negRisk=False)
COLS = ["t0", "coin", "side", "token", "stake", "limit", "decided_at", "sent_at", "book_at", "best_ask_decision", "best_ask_send",
        "fill_usd", "fill_shares", "fill_avg", "fee", "filled_full", "mode", "status", "reason",
        "market_id", "order_id", "outcome_up", "pnl", "books", "fill20_usd"]


def fee(p: float) -> float:
    return 0.07 * p * (1 - p)


@dataclass
class Intent:
    t0: int
    coin: str
    side: str
    token: str
    stake: float
    limit: float
    best_ask_decision: float
    decided_at: float = field(default_factory=time.time)
    market_id: str = ""
    size: float = 0.0                       # shares to order (0 = derive from stake / limit)


def make_intent(t0: int, coin: str, side: str, token: str, asks: list, stake: float = PILOT_STAKE, cap: float = CAP,
                market_id: str = "", slip: float | None = None) -> Intent | None:
    """slip None: limit = cap (head start). slip given: limit = min(best + slip, cap) (v4.2's paper rule). The share count
    is rounded down under the stake but never below the market's 5-share minimum; the stake is then what that costs at the limit."""
    if not asks:
        return None
    best = float(asks[0][0])
    # owner 20 Nov 2026 ("I listen to you"): the limit is the cap itself (56c), not best + 1c. Same ceiling, more shares
    # within it, and an order still fills if the price ticks up a cent while it travels. Paper books keep best + 1c.
    limit = round(cap if slip is None else min(best + slip, cap), 4)
    if best > cap + 1e-9:
        return None
    stake = min(stake, PILOT_MAX_STAKE)
    size = max(MIN_SHARES, math.floor(stake / limit * 100 + 1e-9) / 100)
    stake = round(size * limit, 4) if size * limit > stake else stake
    if stake > PILOT_MAX_STAKE + 1e-9:
        return None
    return Intent(t0=t0, coin=coin, side=side, token=token, stake=stake, limit=limit, best_ask_decision=best,
                  market_id=str(market_id or ""), size=size)


def fill_on(asks: list, stake: float, limit: float):
    """(usd, shares, fee) a marketable limit BUY of `stake` at `limit` would take from this book."""
    usd = sh = fe = 0.0
    for p, s in sorted((float(a), float(b)) for a, b in asks):
        if p > limit + 1e-9:
            break
        take = min(s, (stake - usd) / p)
        if take <= 0:
            break
        usd += take * p; sh += take; fe += take * fee(p)
        if usd >= stake - 1e-9:
            break
    return usd, sh, fe


class Ledger:
    def __init__(self, out: Path):
        self.out = out; out.mkdir(parents=True, exist_ok=True); self.path = out / "intents.csv"
        if self.path.exists():                                   # an older column layout: rows rewritten in the new layout
            with open(self.path, newline="", encoding="utf-8") as fh:
                old = list(csv.DictReader(fh))
                head = list(old[0].keys()) if old else []
            if old and head != COLS:
                if not set(head) <= set(COLS):                   # unknown columns: keep the file aside rather than drop data
                    self.path.replace(out / f"intents_cols{len(head)}_{int(time.time())}.csv")
                else:
                    self.replace_all(old)

    def append(self, row: dict) -> None:
        new = not self.path.exists()
        with open(self.path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            if new:
                w.writeheader()
            w.writerow({k: row.get(k, "") for k in COLS})

    def rows(self) -> list[dict]:
        if not self.path.exists():
            return []
        with open(self.path, newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))

    def replace_all(self, rows: list[dict]) -> None:
        tmp = self.path.with_suffix(".tmp")
        with open(tmp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLS); w.writeheader()
            for r in rows:
                w.writerow({k: r.get(k, "") for k in COLS})
        tmp.replace(self.path)


class VaultClient:
    """Minimal client of the Safe Passage signer vault (same wire format as src/security/signer_client.py: POST
    {action, payload} with header X-Safe-Passage-Token). The token comes from the environment and is never logged."""

    def __init__(self, url: str = VAULT_URL, token: str = "", timeout: float = 3.0):
        import httpx
        if not token:
            raise RuntimeError("SAFE_PASSAGE_IPC_TOKEN is not set for the crypto pilot")
        self.url = url; self._token = token; self._h = httpx.Client(timeout=timeout)

    def _rpc(self, action: str, payload: dict | None = None) -> dict:
        r = self._h.post(self.url, json={"action": action, "payload": payload or {}},
                         headers={"Content-Type": "application/json", "X-Safe-Passage-Token": self._token})
        data = r.json() if r.content else {}
        if r.status_code == 403 or data.get("policy_violation"):
            raise RuntimeError(f"vault refused: {data.get('error') or 'SAFE_PASSAGE_BLOCKED'}")
        if r.status_code >= 400 and not data.get("orderID") and not data.get("order_id"):
            raise RuntimeError(f"vault error: {data.get('error') or r.status_code}")
        return data

    def ping(self) -> dict:
        return self._rpc("ping")

    def create_limit_order(self, token_id: str, price: float, size: float, side: str = "BUY", post_only: bool = False,
                           station_id: str | None = None, **kw) -> dict:
        return {"token_id": str(token_id), "price": float(price), "size": float(size), "side": side.upper(),
                "post_only": bool(post_only), "station_id": station_id, **kw}

    def post_order(self, intent: dict, post_only: bool | None = None) -> dict:
        p = dict(intent)
        if post_only is not None:
            p["post_only"] = bool(post_only)
        return self._rpc("create_and_post_order", p)

    def cancel_order(self, order_id: str) -> dict:
        return self._rpc("cancel_order", {"order_id": str(order_id)})

    def get_order(self, order_id: str):
        res = self._rpc("get_order", {"order_id": str(order_id)})
        if res.get("ok") is not True:
            raise RuntimeError(f"get_order unknown: {res.get('error')}")
        return res.get("order")

    def get_orders(self) -> list[dict]:
        res = self._rpc("get_orders")
        if res.get("ok") is not True:
            raise RuntimeError(f"get_orders unknown: {res.get('error')}")
        return list(res.get("orders") or [])

    def get_balance_allowance(self, asset_type: str = "COLLATERAL", token_id: str = "") -> dict:
        return self._rpc("get_balance_allowance", {"asset_type": str(asset_type).upper(), "token_id": str(token_id)})


def trading_hours() -> set[int] | None:
    """UTC hours in which real orders may be sent: None = no restriction; an empty set = unreadable setting (block all)."""
    raw = os.getenv(HOURS_ENV, "").strip()
    if not raw:
        return None
    hours: set[int] = set()
    try:
        for part in raw.split(","):
            lo, hi = (int(x) for x in part.strip().split("-"))
            if not (0 <= lo <= 23 and 0 <= hi <= 24) or lo == hi:
                return set()
            hours |= set(range(lo, hi)) if lo < hi else set(range(lo, 24)) | set(range(0, hi))
    except ValueError:
        return set()
    return hours


def hours_block(t0: int) -> str:
    """'' when a window starting at t0 may be traded, else the reason."""
    hours = trading_hours()
    if hours is None:
        return ""
    raw = os.getenv(HOURS_ENV, "").strip()
    if not hours:
        return f"{HOURS_REASON}: {HOURS_ENV}={raw!r} cannot be read, so no hour is allowed"
    h = datetime.fromtimestamp(int(t0), timezone.utc).hour
    return "" if h in hours else f"{HOURS_REASON}: window starts {h:02d}:xx UTC, allowed {raw} UTC"


def live_strategies() -> set[str]:
    """The pilots the owner named in CRYPTO_LIVE_STRATEGIES (lower case)."""
    return {x.strip().lower() for x in os.getenv(LIVE_STRATEGIES_ENV, "").split(",") if x.strip()}


def strategy_live(name: str) -> bool:
    """True only for a known pilot name that the owner listed. A typo in the list matches nothing."""
    nm = str(name).strip().lower()
    return nm in STRATEGIES and nm in live_strategies()


def missing_pilot_env() -> list[str]:
    """Return any required explicit pilot stake/stop env vars that are unset or blank (no silent defaults)."""
    return [k for k in REQUIRED_PILOT_ENV if not os.getenv(k, "").strip()]


def _allowance_for_exchange(ba: dict, exchange: str) -> float | None:
    """Extract spender allowance in base units (1e6) for `exchange` from a vault get_balance_allowance reply."""
    allowances = ba.get("allowances")
    if isinstance(allowances, dict):
        target = exchange.lower()
        for k, v in allowances.items():
            if str(k).lower() == target:
                try:
                    return float(v)
                except (TypeError, ValueError):
                    return None
        return 0.0
    if ba.get("allowance") not in (None, ""):
        try:
            return float(ba["allowance"])
        except (TypeError, ValueError):
            return None
    return None


def check_live_preflight(client, min_usdc: float, exchange: str = STANDARD_EXCHANGE) -> tuple[bool, str]:
    """Startup preflight for every crypto live pilot: requires explicit stake/stop env vars, vault ping, and
    collateral balance + spending allowance for `exchange` both >= `min_usdc`. Fails closed if any check is short
    or missing (never guesses or falls back to silent defaults)."""
    miss = missing_pilot_env()
    if miss:
        return False, f"missing explicit env var(s): {', '.join(miss)}"
    if hasattr(client, "ping"):
        client.ping()
    if not hasattr(client, "get_balance_allowance"):
        return False, "vault client lacks get_balance_allowance"
    ba = client.get_balance_allowance(asset_type="COLLATERAL")
    if not isinstance(ba, dict) or ba.get("ok") is not True or ba.get("balance") is None:
        err = ba.get("error") if isinstance(ba, dict) else repr(ba)
        return False, f"collateral balance check failed: {err}"
    bal_usdc = float(ba["balance"]) / 1e6
    if bal_usdc + 1e-9 < float(min_usdc):
        return False, f"collateral balance ${bal_usdc:.2f} < min order ${min_usdc:.2f}"
    allow_raw = _allowance_for_exchange(ba, exchange)
    if allow_raw is None:
        return False, f"collateral allowance missing from vault reply for {exchange} (balance ${bal_usdc:.2f})"
    allow_usdc = allow_raw / 1e6
    if allow_usdc + 1e-9 < float(min_usdc):
        return False, f"collateral allowance ${allow_usdc:.2f} for {exchange} < min order ${min_usdc:.2f}"
    return True, f"ok (balance ${bal_usdc:.2f}, allowance ${allow_usdc:.2f} on {exchange[:10]}...)"


def market_fee_meta(m: dict | None) -> dict:
    """Extract Gamma market feeType and feeSchedule.rate for decision logging (fee formula stays 0.07 until owner agrees)."""
    out: dict = {}
    if not isinstance(m, dict):
        return out
    if m.get("feeType") is not None:
        out["fee_type"] = str(m["feeType"])
    fs = m.get("feeSchedule")
    if isinstance(fs, dict) and fs.get("rate") is not None:
        out["fee_rate"] = float(fs["rate"])
    return out


class DryRunExecutor:
    """Re-reads the book with `read_book` (async callable token -> (book, err, t)) and records what the order would get."""
    mode = "dry-run"

    def __init__(self, out: Path, read_book):
        self.ledger = Ledger(out); self.read_book = read_book; self.sent: set = set()

    def blocked(self, it: Intent) -> str:
        if (self.ledger.out / "HALT").exists():
            return "HALT file present"
        if (it.t0, it.coin) in self.sent:
            return "already sent this window"
        if it.stake <= 0 or it.stake > PILOT_MAX_STAKE:
            return f"stake {it.stake} outside (0, {PILOT_MAX_STAKE}]"
        return ""

    async def submit(self, it: Intent) -> dict:
        row = dict(asdict(it)); row.update(mode=self.mode, decided_at=round(it.decided_at - it.t0, 3))
        why = self.blocked(it)
        if why:
            row.update(status="BLOCKED", reason=why); self.ledger.append(row); return row
        self.sent.add((it.t0, it.coin)); row["sent_at"] = round(time.time() - it.t0, 3)
        try:
            book, err, tb = await self.read_book(it.token, it.t0)
        except Exception as exc:  # noqa: BLE001
            book, err, tb = {"asks": []}, repr(exc)[:60], None
        row["book_at"] = tb
        asks = book.get("asks") or []
        row["best_ask_send"] = asks[0][0] if asks else ""
        if err:
            row.update(status="NO_BOOK", reason=err); self.ledger.append(row); return row
        usd, sh, fe = fill_on(asks, it.stake, it.limit)
        row.update(fill_usd=round(usd, 4), fill_shares=round(sh, 4), fill_avg=round(usd / sh, 4) if sh else "", fee=round(fe, 4),
                   filled_full=int(usd >= it.stake - 0.01), status="WOULD_FILL" if sh > 0 else "WOULD_MISS",
                   reason="" if sh > 0 else f"best ask at send {row['best_ask_send']} > limit {it.limit}")
        self.ledger.append(row); return row


class FillProbe(DryRunExecutor):
    """Measurement only (owner 20 Nov 2026: "We need to measure that, paper actually doesn't measure this"): for EVERY
    head-start paper buy, the favoured side's book is re-read at once and the fill a real order would have got is
    recorded at the paper size ($50) and at the pilot size ($20). Runs whether or not the live pilot is on; never sends
    anything. Ledger: data/fill_probe/intents.csv; lab/fill_check.py turns it into fill-adjusted paper P&L."""
    mode = "probe"

    def blocked(self, it: Intent) -> str:
        if (self.ledger.out / "HALT").exists():
            return "HALT file present"
        return "already probed" if (it.t0, it.coin, it.side) in self.sent else ""

    async def probe(self, it: Intent, books: str, small: float = 20.0) -> dict:
        row = dict(asdict(it)); row.update(mode=self.mode, books=books)
        if self.blocked(it):
            return row
        self.sent.add((it.t0, it.coin, it.side)); row["sent_at"] = round(time.time() - it.t0, 3)
        try:
            book, err, tb = await self.read_book(it.token, it.t0)
        except Exception as exc:  # noqa: BLE001
            book, err, tb = {"asks": []}, repr(exc)[:60], None
        asks = book.get("asks") or []; row.update(book_at=tb, best_ask_send=asks[0][0] if asks else "")
        if err:
            row.update(status="NO_BOOK", reason=err); self.ledger.append(row); return row
        usd, sh, fe = fill_on(asks, it.stake, it.limit); usd20 = fill_on(asks, min(small, it.stake), it.limit)[0]
        row.update(fill_usd=round(usd, 4), fill_shares=round(sh, 4), fill_avg=round(usd / sh, 4) if sh else "", fee=round(fe, 4),
                   filled_full=int(usd >= it.stake - 0.01), fill20_usd=round(usd20, 4), decided_at=round(it.decided_at - it.t0, 3),
                   status="WOULD_FILL" if sh > 0 else "WOULD_MISS",
                   reason="" if sh > 0 else f"best ask at re-read {row['best_ask_send']} > limit {it.limit}")
        self.ledger.append(row); return row


class SignerExecutor(DryRunExecutor):
    """REAL orders through the Safe Passage vault. Never constructed unless the owner sets CRYPTO_LIVE_ENABLED=true."""
    mode = "live"

    def __init__(self, out: Path, read_book, client, strategy: str | None = None):
        if os.getenv("CRYPTO_LIVE_ENABLED", "false").strip().lower() != "true":
            raise RuntimeError("CRYPTO_LIVE_ENABLED is not true: live crypto orders are the owner's switch")
        if strategy is not None and not strategy_live(strategy):
            raise RuntimeError(f"'{strategy}' is not named in {LIVE_STRATEGIES_ENV}: this pilot is not switched on by the owner")
        super().__init__(out, read_book); self.client = client; self.strategy = strategy
        self._lock_dir = self.ledger.out / "locks"
        self._lock_dir.mkdir(parents=True, exist_ok=True)
        self._recover_stale_pending()

    def _lock_path(self, t0: int, coin: str) -> Path:
        return self._lock_dir / f"{int(t0)}_{coin}.lock"

    @staticmethod
    def _is_stale_pending(r: dict, now_s: float) -> bool:
        if r.get("mode") != "live" or r.get("status") != "PENDING":
            return False
        try:
            sent_ts = int(r["t0"]) + float(r.get("sent_at") or 0.0)
        except (KeyError, TypeError, ValueError):
            sent_ts = 0.0
        return now_s - sent_ts > PENDING_STALE_S

    def _cancel_orphan(self, r: dict) -> tuple[str, str]:
        """For a row a stopped process left PENDING: cancel the ONE open order that matches it exactly (token, BUY, price =
        the row's limit, size = the size that row would have sent). Returns (order id or "", note). Never raises, never
        cancels on an ambiguous or partial match, never calls cancel_all."""
        if not hasattr(self.client, "get_orders"):
            return "", "open orders not readable"
        try:
            limit = float(r["limit"]); stake = float(r["stake"])
            size = max(MIN_SHARES, math.floor(stake / limit * 100 + 1e-9) / 100)
            matches = []
            for o in (self.client.get_orders() or []):
                try:
                    ok = (str(o.get("asset_id") or o.get("token_id") or "") == str(r.get("token"))
                          and str(o.get("side") or "").upper() == "BUY"
                          and abs(float(o["price"]) - limit) <= 1e-9 and abs(float(o["original_size"]) - size) <= 0.01)
                except (KeyError, TypeError, ValueError, AttributeError):
                    ok = False
                if ok:
                    matches.append(o)
        except Exception as exc:  # noqa: BLE001
            return "", f"open orders read failed {exc!r}"[:120]
        if not matches:
            return "", "no matching open order"
        if len(matches) > 1:
            return "", f"{len(matches)} ambiguous open orders: none cancelled"
        oid = str(matches[0].get("id") or matches[0].get("order_id") or "")
        if not oid:
            return "", "matching open order has no id"
        try:
            c = self.client.cancel_order(oid)
            return oid, f"found resting {oid}, cancel: {c}"[:160]
        except Exception as exc:  # noqa: BLE001
            return oid, f"found resting {oid}, CANCEL FAILED {exc!r}"[:160]

    def _promote_stale(self, notes: dict) -> int:
        """Fresh read, then write, with nothing awaited in between: a stale PENDING row becomes POST_UNKNOWN (full stake
        still at risk; a person reconciles it). `notes` maps (t0, coin) -> (order id, note) from _cancel_orphan."""
        rows = self.ledger.rows(); now_s = time.time(); n = 0
        for r in rows:
            if not self._is_stale_pending(r, now_s):
                continue
            oid, note = notes.get((int(r["t0"]), r.get("coin")), ("", ""))
            r["status"] = "POST_UNKNOWN"; r["reason"] = ("process stopped mid-order" + (f" | {note}" if note else ""))[:300]
            if oid:
                r["order_id"] = oid
            n += 1
        if n:
            self.ledger.replace_all(rows)
        return n

    def _recover_stale_pending(self) -> int:
        """Startup (nothing else is running yet): every PENDING row older than PENDING_STALE_S (60 s) is promoted to
        POST_UNKNOWN, after a try at cancelling its order if that order is still resting."""
        now_s = time.time()
        stale = [r for r in self.ledger.rows() if self._is_stale_pending(r, now_s)]
        notes = {(int(r["t0"]), r.get("coin")): self._cancel_orphan(r) for r in stale}
        return self._promote_stale(notes) if stale else 0

    async def recover_when_stale(self) -> int:
        """Run once right after start, as a background task. Startup recovery leaves a PENDING row younger than
        PENDING_STALE_S alone (it could be another process's order in flight). If such a row exists, this waits until it
        is old enough and recovers it then, instead of at the next settle up to a window later (Antigravity, 24 Nov 2026:
        a resting order of a process that stopped and restarted within a minute could sit uncancelled for ~14 minutes)."""
        try:
            now_s = time.time(); ages = []
            for r in self.ledger.rows():
                if r.get("mode") == "live" and r.get("status") == "PENDING":
                    try:
                        ages.append(now_s - (int(r["t0"]) + float(r.get("sent_at") or 0.0)))
                    except (KeyError, TypeError, ValueError):
                        ages.append(PENDING_STALE_S + 1.0)
            if not ages:
                return 0
            await asyncio.sleep(max(0.0, PENDING_STALE_S - min(ages)) + 1.0)
            return await self.recover_pending()
        except Exception as exc:  # noqa: BLE001 - never stops the recorder
            print(f"LIVE PILOT recovery after start failed: {exc!r}", flush=True)
            return 0

    async def recover_pending(self) -> int:
        """The same recovery while the loop runs (called before every settle): a restart less than 60 s after a stopped
        order leaves a PENDING row that startup recovery was too early for. An order of THIS process is never touched:
        its whole path takes well under PENDING_STALE_S."""
        now_s = time.time()
        stale = [dict(r) for r in self.ledger.rows() if self._is_stale_pending(r, now_s)]
        if not stale:
            return 0
        notes = {}
        for r in stale:
            notes[(int(r["t0"]), r.get("coin"))] = await asyncio.to_thread(self._cancel_orphan, r)
        return self._promote_stale(notes)

    def _replace_pending(self, t0: int, coin: str, final_row: dict) -> None:
        """Replace this order's PENDING row in place (preserving any concurrent rows appended meanwhile)."""
        rows = self.ledger.rows()
        replaced = False
        for i in range(len(rows) - 1, -1, -1):
            r = rows[i]
            if r.get("mode") == "live" and int(r.get("t0") or 0) == int(t0) and r.get("coin") == coin and r.get("status") == "PENDING":
                rows[i] = {k: final_row.get(k, "") for k in COLS}
                replaced = True
                break
        if replaced:
            self.ledger.replace_all(rows)
        else:
            self.ledger.append(final_row)

    def blocked(self, it: Intent) -> str:
        why = super().blocked(it)
        if why:
            return why
        why = hours_block(it.t0)
        if why:
            return why
        if self._lock_path(it.t0, it.coin).exists():
            return "already locked for this window"
        for r in self.ledger.rows():
            if (r.get("mode") == "live" and int(r.get("t0") or 0) == int(it.t0)
                    and r.get("coin") == it.coin and r.get("status") != "BLOCKED"):
                return f"already attempted this window in ledger ({r.get('status')})"
        return ""

    @staticmethod
    def _at_risk(r: dict) -> float:
        """Loss to count for one live row: settled P&L if settled; else everything the order could have spent (PENDING,
        POST_UNKNOWN, FILL_UNKNOWN and SENT_CANCEL_FAILED count at full stake). A FILLED / PARTIAL row counts what it
        paid (fill_usd is the real price when the exchange's reply gave it, else the limit) plus the fee."""
        if r.get("pnl") not in ("", None):
            return -float(r["pnl"])
        if r.get("status") in ("BLOCKED", "ERROR", "REFUSED", "NOT_FILLED"):
            return 0.0
        if r.get("status") in ("FILLED", "PARTIAL") and r.get("fill_usd") not in ("", None):
            return float(r["fill_usd"]) + float(r.get("fee") or 0)
        return float(r.get("stake") or 0)

    def day_loss(self) -> float:
        """Lost or at risk today (UTC, by the window's start). A bet opened just before midnight is still open after
        it: while unsettled and younger than OPEN_BET_S it keeps counting, so the new day cannot start with a full
        allowance on top of money still at risk. Once settled it belongs to the day its window started."""
        day = datetime.now(timezone.utc).strftime("%Y-%m-%d"); now_s = time.time(); tot = 0.0
        for r in self.ledger.rows():
            if r.get("mode") != "live":
                continue
            t0 = int(r["t0"])
            today = datetime.fromtimestamp(t0, timezone.utc).strftime("%Y-%m-%d") == day
            # Head-start submits at t0 - 5 s, so for the 00:00 UTC window now_s - t0 is -5 s while t0 is already
            # tomorrow's UTC date: allow up to 60 s before t0 so that open order is counted by day_loss() immediately.
            still_open = r.get("pnl") in ("", None) and -60.0 <= now_s - t0 < OPEN_BET_S
            if today or still_open:
                tot += self._at_risk(r)
        return tot

    def total_loss(self) -> float:
        return sum(self._at_risk(r) for r in self.ledger.rows() if r.get("mode") == "live")

    async def submit(self, it: Intent) -> dict:
        """Marketable GTC BUY at the limit, unfilled remainder cancelled after CANCEL_AFTER_S, then the exchange's own
        matched size is read back (get_order). Network calls run in a worker thread: the head-start loop never waits on them."""
        row = dict(asdict(it)); row.update(mode=self.mode)
        why = self.blocked(it)
        if not why:                                                    # owner 8 Dec 2026: the edge-loss alarm in place of the daily stop
            fp = self.ledger.out / "EDGE_ALARM_FROM"
            after = int(fp.read_text().strip() or 0) if fp.exists() else 0
            rows = self.ledger.rows(); ea = edge_cusum(rows, after)
            if ea >= EDGE_ALARM_AT - 1e-9:
                why = f"edge-loss alarm: CUSUM {ea:.2f} >= {EDGE_ALARM_AT:.1f} (results look like no edge)"
                last = max(int(r["t0"]) for r in rows if r.get("mode") == "live" and r.get("pnl") not in ("", None))
                fp.write_text(f"{last}\n")                             # after the owner clears HALT, counting restarts after this window
                (self.ledger.out / "HALT").write_text(f"edge-loss alarm: CUSUM {ea:.2f} >= {EDGE_ALARM_AT:.1f} at "
                                                      f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC\n")
        if not why and self.total_loss() + it.stake > TOTAL_LOSS_STOP + 1e-9:
            why = f"pilot budget: ${self.total_loss():.2f} lost or at risk + ${it.stake:.2f} would pass ${TOTAL_LOSS_STOP:.2f}"
            settled = -sum(float(r["pnl"]) for r in self.ledger.rows() if r.get("mode") == "live" and r.get("pnl") not in ("", None))
            if settled + it.stake > TOTAL_LOSS_STOP + 1e-9:            # SETTLED losses used the budget: latch until a person clears it
                (self.ledger.out / "HALT").write_text(f"pilot budget ${TOTAL_LOSS_STOP:.2f} used by settled losses "
                                                      f"(${settled:.2f}) {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC\n")
        if why:
            row.update(status="BLOCKED", reason=why); self.ledger.append(row); return row

        # Fix 3: OS-atomic exclusive lock file prevents two processes deciding in the same instant from both sending.
        lock_path = self._lock_path(it.t0, it.coin)
        try:
            fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            try:
                os.write(fd, f"{os.getpid()} {time.time():.3f}\n".encode("ascii"))
            finally:
                os.close(fd)
        except FileExistsError:
            row.update(status="BLOCKED", reason="already locked by another process for this window")
            self.ledger.append(row); return row

        # Fix 2: Write PENDING row to disk BEFORE the first await (counts full stake at risk and blocks duplicates/crashes).
        key = (int(it.t0), it.coin)
        self.sent.add(key); row["sent_at"] = round(time.time() - it.t0, 3); row["decided_at"] = round(it.decided_at - it.t0, 3)
        row.update(status="PENDING", reason="in-flight before post_order")
        self.ledger.append(row)

        oid = None
        st_post = ""
        reply_shares = 0.0
        reply_px = None                      # average price of the shares matched at placement, when the reply gives it
        cancel_reply = None
        size = it.size or math.floor(it.stake / it.limit * 100 + 1e-9) / 100   # round DOWN: price x size never exceeds the stake
        try:
            order = self.client.create_limit_order(token_id=it.token, price=it.limit, size=size, side="BUY",
                                                   post_only=False, station_id=f"CRYPTO_{it.coin}")
            resp = await asyncio.to_thread(self.client.post_order, order, False)
            oid = resp.get("orderID") or resp.get("order_id") or resp.get("id")
            ok = resp.get("ok", resp.get("success", True)) is not False and bool(oid)
            row.update(status="SENT" if ok else "REFUSED", reason=str(resp)[:200], order_id=oid or "")
            if ok:
                st_post = str(resp.get("status", "")).lower()
                taking_raw = resp.get("taking_amount")
                if taking_raw not in (None, ""):
                    try:
                        tv = float(taking_raw)
                        if 0.0 < tv <= size * 1.001:
                            reply_shares = tv
                        elif tv > size * 1.001:
                            row["reason"] = (row["reason"] + f" | ignored taking_amount={taking_raw} (> size {size}, unknown units)")[:300]
                    except (TypeError, ValueError):
                        row["reason"] = (row["reason"] + f" | unparseable taking_amount={taking_raw!r}")[:300]
                if reply_shares > 0.0 and resp.get("making_amount") not in (None, ""):
                    # A BUY's making_amount is the dollars paid and taking_amount the shares received, so their ratio is
                    # the average price whatever the units. Used only if it is a possible price for this order (above 0
                    # and not above the limit: a BUY never fills above its limit); otherwise the limit is booked as before.
                    try:
                        px_r = float(resp["making_amount"]) / float(taking_raw)
                        if 0.0 < px_r <= float(it.limit) + 1e-9:
                            reply_px = px_r
                        else:
                            row["reason"] = (row["reason"] + f" | ignored reply price {px_r:.4f} (limit {it.limit})")[:300]
                    except (TypeError, ValueError, ZeroDivisionError):
                        pass
                # Fix 1: Skip cancel ONLY when reply taking_amount is in [size - 1e-6, size * 1.001] OR get_order confirms size_matched >= size.
                fully_matched = (st_post == "matched" and (size - 1e-6) <= reply_shares <= size * 1.001)
                if not fully_matched and st_post == "matched":
                    try:
                        o0 = await asyncio.to_thread(self.client.get_order, str(oid))
                        if isinstance(o0, dict) and float(o0.get("size_matched") or 0.0) >= size - 1e-6:
                            fully_matched = True
                    except Exception:  # noqa: BLE001 - fall through to cancel after CANCEL_AFTER_S
                        fully_matched = False
                if not fully_matched:
                    await asyncio.sleep(CANCEL_AFTER_S)                # never leave a remainder resting into the window
                    try:
                        c = await asyncio.to_thread(self.client.cancel_order, str(oid))
                        cancel_reply = c
                        row["reason"] = (row["reason"] + f" | cancel: {c}")[:300]
                    except Exception as exc:  # noqa: BLE001
                        row["reason"] = (row["reason"] + f" | CANCEL FAILED {exc!r}")[:300]
                        row["status"] = "SENT_CANCEL_FAILED"
        except Exception as exc:  # noqa: BLE001
            if "vault refused:" in str(exc):
                row.update(status="ERROR", reason=repr(exc)[:200])
            else:
                # Fix 4 & 5: Cautious count (POST_UNKNOWN at full stake). Only cancel if get_orders yields ONE exact
                # match on token, side BUY, price == it.limit (within 1e-9), and original_size == size (within 0.01).
                row.update(status="POST_UNKNOWN", reason=repr(exc)[:200])
                if hasattr(self.client, "get_orders"):
                    try:
                        open_orders = await asyncio.to_thread(self.client.get_orders) or []
                        matches = []
                        for o in open_orders:
                            tok_ok = str(o.get("asset_id") or o.get("token_id") or "") == str(it.token)
                            side_ok = str(o.get("side") or "").upper() == "BUY"
                            try:
                                px_ok = abs(float(o["price"]) - float(it.limit)) <= 1e-9
                                sz_ok = abs(float(o["original_size"]) - float(size)) <= 0.01
                            except (KeyError, TypeError, ValueError):
                                px_ok = sz_ok = False
                            if tok_ok and side_ok and px_ok and sz_ok:
                                matches.append(o)
                        if len(matches) == 1 and (matches[0].get("id") or matches[0].get("order_id")):
                            oid = str(matches[0].get("id") or matches[0].get("order_id"))
                            row["order_id"] = oid
                            try:
                                c = await asyncio.to_thread(self.client.cancel_order, oid)
                                row["reason"] = (row["reason"] + f" | found & cancelled {oid}: {c}")[:300]
                                row["status"] = "SENT"
                            except Exception as cexc:  # noqa: BLE001
                                row["reason"] = (row["reason"] + f" | found {oid} CANCEL FAILED {cexc!r}")[:300]
                                row["status"] = "SENT_CANCEL_FAILED"
                        elif len(matches) > 1:
                            row["reason"] = (row["reason"] + f" | {len(matches)} ambiguous open orders: none cancelled")[:300]
                    except Exception as gexc:  # noqa: BLE001
                        row["reason"] = (row["reason"] + f" | get_orders failed {gexc!r}")[:300]

        if oid and row["status"] in ("SENT", "SENT_CANCEL_FAILED"):
            rs = min(float(size), reply_shares)                  # shares matched at placement, by the exchange's reply

            def book(sh: float, px: float) -> float:
                """Dollars for `sh` shares: the reply's shares at the reply's average price when it gave one, any later
                shares (matched while the remainder rested) and everything else at the order's own price."""
                return rs * reply_px + max(0.0, sh - rs) * px if (reply_px is not None and sh >= rs > 0.0) else sh * px

            try:
                o = await asyncio.to_thread(self.client.get_order, str(oid))
                ord_shares = float(o.get("size_matched") or 0.0) if isinstance(o, dict) else 0.0
                # Fix 1: Book max(capped reply_shares, ord_shares); a "matched" reply with 0 readable shares -> FILL_UNKNOWN.
                sh = max(rs, ord_shares)
                if sh < size - 1e-6 and row["status"] == "SENT":
                    # The matched size can lag the cancel by a moment. A short read is repeated once before it is believed.
                    await asyncio.sleep(REREAD_AFTER_S)
                    try:
                        o2 = await asyncio.to_thread(self.client.get_order, str(oid))
                        if isinstance(o2, dict):
                            o = o2; sh = max(sh, float(o2.get("size_matched") or 0.0))
                    except Exception as exc2:  # noqa: BLE001 - the first read stands; zero shares are then not trusted
                        o = None; row["reason"] = (row["reason"] + f" | re-read failed {exc2!r}")[:300]
                px = float((o.get("price") if isinstance(o, dict) else None) or it.limit)
                if st_post == "matched" and sh <= 0.0:
                    row["status"] = "FILL_UNKNOWN"
                    row["reason"] = (row["reason"] + " | matched reply but 0 shares readable")[:300]
                elif sh <= 0.0 and row["status"] == "SENT" and not self._order_is_dead(o, cancel_reply, str(oid)):
                    # "Not filled" costs nothing in the stops, so it needs proof: the cancel reply lists this order as
                    # cancelled, or the order read says CANCELED. Without either the full stake stays counted.
                    row["status"] = "FILL_UNKNOWN"
                    row["reason"] = (row["reason"] + " | 0 shares read but the cancel is not confirmed")[:300]
                else:
                    usd = book(sh, px)
                    avg = usd / sh if sh else 0.0
                    row.update(fill_shares=round(sh, 4), fill_usd=round(usd, 4), fill_avg=round(avg, 4) if sh else "",
                               fee=round(sh * fee(avg), 4) if sh else 0.0, filled_full=int(sh >= size - 1e-6 or usd >= it.stake - 0.01))
                    if row["status"] == "SENT":
                        row["status"] = "FILLED" if (sh >= size - 1e-6 or usd >= it.stake - 0.01) else ("PARTIAL" if sh > 0 else "NOT_FILLED")
            except Exception as exc:  # noqa: BLE001
                if rs > 0.0:
                    usd = book(rs, float(it.limit)); avg = usd / rs
                    row.update(fill_shares=round(rs, 4), fill_usd=round(usd, 4), fill_avg=round(avg, 4),
                               fee=round(rs * fee(avg), 4), filled_full=int(rs >= size - 1e-6 or usd >= it.stake - 0.01))
                row["status"] = "FILL_UNKNOWN"; row["reason"] = (row["reason"] + f" | get_order failed {exc!r}")[:300]
        self._replace_pending(it.t0, it.coin, row)
        return row

    @staticmethod
    def _order_is_dead(o, cancel_reply, oid: str) -> bool:
        """True when the exchange itself says this order is cancelled: the cancel reply lists it under `canceled` (and
        not under `not_canceled`), or the order read's status is CANCELED."""
        if isinstance(o, dict) and str(o.get("status") or "").upper() in ("CANCELED", "CANCELLED", "ORDER_STATUS_CANCELED"):
            return True
        if isinstance(cancel_reply, dict):
            refused = cancel_reply.get("not_canceled") or {}
            done = cancel_reply.get("canceled") or []
            if oid in (refused if isinstance(refused, (dict, list, tuple, set)) else ()):
                return False
            return oid in [str(x) for x in (done if isinstance(done, (list, tuple, set)) else ())]
        return False

    async def settle(self, market_outcome) -> int:
        """Books P&L for filled live rows whose market has resolved. `market_outcome(market_id)` -> 1 (Up won), 0, or None.
        Rows whose fill is unknown are left for a person to check against the wallet."""
        try:
            await self.recover_pending()
        except Exception as exc:  # noqa: BLE001 - recovery must never stop the settlement
            print(f"LIVE PILOT pending-order recovery error: {exc!r}", flush=True)

        def due(r: dict) -> bool:
            return (r.get("mode") == "live" and r.get("pnl") in ("", None) and bool(r.get("market_id"))
                    and r.get("status") in ("FILLED", "PARTIAL", "SENT_CANCEL_FAILED") and int(r["t0"]) + 900 + SETTLE_AFTER_S <= time.time())

        ups: dict = {}
        for mid in sorted({r["market_id"] for r in self.ledger.rows() if due(r)}):   # network first, on a throwaway snapshot
            up = await market_outcome(mid)
            if up is not None:
                ups[mid] = int(up)
        if not ups:
            return 0
        # Fresh read, then write, with nothing awaited in between: an order that finished while the outcomes were being
        # read keeps its final row (the old code wrote the earlier snapshot back and turned it into PENDING again).
        rows = self.ledger.rows(); n = 0
        for r in rows:
            if not due(r) or r["market_id"] not in ups:
                continue
            up = ups[r["market_id"]]
            sh = float(r.get("fill_shares") or 0); usd = float(r.get("fill_usd") or 0); fe = float(r.get("fee") or 0)
            win = (up == 1) == (r["side"] == "UP")
            r["outcome_up"] = up; r["pnl"] = round((sh if win else 0.0) - usd - fe, 4); n += 1
        if n:
            self.ledger.replace_all(rows)
        return n
