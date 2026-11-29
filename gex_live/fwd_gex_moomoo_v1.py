"""Forward record of dealer gamma (GEX) from moomoo OpenAPI: SPY, SPX and the MAG7 (AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA).
READ-ONLY: it opens a QUOTE context only. It never opens a trade context and cannot place orders.

Needs: moomoo OpenD running on this computer and logged in with the owner's account (default 127.0.0.1:11111), and the Python SDK
(`pip install moomoo-api`). Start:   python fwd_gex_moomoo_v1.py            (runs until stopped with Ctrl+C)
           one cycle only, to test:   python fwd_gex_moomoo_v1.py --once

Every 5 minutes from 09:35 to 16:00 New York on weekdays it takes, for each ticker, the options expiring within 7 calendar days at strikes
within 5% of the underlying (same band as PREREG_2026-11-26_spy-gex-intraday_v1.md), reads moomoo's snapshot (bid / ask / last, implied
volatility, gamma, open interest, multiplier) and writes:
  raw/<date>/<ticker>.csv     every contract, every cycle
  summary.csv                 one row per ticker per cycle: spot, GEX (calls minus puts, $ per 1% move), call / put parts, flip level, biggest
                              gamma strike, contract counts
Convention (as in the test): GEX = sum(calls) gamma x OI x multiplier x S^2 x 0.01 minus the same over puts.
Research only. Nothing here is advice."""
import csv, datetime as dt, math, os, sys, time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); NY = ZoneInfo("America/New_York")
HOST, PORT = os.environ.get("MOOMOO_OPEND_HOST", "127.0.0.1"), int(os.environ.get("MOOMOO_OPEND_PORT", "11111"))
STOCKS = ["US.SPY", "US.AAPL", "US.MSFT", "US.GOOGL", "US.AMZN", "US.NVDA", "US.META", "US.TSLA"]
SPX_CANDIDATES = ["US..SPX", "US..INX", "US.SPX", "US.SPXW"]             # moomoo's S&P 500 code is not in the docs we could read: try each
BAND, DAYS_AHEAD, STEP_MIN, START_MIN, END_MIN = 0.05, 7, 5, 9 * 60 + 35, 16 * 60
SNAP_MAX, R_ = 400, 0.04
SUMMARY = os.path.join(HERE, "summary.csv"); LOG = os.path.join(HERE, "run.log")
SUM_COLS = ["date", "time_ny", "data_time", "delay_min", "ticker", "spot", "spot_source", "gex", "gex_calls", "gex_puts", "flip_pct", "pin_strike", "pin_pct",
            "n_contracts", "n_priced", "n_with_oi", "near_expiry", "gex_near", "flip_near_pct"]


def log(m):
    s = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}"; print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")


def ncdf_pdf(x):
    return np.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def gamma_bs(S, K, tau, sig):
    sq = sig * np.sqrt(tau); d1 = (np.log(S / K) + (R_ + 0.5 * sig * sig) * tau) / sq; return ncdf_pdf(d1) / (S * sq)


class Recorder:
    def __init__(self):
        from moomoo import OpenQuoteContext, RET_OK  # noqa: F401  (quote context only)
        self.RET_OK = RET_OK; self.q = OpenQuoteContext(host=HOST, port=PORT); self.bands = {}; self.band_day = None; self.spx = None
        self.last_call = 0.0

    def close(self):
        try:
            self.q.close()
        except Exception:  # noqa: BLE001
            pass

    def _pace(self, gap):                  # stay well inside the documented limits (snapshot 60 / 30 s; option chain assumed 10 / 30 s)
        w = self.last_call + gap - time.time()
        if w > 0:
            time.sleep(w)
        self.last_call = time.time()

    def snapshot(self, codes):
        out = []
        for i in range(0, len(codes), SNAP_MAX):
            self._pace(0.6); ret, df = self.q.get_market_snapshot(codes[i:i + SNAP_MAX])
            if ret != self.RET_OK:
                log(f"snapshot error: {str(df)[:200]}"); continue
            out.append(df)
        return pd.concat(out, ignore_index=True) if out else pd.DataFrame()

    def chain(self, code, start, end):
        self._pace(3.5); ret, df = self.q.get_option_chain(code=code, start=start, end=end)
        if ret != self.RET_OK:
            log(f"{code}: option chain error: {str(df)[:200]}"); return pd.DataFrame()
        return df

    def find_spx(self, today, end):
        for c in SPX_CANDIDATES:
            df = self.chain(c, today, end)
            if len(df):
                log(f"S&P 500 options found under '{c}' ({len(df)} contracts in the next {DAYS_AHEAD} days)"); return c
        log(f"S&P 500 options not found under any of {SPX_CANDIDATES}: SPX is skipped (SPY and MAG7 still recorded)"); return None

    def build_bands(self, today):
        end = (dt.date.fromisoformat(today) + dt.timedelta(days=DAYS_AHEAD)).isoformat()
        und = self.snapshot(STOCKS); spot = dict(zip(und.code, und.last_price)) if len(und) else {}
        self.bands = {}
        for c in STOCKS:
            S = spot.get(c)
            if not S or not np.isfinite(S):
                log(f"{c}: no underlying price, skipped today"); continue
            ch = self.chain(c, today, end)
            if len(ch):
                b = ch[(ch.strike_price / S - 1).abs() <= BAND]; self.bands[c] = b.code.tolist(); log(f"{c}: {len(b)} contracts in the band (S {S:.2f})")
        if self.spx is None:
            self.spx = self.find_spx(today, end)
        if self.spx and spot.get("US.SPY"):
            ch = self.chain(self.spx, today, end); S0 = 10.0 * spot["US.SPY"]                        # rough SPX level from SPY; exact spot from parity
            b = ch[(ch.strike_price / S0 - 1).abs() <= BAND + 0.01] if len(ch) else ch
            self.bands[self.spx] = b.code.tolist() if len(b) else []; log(f"{self.spx}: {len(self.bands[self.spx])} contracts in the band (S ~{S0:.0f})")
        vix = []                                                              # VIX options (VIXW weeklies + monthlies), next 60 days, all strikes
        for a, b in ((today, (dt.date.fromisoformat(today) + dt.timedelta(days=29)).isoformat()),
                     ((dt.date.fromisoformat(today) + dt.timedelta(days=30)).isoformat(), (dt.date.fromisoformat(today) + dt.timedelta(days=60)).isoformat())):
            ch = self.chain("US..VIX", a, b)
            if len(ch):
                vix += ch.code.tolist()
        if vix:
            self.bands["US..VIX"] = sorted(set(vix)); log(f"US..VIX: {len(self.bands["US..VIX"])} option contracts in the next 60 days")
        self.band_day = today

    def cycle(self, now):
        today = now.strftime("%Y-%m-%d")
        if self.band_day != today:
            self.build_bands(today)
        und = self.snapshot([c for c in self.bands if not c.startswith("US..") and c != self.spx]); spot = dict(zip(und.code, und.last_price)) if len(und) else {}
        utime = dict(zip(und.code, und.update_time)) if len(und) and "update_time" in und.columns else {}
        rawdir = os.path.join(HERE, "raw", today); os.makedirs(rawdir, exist_ok=True); rows = []
        for u, codes in self.bands.items():
            if not codes:
                continue
            s = self.snapshot(codes)
            if not len(s):
                continue
            keep = ["code", "update_time", "last_price", "bid_price", "ask_price", "option_type", "strike_time", "option_strike_price",
                    "option_contract_multiplier", "option_contract_size", "option_open_interest", "option_implied_volatility", "option_gamma", "option_delta"]
            s = s[[k for k in keep if k in s.columns]].copy(); s.insert(0, "time_ny", now.strftime("%H:%M"))
            tk = "SPX" if u == self.spx else "VIX" if u == "US..VIX" else u.split(".")[-1]
            if tk == "VIX":
                self.vix_term(s, now)
            f = os.path.join(rawdir, f"{tk}.csv"); s.to_csv(f, mode="a", header=not os.path.exists(f), index=False)
            r = self.summarise(tk, u, s, spot.get(u), now)
            if r:                                                             # how old the data is (quotes may be delayed on this account)
                ut = utime.get(u) or (str(pd.to_datetime(s.update_time, errors="coerce").max()) if "update_time" in s.columns else "")
                r["data_time"] = ut
                try:
                    r["delay_min"] = round((pd.Timestamp(now.replace(tzinfo=None)) - pd.Timestamp(ut)).total_seconds() / 60, 1)
                except Exception:  # noqa: BLE001
                    r["delay_min"] = ""
            rows.append(r)
        new = not os.path.exists(SUMMARY)
        with open(SUMMARY, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=SUM_COLS)
            if new:
                w.writeheader()
            for r in rows:
                if r:
                    w.writerow(r)
        log(f"cycle {now:%H:%M} NY: " + ", ".join(f"{r['ticker']} GEX {r['gex'] / 1e6:+,.0f}M" for r in rows if r))

    def vix_term(self, s, now):                                               # futures-implied VIX per expiry, from put-call parity
        mid = np.where((s.bid_price > 0) & (s.ask_price >= s.bid_price), (s.bid_price + s.ask_price) / 2, np.nan)
        d = pd.DataFrame(dict(K=s.option_strike_price.astype(float).values, call=s.option_type.astype(str).str.upper().str.contains("CALL").values,
                              mid=mid, exp=s.strike_time.astype(str).str[:10].values)).dropna()
        out = []
        for e, g in d.groupby("exp"):
            pv = g.pivot_table(index="K", columns="call", values="mid")
            if True in pv.columns and False in pv.columns:
                pv = pv.dropna(); f_ = (pv.index.values + pv[True].values - pv[False].values)
                if len(f_) >= 5:                                     # need several strikes for a stable parity level
                    best = np.argsort(np.abs((pv[True] - pv[False]).values))[:3]; out.append(dict(date=now.strftime("%Y-%m-%d"), time_ny=now.strftime("%H:%M"),
                                                                                                  expiry=e, vix_forward=round(float(np.median(f_[best])), 3), n_strikes=len(pv)))
        if out:
            f = os.path.join(HERE, "vix_term.csv"); pd.DataFrame(out).to_csv(f, mode="a", header=not os.path.exists(f), index=False)

    def summarise(self, tk, u, s, spot, now):
        mid = np.where((s.bid_price > 0) & (s.ask_price >= s.bid_price), (s.bid_price + s.ask_price) / 2, s.last_price)
        K = np.array(s.option_strike_price.astype(float).values, dtype=float)
        ot = s.option_type.astype(str).str.upper()
        call = np.array(ot.str.contains("CALL").values, dtype=bool) | np.array((ot == "1").values, dtype=bool)   # writable copies (pandas 3)
        mult = (pd.to_numeric(s["option_contract_multiplier"], errors="coerce").fillna(100).values if "option_contract_multiplier" in s.columns
                else np.full(len(s), 100.0))
        oi = pd.to_numeric(s.option_open_interest, errors="coerce").fillna(0).values.astype(float)
        iv = pd.to_numeric(s.option_implied_volatility, errors="coerce").values / 100.0                  # moomoo gives percent
        src = "underlying"
        if not spot or not np.isfinite(spot):                                                             # index: spot from put-call parity
            d = pd.DataFrame(dict(K=K, call=call, mid=mid, exp=s.strike_time.values)).dropna()
            near = d[d.exp == d.exp.min()]; pv = near.pivot_table(index="K", columns="call", values="mid")
            if True in pv.columns and False in pv.columns:
                f_ = (pv.index.values + pv[True].values - pv[False].values); spot = float(np.nanmedian(f_[np.argsort(np.abs(pv[True] - pv[False]).values)[:5]]))
                src = "parity"
        if not spot or not np.isfinite(spot):
            return None
        exp = pd.to_datetime(s.strike_time.astype(str).str[:10]); nowm = now.hour * 60 + now.minute
        tau = (((exp - pd.Timestamp(now.date())).dt.days.values * 1440) + (960 - nowm)) / (365 * 1440.0)
        ok = (oi > 0) & np.isfinite(iv) & (iv > 0.01) & (tau > 0); sg = np.where(call, 1.0, -1.0)
        g_now = np.where(ok, gamma_bs(spot, K, np.maximum(tau, 1e-6), np.where(ok, iv, 0.2)), 0.0)
        part = sg * g_now * oi * mult * spot * spot * 0.01
        G = float(part.sum()); Gc = float(part[call].sum()); Gp = float(part[~call].sum())
        flip = np.nan
        for k in np.round(np.arange(0.001, 0.0301, 0.001), 4):                                          # nearest price where GEX changes sign
            for sgn in (-1, 1):
                Sx = spot * (1 + sgn * k); gx = np.where(ok, gamma_bs(Sx, K, np.maximum(tau, 1e-6), np.where(ok, iv, 0.2)), 0.0)
                if np.sign((sg * gx * oi * mult * Sx * Sx * 0.01).sum()) != np.sign(G):
                    flip = sgn * k * 100; break
            if np.isfinite(flip):
                break
        gk = pd.Series(np.abs(g_now * oi)).groupby(K).sum(); pin = float(gk.idxmax()) if len(gk) else np.nan
        ex10 = s.strike_time.astype(str).str[:10].values; near = ex10 == ex10.min()        # nearest expiry only (what the moomoo app chart shows)
        def gx(Sx, m):
            g_ = np.where(ok & m, gamma_bs(Sx, K, np.maximum(tau, 1e-6), np.where(ok, iv, 0.2)), 0.0); return float((sg * g_ * oi * mult * Sx * Sx * 0.01).sum())
        Gn = gx(spot, near); fn = np.nan
        for k in np.round(np.arange(0.001, 0.0301, 0.001), 4):
            for sgn in (-1, 1):
                if np.sign(gx(spot * (1 + sgn * k), near)) != np.sign(Gn):
                    fn = sgn * k * 100; break
            if np.isfinite(fn):
                break
        return dict(date=now.strftime("%Y-%m-%d"), time_ny=now.strftime("%H:%M"), ticker=tk, spot=round(spot, 4), spot_source=src, gex=round(G, 0),
                    gex_calls=round(Gc, 0), gex_puts=round(Gp, 0), flip_pct=flip, pin_strike=pin, pin_pct=round((pin / spot - 1) * 100, 3) if np.isfinite(pin) else np.nan,
                    n_contracts=len(s), n_priced=int(np.isfinite(mid).sum()), n_with_oi=int((oi > 0).sum()),
                    near_expiry=str(ex10.min()), gex_near=round(Gn, 0), flip_near_pct=fn)


def main():
    once = "--once" in sys.argv[1:]
    log(f"start (read-only quote context, OpenD {HOST}:{PORT}){' - one cycle' if once else ''}")
    rec = None
    try:
        while True:
            now = dt.datetime.now(NY); m = now.hour * 60 + now.minute
            in_session = now.weekday() < 5 and START_MIN <= m <= END_MIN
            if once or (in_session and m % STEP_MIN == 0):
                try:
                    if rec is None:
                        import socket
                        with socket.socket() as sk:
                            sk.settimeout(3)
                            if sk.connect_ex((HOST, PORT)) != 0:
                                raise ConnectionError(f"OpenD is not running / not logged in at {HOST}:{PORT}")
                        rec = Recorder()
                    rec.cycle(now)
                except Exception as e:  # noqa: BLE001
                    log(f"cycle failed: {repr(e)[:300]}; reconnecting next cycle"); rec and rec.close(); rec = None
                if once:
                    break
                time.sleep(61 - dt.datetime.now(NY).second)
            else:
                time.sleep(20)
    except KeyboardInterrupt:
        log("stopped by the user")
    finally:
        if rec:
            rec.close()


if __name__ == "__main__":
    main()
