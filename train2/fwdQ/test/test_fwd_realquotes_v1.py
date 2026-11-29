"""Offline test of fwd_realquotes_v1.py with a FAKE Databento client (no key, no network, nothing spent).
Runs on Linux (the script uses fcntl):  ~/mm/venv/bin/python -I test_fwd_realquotes_v1.py <path to fwd_realquotes_v1.py>"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, textwrap, types
import pandas as pd

SRC = os.path.abspath(sys.argv[1]); TMP = tempfile.mkdtemp(prefix="fwdq_test_"); PASS = []; FAILS = []


def check(name, cond, extra=""):
    (PASS if cond else FAILS).append(name); print(("ok   " if cond else "FAIL ") + name, extra)


FAKE = textwrap.dedent('''
    import json, os
    import pandas as pd
    S = os.environ["FWDQ_SCEN"]
    def scen():
        return json.load(open(S))
    class _Meta:
        def get_dataset_range(self, dataset):
            return {"start": "2013-04-01T00:00:00Z", "end": scen()["avail_end"]}
        def get_cost(self, **kw):
            assert len(kw["symbols"]) == 1 and kw["schema"] == "cbbo-1m"
            assert (pd.Timestamp(kw["end"]) - pd.Timestamp(kw["start"])) <= pd.Timedelta(minutes=10)
            return scen().get("cost", 4e-7)
    class _Sym:
        def resolve(self, dataset, symbols, stype_in, stype_out, start_date, end_date):
            sc = scen(); s = symbols[0]
            if start_date in sc.get("holidays", []):
                return {"result": {}}
            return {"result": {s: [1]}} if s in sc["listed"] else {"result": {}}
    class _Data:
        def __init__(self, df): self._df = df
        def to_df(self): return self._df
    class _TS:
        def get_range(self, **kw):
            sc = scen(); calls = sc.get("calls_file")
            day = pd.Timestamp(kw["start"]).tz_convert("America/New_York").strftime("%Y-%m-%d")
            open(calls, "a").write(day + " " + kw["symbols"][0] + "\\n")
            if day in sc.get("fail_days", []):
                raise RuntimeError("simulated 500")
            start = pd.Timestamp(kw["start"]); rows = []
            px = sc["prices"].get(day)
            if px is None:
                return _Data(pd.DataFrame(columns=["bid_px_00", "ask_px_00", "symbol"], index=pd.DatetimeIndex([], tz="UTC", name="ts_recv")))
            idx = pd.date_range(start + pd.Timedelta(minutes=1), periods=10, freq="1min", name="ts_recv")
            df = pd.DataFrame({"bid_px_00": [px[0] - 0.05] * 4 + [px[0]] * 6, "ask_px_00": [px[1] - 0.05] * 4 + [px[1]] * 6, "symbol": kw["symbols"][0]}, index=idx)
            if day in sc.get("invalid_days", []):
                df["bid_px_00"] = df["ask_px_00"] + 1
            return _Data(df)
    class Historical:
        def __init__(self, key):
            assert key == "db-testkey"
            self.metadata, self.symbology, self.timeseries = _Meta(), _Sym(), _TS()
''')


V20_HEADER = "entry,exit,trigger,spy_in,spy_out,strike,expiry,vix_in,vix_out,prem_in_est,prem_out_est,call_ret_pct,stake,pnl,account,whole_contracts,days_held,note"


def setup(home):
    for d in ("fwdF/out", "fwdD/out", "fwdV/out", "fwdQ", "fake/databento"):
        os.makedirs(os.path.join(home, d), exist_ok=True)
    open(os.path.join(home, "fwdV/out/v20_trades.csv"), "w").write(V20_HEADER + "\n")
    json.dump({"open": None}, open(os.path.join(home, "fwdV/out/v20_summary.json"), "w"))
    open(os.path.join(home, "fake/databento/__init__.py"), "w").write(FAKE)
    shutil.copy(SRC, os.path.join(home, "fwdQ/fwd_realquotes_v1.py"))


def run(home, scen, *args):
    sp = os.path.join(home, "scen.json"); scen = dict(scen, calls_file=os.path.join(home, "calls.txt")); json.dump(scen, open(sp, "w"))
    env = dict(os.environ, HOME=home, FWDQ_SCEN=sp, DATABENTO_API_KEY="db-testkey", PYTHONPATH=os.path.join(home, "fake"), TZ="UTC")
    wrapper = f"import sys; sys.path.insert(0, {os.path.join(home, 'fake')!r}); sys.argv=['x']+{list(args)!r}; import runpy; runpy.run_path({os.path.join(home, 'fwdQ/fwd_realquotes_v1.py')!r}, run_name='__main__')"
    p = subprocess.run([sys.executable, "-I", "-c", wrapper], env=env, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def calls(home):
    f = os.path.join(home, "calls.txt"); return open(f).read().split("\n")[:-1] if os.path.exists(f) else []


def out(home, name):
    return os.path.join(home, "fwdQ/out", name)


SYM = "SPY   261224C00724000"
OPEN = {"as_of": "2026-11-24", "open": {"entry": "2026-11-20", "spy_in": 689.81, "strike": 724.0, "expiry": "2026-12-24", "prem_in_est": 9.69, "mark_est": 15.09, "stake": 1000.0, "whole_contracts": 1}}
BASE = dict(avail_end="2026-11-25T00:00:00Z", listed=[SYM], prices={"2026-11-20": [6.10, 6.30], "2026-11-23": [9.00, 9.20], "2026-11-24": [9.80, 10.00]})

# ---------------- case A: first install, one open fear trade
h = os.path.join(TMP, "A"); setup(h)
json.dump(OPEN, open(os.path.join(h, "fwdF/out/fear_summary.json"), "w")); open(os.path.join(h, "fwdF/out/fear_trades.csv"), "w").write("\n"); open(os.path.join(h, "fwdD/out/paper_calls.csv"), "w").write("\n")
rc, o = run(h, BASE, "--dry-run")
check("A0 dry run before install: exit 0, nothing paid, no state files", rc == 0 and calls(h) == [] and not any(os.path.exists(out(h, n)) for n in ("spend.json", "contracts.json", "quotes.csv", "no_quote.json", "real_record.csv")), o[-300:] if rc else "")
rc, o = run(h, BASE)
check("A1 real run without a ledger is refused (exit 2), nothing paid", rc == 2 and calls(h) == [])
rc, o = run(h, BASE, "--init-ledger")
Q = pd.read_csv(out(h, "quotes.csv"), dtype={"date": str}) if os.path.exists(out(h, "quotes.csv")) else pd.DataFrame()
check("A2 first install: exit 0, three days bought once each", rc == 0 and len(calls(h)) == 3 and len(Q) == 3, o[-400:])
check("A3 closing quote is the 16:00 stamp with the later prices", len(Q) == 3 and set(Q.stamp.astype(str)) == {"16:00"} and abs(float(Q[Q.date == "2026-11-20"].ask.iloc[0]) - 6.30) < 1e-9)
S = json.load(open(out(h, "real_summary.json"))); R = pd.read_csv(out(h, "real_record.csv"))
check("A4 record: open on real quotes, mark = 24 Nov bid, return (9.80-6.30-0.014)/6.30", len(R) == 1 and R.status.iloc[0] == "real, open" and R.mark_date.iloc[0] == "2026-11-24" and abs(R.mark_ret_pct.iloc[0] - round(100 * (9.80 - 6.30 - 0.014) / 6.30, 1)) < 1e-9, str(R.iloc[0].to_dict())[:300])
check("A5 estimate vs real entry and whole contracts at the real ask", abs(R.est_vs_real_entry_pct.iloc[0] - round(100 * (9.69 / 6.30 - 1), 1)) < 1e-9 and int(R.whole_contracts_real.iloc[0]) == 1)
L = json.load(open(out(h, "spend.json")))
check("A6 ledger holds 3 requests and their full cost", len(L["requests"]) == 3 and abs(L["total_usd"] - 3 * 4e-7) < 1e-12 and abs(S["spent_usd"] - 1.2e-6) < 1e-8)
rc, o = run(h, BASE)
check("A7 second run buys nothing again", rc == 0 and len(calls(h)) == 3)
rc, o = run(h, BASE, "--init-ledger")
check("A8 --init-ledger with a ledger present does not reset it", abs(json.load(open(out(h, "spend.json")))["total_usd"] - 1.2e-6) < 1e-12)
os.rename(out(h, "spend.json"), out(h, "spend.bak")); rc, o = run(h, dict(BASE, avail_end="2026-11-26T00:00:00Z"), "--init-ledger")
check("A9 ledger lost but other files exist: refused even with --init-ledger", rc == 2 and len(calls(h)) == 3); os.rename(out(h, "spend.bak"), out(h, "spend.json"))

# ---------------- case B: the trade closes on 30 Nov; 26 Nov holiday, 27 Nov half day
CLOSED = "entry,exit,spy_in,spy_out,strike,expiry,vix_in,vix_out,prem_in_est,prem_out_est,call_ret_pct,stake,pnl,account,whole_contracts,note\n2026-11-20,2026-11-30,689.81,712.0,724.0,2026-12-24,35.89,24.0,9.69,14.5,49.6,1000.0,496.0,10496.0,1,estimate\n"
open(os.path.join(h, "fwdF/out/fear_trades.csv"), "w").write(CLOSED); json.dump({"as_of": "2026-11-30", "open": None}, open(os.path.join(h, "fwdF/out/fear_summary.json"), "w"))
B2 = dict(BASE, avail_end="2026-12-01T12:00:00Z", holidays=["2026-11-26"], prices=dict(BASE["prices"], **{"2026-11-25": [10.5, 10.7], "2026-11-27": [11.0, 11.2], "2026-11-30": [12.40, 12.60]}))
rc, o = run(h, B2)
Q = pd.read_csv(out(h, "quotes.csv"), dtype={"date": str}); R = pd.read_csv(out(h, "real_record.csv")); S = json.load(open(out(h, "real_summary.json")))
check("B1 closed trade: exit 0; 25, 27, 30 Nov bought; holiday not bought", rc == 0 and [c.split()[0] for c in calls(h)[3:]] == ["2026-11-25", "2026-11-27", "2026-11-30"], o[-500:])
check("B2 half day uses the 13:00 stamp", str(Q[Q.date == "2026-11-27"].stamp.iloc[0]) == "13:00" and bool(Q[Q.date == "2026-11-27"].half_day.iloc[0]))
check("B3 real result = (12.40 - 6.30 - 0.014) / 6.30, review reads it", R.status.iloc[0] == "real, closed" and abs(R.real_ret_pct.iloc[0] - round(100 * (12.40 - 6.30 - 0.014) / 6.30, 1)) < 1e-9 and R.review_basis.iloc[0] == "real" and abs(R.est_ret_pct.iloc[0] - 49.6) < 1e-9)
check("B4 per-book summary", S["books"]["fear"]["real_closed"] == 1 and S["books"]["fear"]["win_pct_real"] == 100.0 and S["books"]["fear"]["pending"] == 0)
rc, o = run(h, B2); check("B5 rerun buys nothing", rc == 0 and len(calls(h)) == 6)

# ---------------- case C: a paid request fails
h = os.path.join(TMP, "C"); setup(h)
json.dump(OPEN, open(os.path.join(h, "fwdF/out/fear_summary.json"), "w")); open(os.path.join(h, "fwdF/out/fear_trades.csv"), "w").write("\n"); open(os.path.join(h, "fwdD/out/paper_calls.csv"), "w").write("\n")
C = dict(BASE, fail_days=["2026-11-23"])
rc, o = run(h, C, "--init-ledger")
L = json.load(open(out(h, "spend.json"))); ST = json.load(open(out(h, "no_quote.json")))
check("C1 failure: exit 1, cost counted, no more paid requests in that run", rc == 1 and len(calls(h)) == 2 and len(L["requests"]) == 2, o[-400:])
check("C2 failure counted once, quote for 20 Nov kept", ST["fail"][f"2026-11-23|{SYM}"]["n"] == 1 and len(pd.read_csv(out(h, "quotes.csv"))) == 1)
rc, o = run(h, C); ST = json.load(open(out(h, "no_quote.json")))
check("C3 same UTC day rerun: counter not advanced twice (still charged, by design)", ST["fail"][f"2026-11-23|{SYM}"]["n"] == 1 and rc == 1)
rc, o = run(h, BASE); check("C4 after the fault clears the missing days are bought and exit is 0", rc == 0 and len(pd.read_csv(out(h, "quotes.csv"))) == 3, o[-300:])

# ---------------- case D: two dip-buy books with the same contract, exact strike not listed; cap
h = os.path.join(TMP, "D"); setup(h)
json.dump({"open": None}, open(os.path.join(h, "fwdF/out/fear_summary.json"), "w")); open(os.path.join(h, "fwdF/out/fear_trades.csv"), "w").write("\n")
open(os.path.join(h, "fwdD/out/paper_calls.csv"), "w").write("book,entry,exit,spot,expiry,strike,vix,premium_estimate,contracts_at_10pct_of_10k,note\nSPY v1.1,2026-11-23,,700.0,2026-12-14,693,20.0,12.0,0,est\nSPY v1.2,2026-11-23,,700.0,2026-12-14,693,20.0,12.0,0,est\nSPY/QQQ/DIA v1.1,2026-11-23,,700.0,2026-12-14,693,20.0,12.0,0,est\n")
S2 = "SPY   261214C00692000"
D = dict(avail_end="2026-11-25T00:00:00Z", listed=[S2], prices={"2026-11-23": [12.0, 12.4], "2026-11-24": [13.0, 13.3]})
rc, o = run(h, D, "--init-ledger"); R = pd.read_csv(out(h, "real_record.csv"))
check("D1 two SPY books share one contract: each day bought once; third book ignored", rc == 0 and len(calls(h)) == 2 and len(R) == 2, o[-400:])
check("D2 nearest listed strike (lower first), no estimate-vs-real for an inexact contract", set(R.symbol) == {S2} and not bool(R.exact_contract.iloc[0]) and R.est_vs_real_entry_pct.isna().all())
h2 = os.path.join(TMP, "E"); setup(h2)
json.dump(OPEN, open(os.path.join(h2, "fwdF/out/fear_summary.json"), "w")); open(os.path.join(h2, "fwdF/out/fear_trades.csv"), "w").write("\n"); open(os.path.join(h2, "fwdD/out/paper_calls.csv"), "w").write("\n")
rc, o = run(h2, dict(BASE, cost=0.02), "--init-ledger")
check("E1 a request priced above the per-request limit is not sent", len(calls(h2)) == 0 and rc == 1, o[-300:])
L = json.load(open(out(h2, "spend.json"))); L["total_usd"] = 0.985; json.dump(L, open(out(h2, "spend.json"), "w"))
rc, o = run(h2, dict(BASE, cost=0.009)); L = json.load(open(out(h2, "spend.json"))); S = json.load(open(out(h2, "real_summary.json")))
check("E2 life cap US$1.00: the request that would cross it is not sent", len(calls(h2)) == 1 and L["total_usd"] <= 1.0 and S["stopped_by_cap"] is True, f"calls {len(calls(h2))} total {L['total_usd']} rc {rc}")
os.remove(os.path.join(h2, "fwdF/out/fear_trades.csv")); rc, o = run(h2, BASE)
check("E3 a missing tracker file: run skipped with exit 1, nothing paid", rc == 1 and len(calls(h2)) == 1)

# ---------------- case G: the all-triggers book holds the same fear contract, then a deep-dip trade of its own
h = os.path.join(TMP, "G"); setup(h)
json.dump(OPEN, open(os.path.join(h, "fwdF/out/fear_summary.json"), "w")); open(os.path.join(h, "fwdF/out/fear_trades.csv"), "w").write("\n"); open(os.path.join(h, "fwdD/out/paper_calls.csv"), "w").write("\n")
json.dump({"open": dict(OPEN["open"], trigger="A", stake=1500.0)}, open(os.path.join(h, "fwdV/out/v20_summary.json"), "w"))
rc, o = run(h, BASE, "--init-ledger"); R = pd.read_csv(out(h, "real_record.csv"))
check("G1 fear and v2.0 A fear share one contract: bought once, two rows, whole contracts follow each book's stake", rc == 0 and len(calls(h)) == 3 and set(R.book) == {"fear", "v2.0 A fear"}
      and int(R[R.book == "v2.0 A fear"].whole_contracts_real.iloc[0]) == 2 and int(R[R.book == "fear"].whole_contracts_real.iloc[0]) == 1, o[-300:])
SB = "SPY   261201C00704000"
open(os.path.join(h, "fwdV/out/v20_trades.csv"), "a").write("2026-11-23,2026-11-24,B,690.0,700.0,704.0,2026-12-01,22.0,20.0,1.10,2.40,118.2,1000.0,1182.0,11182.0,9,1,est\n")
json.dump({"open": None}, open(os.path.join(h, "fwdV/out/v20_summary.json"), "w"))
rc, o = run(h, dict(BASE, listed=[SYM, SB])); R = pd.read_csv(out(h, "real_record.csv")); S = json.load(open(out(h, "real_summary.json")))
rb = R[R.book == "v2.0 B deep"]
check("G2 a closed deep-dip trade of the all-triggers book: real result, its own book, and the vanished trade is flagged", rc == 0 and len(rb) == 1 and rb.status.iloc[0] == "real, closed"
      and abs(rb.real_ret_pct.iloc[0] - round(100 * (9.80 - 9.20 - 0.014) / 9.20, 1)) < 1e-9 and S["books"]["v2.0 B deep"]["real_closed"] == 1
      and any("v2.0 A fear" in k for k in S["missing_from_tracker"]), o[-300:])
os.remove(os.path.join(h, "fwdV/out/v20_summary.json")); rc, o = run(h, BASE)
check("G3 the all-triggers book's file missing: run skipped (exit 1)", rc == 1)
print(f"\n{len(PASS)} passed, {len(FAILS)} failed", FAILS); shutil.rmtree(TMP, ignore_errors=True); sys.exit(1 if FAILS else 0)
