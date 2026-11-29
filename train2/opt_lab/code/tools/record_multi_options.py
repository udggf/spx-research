"""Multi-Market +/-10% Option Chain Recorder (SPY, Mag 7 via CBOE Delayed Quotes; KOSPI 200 via Read-Only IBKR).

Data Sources & Delay Disclosure (Audit Item G.1):
  1. US Equities/ETF (`SPY`, `NVDA`, `TSLA`, `AAPL`, `MSFT`, `AMZN`, `GOOGL`, `META`):
     Fetches DELAYED option chains (~15m delayed) via `curl` from `https://cdn.cboe.com/api/global/delayed_quotes/options/{SYM}.json`
     — NOT from IBKR and NOT real-time live data. Stores the feed's own timestamp (`feed_ts_utc`, `quote_ts_raw`),
     local receive time (`received_ts_utc`), `is_delayed=1`, `data_type=3`, and filters strictly to standard OSI
     roots (`option_root == symbol`, rejecting binary/flex roots such as `B1SPY`, `B1SLA`, `B1VDA`).
  2. KOSPI 200 (`K200` on `KSE`):
     Connects ONLY with `readonly=True` to IB Gateway (`reqMarketDataType(3)`), qualifies K200 contracts in batches,
     filters to `+/-band_pct` of spot and `0 <= DTE <= max_dte`, normalizes expiry to ISO `YYYY-MM-DD`, records
     `multiplier`, `trading_class`, and actual `is_delayed` / `data_type`, commits per batch, and NEVER imports or
     places any order.
  3. Market Hours & No-Expired-0DTE Enforcement (Audit Item G.2):
     - US Regular Hours: Mon-Fri `09:30:00 <= ET < 16:00:00`
     - Korean Regular Hours (KRX K200 derivatives): Mon-Fri `09:00:00 <= KST < 15:45:00`
     Never records 0DTE contracts after session close.
"""
from __future__ import annotations

import argparse
import logging
import json
import math
import re
import sqlite3
import subprocess
import time as systime
from datetime import date, datetime, time as dtime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
KST = ZoneInfo("Asia/Seoul")
MAG7_AND_SPY = ["SPY", "NVDA", "TSLA", "AAPL", "MSFT", "AMZN", "GOOGL", "META"]
OSI_RE = re.compile(r"^([A-Z0-9]+?)(\d{6})([CP])(\d{8})$")


def setup_logger(log_file: Path) -> logging.Logger:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("record_multi_options")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S")
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(sh)
    return logger


def _opt_float(val: Any, min_val: float | None = None) -> float | None:
    """Convert numeric field to finite float or None (SQL NULL). Rejects None, NaN, inf, and values < min_val."""
    if val is None or isinstance(val, bool):
        return None
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(f):
        return None
    if min_val is not None and f < min_val:
        return None
    return f


def _opt_int(val: Any, min_val: int = 0) -> int | None:
    """Convert numeric field to int or None (SQL NULL). Safely handles NaN without raising ValueError."""
    f = _opt_float(val)
    if f is None:
        return None
    iv = int(round(f)) if abs(f - round(f)) < 1e-6 else int(f)
    if iv < min_val:
        return None
    return iv


def is_us_market_open(now_utc: datetime | None = None) -> bool:
    """Return True during US regular session (Mon-Fri, 09:30:00 <= ET < 16:00:00)."""
    dt = (now_utc or datetime.now(timezone.utc)).astimezone(ET)
    if dt.weekday() >= 5:
        return False
    return dtime(9, 30, 0) <= dt.time() < dtime(16, 0, 0)


def is_kr_market_open(now_utc: datetime | None = None) -> bool:
    """Return True during Korean KRX derivatives session (Mon-Fri, 09:00:00 <= KST < 15:45:00)."""
    dt = (now_utc or datetime.now(timezone.utc)).astimezone(KST)
    if dt.weekday() >= 5:
        return False
    return dtime(9, 0, 0) <= dt.time() < dtime(15, 45, 0)


def normalize_expiry(raw_exp: str) -> str | None:
    s = str(raw_exp or "").strip()
    if re.fullmatch(r"\d{8}", s):
        return f"{s[:4]}-{s[4:6]}-{s[6:8]}"
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return s
    return None


def parse_cboe_feed_ts_utc(raw_ts: Any, fallback_utc: int) -> int:
    if not raw_ts:
        return fallback_utc
    s = str(raw_ts).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            dt = datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
            return int(dt.timestamp())
        except ValueError:
            continue
    return fallback_utc


def init_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")

    # Migrate legacy pre-audit table if present without option_root / feed_ts_utc
    existing_cols = [r[1] for r in conn.execute("PRAGMA table_info(option_quotes_10pct)").fetchall()]
    if existing_cols and "option_root" not in existing_cols:
        ts_bak = int(datetime.now(timezone.utc).timestamp())
        conn.execute(f"ALTER TABLE option_quotes_10pct RENAME TO option_quotes_10pct_legacy_{ts_bak}")
        conn.commit()
    existing_u_cols = [r[1] for r in conn.execute("PRAGMA table_info(underlying_quotes)").fetchall()]
    if existing_u_cols and "feed_ts_utc" not in existing_u_cols:
        ts_bak = int(datetime.now(timezone.utc).timestamp())
        conn.execute(f"ALTER TABLE underlying_quotes RENAME TO underlying_quotes_legacy_{ts_bak}")
        conn.commit()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS underlying_quotes (
        feed_ts_utc INTEGER,
        received_ts_utc INTEGER,
        symbol TEXT,
        market TEXT,
        spot REAL,
        is_delayed INTEGER,
        data_type INTEGER,
        source TEXT,
        PRIMARY KEY (feed_ts_utc, symbol)
    )
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS option_quotes_10pct (
        feed_ts_utc INTEGER,
        received_ts_utc INTEGER,
        quote_ts_raw TEXT,
        symbol TEXT,
        option_root TEXT,
        trading_class TEXT,
        multiplier TEXT,
        expiry TEXT,
        right TEXT,
        strike REAL,
        spot REAL,
        moneyness_pct REAL,
        bid REAL,
        ask REAL,
        last REAL,
        iv REAL,
        delta REAL,
        gamma REAL,
        theta REAL,
        vega REAL,
        volume INTEGER,
        open_interest INTEGER,
        is_delayed INTEGER,
        data_type INTEGER,
        source TEXT,
        PRIMARY KEY (feed_ts_utc, symbol, option_root, expiry, right, strike)
    )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_opt10_sym_ts ON option_quotes_10pct(symbol, feed_ts_utc)")
    conn.commit()
    return conn


def _parse_cboe_json_rows(
    sym: str,
    payload: dict[str, Any],
    received_utc: int,
    today_et: date,
    now_et_time: dtime,
    band_pct: float,
    max_dte: int,
) -> tuple[float, int, list[tuple]]:
    data_block = payload.get("data") or {}
    feed_ts_utc = parse_cboe_feed_ts_utc(payload.get("timestamp"), received_utc)
    feed_ts_str = str(payload.get("timestamp") or data_block.get("last_trade_time") or "")
    spot = _opt_float(data_block.get("current_price"), 1e-6) or _opt_float(data_block.get("close"), 1e-6) or 0.0
    opts = data_block.get("options") or []
    if spot <= 0 and opts:
        # Fallback only if standard root contract exists near |delta| == 0.50
        std_opts = []
        for x in opts:
            m_x = OSI_RE.match(str(x.get("option") or ""))
            if m_x and m_x.group(1) == sym and _opt_float(x.get("delta")) is not None:
                std_opts.append((abs(abs(float(x["delta"])) - 0.50), int(m_x.group(4)) / 1000.0))
        if std_opts:
            spot = min(std_opts, key=lambda t: t[0])[1]
    if spot <= 0:
        return 0.0, feed_ts_utc, []

    lo_strike = spot * (1.0 - band_pct)
    hi_strike = spot * (1.0 + band_pct)
    rows: list[tuple] = []
    for o in opts:
        osym = str(o.get("option") or "")
        m = OSI_RE.match(osym)
        if not m:
            continue
        root, yymmdd, right, strike_s = m.groups()
        # Audit Item G.5: filter strictly to standard option root matching symbol (rejects B1SPY/B1SLA/B1VDA)
        if root != sym:
            continue
        strike = int(strike_s) / 1000.0
        if not (lo_strike <= strike <= hi_strike):
            continue
        exp_str = f"20{yymmdd[:2]}-{yymmdd[2:4]}-{yymmdd[4:6]}"
        exp_dt = datetime.strptime(exp_str, "%Y-%m-%d").date()
        dte = (exp_dt - today_et).days
        if dte < 0 or dte > max_dte:
            continue
        # Audit Item G.2: never write expired 0DTE rows after US close (16:00 ET)
        if dte == 0 and now_et_time >= dtime(16, 0, 0):
            continue

        bid = _opt_float(o.get("bid"), min_val=0.0)
        ask = _opt_float(o.get("ask"), min_val=1e-6)
        if ask is None or (bid is not None and ask < bid):
            continue

        last_px = _opt_float(o.get("last_trade_price"), min_val=1e-6)
        iv = _opt_float(o.get("iv"), min_val=1e-6)
        delta = _opt_float(o.get("delta"))
        gamma = _opt_float(o.get("gamma"))
        theta = _opt_float(o.get("theta"))
        vega = _opt_float(o.get("vega"))
        vol = _opt_int(o.get("volume"), min_val=0)
        oi = _opt_int(o.get("open_interest"), min_val=0)
        q_raw_ts = str(o.get("last_trade_time") or feed_ts_str)
        m_pct = round((strike / spot - 1.0) * 100.0, 3)

        rows.append((
            feed_ts_utc, received_utc, q_raw_ts,
            sym, root, sym, "100",
            exp_str, right, strike, spot, m_pct,
            bid, ask, last_px,
            iv, delta, gamma, theta, vega,
            vol, oi,
            1, 3, "CBOE_DELAYED",
        ))
    return spot, feed_ts_utc, rows


_INSERT_SQL = (
    "INSERT OR REPLACE INTO option_quotes_10pct "
    "(feed_ts_utc, received_ts_utc, quote_ts_raw, symbol, option_root, trading_class, multiplier, "
    "expiry, right, strike, spot, moneyness_pct, bid, ask, last, iv, delta, gamma, theta, vega, "
    "volume, open_interest, is_delayed, data_type, source) "
    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
)


def fetch_cboe_within_10pct(
    conn: sqlite3.Connection,
    symbols: list[str],
    band_pct: float = 0.10,
    max_dte: int = 21,
    logger: logging.Logger | None = None,
) -> dict[str, int]:
    """Fetch DELAYED US option chains (SPY + Mag 7) from cdn.cboe.com via curl. Never claims live quotes."""
    now_utc_dt = datetime.now(timezone.utc)
    received_utc = int(now_utc_dt.timestamp())
    now_et = now_utc_dt.astimezone(ET)
    today_et = now_et.date()
    counts: dict[str, int] = {}
    cur = conn.cursor()

    for sym in symbols:
        url = f"https://cdn.cboe.com/api/global/delayed_quotes/options/{sym}.json"
        try:
            raw = subprocess.check_output(
                ["curl.exe" if Path(r"C:\Windows\System32\curl.exe").exists() else "curl", "-s", "-L", "--compressed", "-A", "Mozilla/5.0", url],
                timeout=20,
            ).decode("utf-8", errors="replace")
            if not raw.startswith("{"):
                counts[sym] = 0
                if logger:
                    logger.warning("ZERO ROWS for %s (non-JSON CBOE response)", sym)
                continue
            payload = json.loads(raw)
            spot, feed_ts_utc, rows = _parse_cboe_json_rows(
                sym, payload, received_utc, today_et, now_et.time(), band_pct, max_dte
            )
            if spot > 0:
                cur.execute(
                    "INSERT OR REPLACE INTO underlying_quotes VALUES (?,?,?,?,?,?,?,?)",
                    (feed_ts_utc, received_utc, sym, "US", spot, 1, 3, "CBOE_DELAYED"),
                )
            if rows:
                cur.executemany(_INSERT_SQL, rows)
                conn.commit()
                counts[sym] = len(rows)
                if logger:
                    logger.info("[US_DELAYED +/-%.0f%%] %-5s spot=$%7.2f | saved %4d std-root rows (<= %d DTE)", band_pct * 100, sym, spot, len(rows), max_dte)
            else:
                conn.commit()
                counts[sym] = 0
                if logger:
                    logger.warning("ZERO ROWS for %s during US capture pass (spot=%.2f)", sym, spot)
        except Exception as exc:
            counts[sym] = 0
            if logger:
                logger.warning("ZERO ROWS / error for %s: %s", sym, exc)
    return counts


def _parse_ibkr_tickers_to_rows(
    tickers: list[Any],
    spot: float,
    received_utc: int,
    logger: logging.Logger | None = None,
) -> list[tuple]:
    rows: list[tuple] = []
    for t in tickers:
        c = getattr(t, "contract", None)
        if c is None:
            continue
        exp_iso = normalize_expiry(getattr(c, "lastTradeDateOrContractMonth", ""))
        if not exp_iso:
            continue
        bid = _opt_float(getattr(t, "bid", None), min_val=0.0)
        ask = _opt_float(getattr(t, "ask", None), min_val=1e-6)
        if ask is None or (bid is not None and ask < bid):
            continue
        t_time = getattr(t, "time", None)
        feed_ts_utc = int(t_time.timestamp()) if isinstance(t_time, datetime) else received_utc
        q_raw_ts = t_time.isoformat() if isinstance(t_time, datetime) else str(feed_ts_utc)

        mkt_type = _opt_int(getattr(t, "marketDataType", None), min_val=1) or 3
        is_delayed = 0 if mkt_type == 1 else 1
        g = getattr(t, "modelGreeks", None) or getattr(t, "lastGreeks", None)
        last_px = _opt_float(getattr(t, "last", None), min_val=1e-6)
        iv = _opt_float(getattr(g, "impliedVol", None) if g else None, min_val=1e-6)
        delta = _opt_float(getattr(g, "delta", None) if g else None)
        gamma = _opt_float(getattr(g, "gamma", None) if g else None)
        theta = _opt_float(getattr(g, "theta", None) if g else None)
        vega = _opt_float(getattr(g, "vega", None) if g else None)
        vol = _opt_int(getattr(t, "volume", None), min_val=0)
        oi = _opt_int(getattr(t, "openInterest", None), min_val=0)

        tclass = str(getattr(c, "tradingClass", "") or "K200")
        mult = str(getattr(c, "multiplier", "") or "")
        strike = float(c.strike)
        m_pct = round((strike / spot - 1.0) * 100.0, 3)

        rows.append((
            feed_ts_utc, received_utc, q_raw_ts,
            "K200", tclass, tclass, mult,
            exp_iso, str(c.right), strike, spot, m_pct,
            bid, ask, last_px,
            iv, delta, gamma, theta, vega,
            vol, oi,
            is_delayed, mkt_type, "IBKR_KSE",
        ))
    return rows


def record_ibkr_k200_within_10pct(
    conn: sqlite3.Connection,
    host: str,
    port: int,
    client_id: int,
    band_pct: float = 0.10,
    max_dte: int = 21,
    logger: logging.Logger | None = None,
) -> int:
    """Connect READ-ONLY (`readonly=True`) to IB Gateway and snapshot KOSPI 200 options within +/-band_pct and <= max_dte."""
    try:
        from ib_async import IB, Index, Option
    except ImportError:
        if logger:
            logger.info("ib_async not installed in this venv; skipping IB Gateway K200 poll.")
        return 0

    now_utc_dt = datetime.now(timezone.utc)
    now_kst = now_utc_dt.astimezone(KST)
    today_kst = now_kst.date()

    ib = IB()
    total_saved = 0
    try:
        ib.connect(host, port, clientId=client_id, readonly=True, timeout=5)
        ib.reqMarketDataType(3)
        idx_contract = Index("K200", "KSE", "KRW")
        qualified_idx = [c for c in ib.qualifyContracts(idx_contract) if c is not None and getattr(c, "conId", 0)]
        if not qualified_idx:
            if logger:
                logger.warning("ZERO ROWS for K200: index qualification returned empty/[None]")
            return 0
        t_idx = ib.reqMktData(qualified_idx[0], "", True, False)
        ib.sleep(2.0)
        spot = _opt_float(t_idx.marketPrice(), 1e-6) or _opt_float(t_idx.last, 1e-6) or _opt_float(t_idx.close, 1e-6) or 0.0
        if not (spot > 0):
            if logger:
                logger.warning("ZERO ROWS for K200: invalid index spot price")
            return 0

        received_utc = int(datetime.now(timezone.utc).timestamp())
        idx_time = getattr(t_idx, "time", None)
        idx_feed_ts = int(idx_time.timestamp()) if isinstance(idx_time, datetime) else received_utc
        idx_mkt_type = _opt_int(getattr(t_idx, "marketDataType", None), min_val=1) or 3
        conn.execute(
            "INSERT OR REPLACE INTO underlying_quotes VALUES (?,?,?,?,?,?,?,?)",
            (idx_feed_ts, received_utc, "K200", "KSE", spot, 0 if idx_mkt_type == 1 else 1, idx_mkt_type, "IBKR_KSE"),
        )
        conn.commit()
        lo_k, hi_k = spot * (1.0 - band_pct), spot * (1.0 + band_pct)

        chains = ib.reqSecDefOptParams("K200", "KSE", "IND", qualified_idx[0].conId)
        if not chains:
            if logger:
                logger.warning("ZERO ROWS for K200: reqSecDefOptParams returned empty")
            return 0

        # Audit Item G.2 & G.3: Apply max_dte strictly and exclude expired 0DTE after KSE close
        valid_exps: set[str] = set()
        for ch in chains:
            for raw_e in ch.expirations:
                iso_e = normalize_expiry(raw_e)
                if not iso_e:
                    continue
                dte = (datetime.strptime(iso_e, "%Y-%m-%d").date() - today_kst).days
                if dte < 0 or dte > max_dte:
                    continue
                if dte == 0 and now_kst.time() >= dtime(15, 45, 0):
                    continue
                valid_exps.add(raw_e)
        expiries = sorted(valid_exps)
        strikes = sorted({float(k) for ch in chains for k in ch.strikes if lo_k <= float(k) <= hi_k})
        opt_contracts = [Option("K200", exp, k, r, "KSE", currency="KRW") for exp in expiries for k in strikes for r in ("C", "P")]

        # Qualify and commit per batch so a single contract error never drops the whole pass
        for i in range(0, len(opt_contracts), 40):
            try:
                raw_qual = ib.qualifyContracts(*opt_contracts[i : i + 40])
                batch = [c for c in raw_qual if c is not None and getattr(c, "conId", 0)]
                if not batch:
                    continue
                tickers = [ib.reqMktData(c, "", True, False) for c in batch]
                ib.sleep(2.5)
                rows = _parse_ibkr_tickers_to_rows(tickers, spot, int(datetime.now(timezone.utc).timestamp()), logger)
                if rows:
                    conn.executemany(_INSERT_SQL, rows)
                    conn.commit()
                    total_saved += len(rows)
            except Exception as batch_exc:
                if logger:
                    logger.warning("K200 batch %d failed (partial results kept): %s", i // 40, batch_exc)

        if total_saved == 0 and logger:
            logger.warning("ZERO ROWS for K200 (spot=%.2f, expiries=%d, strikes=%d)", spot, len(expiries), len(strikes))
        elif logger:
            logger.info("[KSE +/-%.0f%%] K200 spot=%.2f | saved %d options (<= %d DTE)", band_pct * 100, spot, total_saved, max_dte)
        return total_saved
    except Exception as exc:
        if logger:
            logger.warning("ZERO ROWS for K200 (IBKR offline/error): %s", exc)
        return total_saved
    finally:
        if ib.isConnected():
            ib.disconnect()


def run_cycle(
    conn: sqlite3.Connection,
    args: argparse.Namespace,
    logger: logging.Logger,
) -> tuple[dict[str, int], int]:
    now_utc = datetime.now(timezone.utc)
    us_counts: dict[str, int] = {}
    kr_count = 0

    if args.allow_off_hours or is_us_market_open(now_utc):
        us_counts = fetch_cboe_within_10pct(conn, MAG7_AND_SPY, args.band_pct, args.max_dte, logger=logger)
    else:
        logger.info("US market closed (%s ET); skipping CBOE capture pass.", now_utc.astimezone(ET).strftime("%Y-%m-%d %H:%M"))

    if args.allow_off_hours or is_kr_market_open(now_utc):
        kr_count = record_ibkr_k200_within_10pct(
            conn, args.ib_host, args.ib_port, args.ib_client_id, args.band_pct, args.max_dte, logger=logger
        )
    else:
        logger.info("KRX market closed (%s KST); skipping K200 IBKR poll.", now_utc.astimezone(KST).strftime("%Y-%m-%d %H:%M"))

    logger.info("Cycle summary: US=%s (total=%d), K200=%d", us_counts, sum(us_counts.values()), kr_count)
    return us_counts, kr_count


def main() -> None:
    ap = argparse.ArgumentParser(description="Record SPY, Mag 7 (CBOE delayed), and KOSPI 200 (read-only IBKR) within +/-10% of spot.")
    ap.add_argument("--db", type=Path, default=Path(r"D:\0dte\market_data\vps_options_10pct.db"))
    ap.add_argument("--log-file", type=Path, default=Path(r"D:\0dte\market_data\logs\record_multi_options.log"))
    ap.add_argument("--band-pct", type=float, default=0.10, help="Strike band around spot (0.10 = +/-10%)")
    ap.add_argument("--max-dte", type=int, default=21, help="Max days to expiry to record (default 21 DTE)")
    ap.add_argument("--interval-sec", type=int, default=300, help="Fixed cadence in seconds for loop mode")
    ap.add_argument("--once", action="store_true", help="Run one snapshot pass and exit")
    ap.add_argument("--allow-off-hours", action="store_true", help="Allow capture outside regular market hours (testing only)")
    ap.add_argument("--ib-host", default="127.0.0.1")
    ap.add_argument("--ib-port", type=int, default=4002)
    ap.add_argument("--ib-client-id", type=int, default=99)
    args = ap.parse_args()

    logger = setup_logger(args.log_file)
    conn = init_db(args.db)
    next_tick = systime.monotonic()
    while True:
        run_cycle(conn, args, logger)
        if args.once:
            break
        # Fixed cadence without drift (Audit Item G.6)
        next_tick += args.interval_sec
        now_mono = systime.monotonic()
        if next_tick <= now_mono:
            missed = int((now_mono - next_tick) // args.interval_sec) + 1
            next_tick += missed * args.interval_sec
        systime.sleep(max(0.0, next_tick - now_mono))
    conn.close()


if __name__ == "__main__":
    main()
