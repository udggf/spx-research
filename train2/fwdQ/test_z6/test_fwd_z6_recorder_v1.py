"""Offline test of fwd_z6_recorder_v1.py with a FAKE Databento client (no key, no network, nothing spent). Linux only (fcntl).
  ~/mm/venv/bin/python -I test_fwd_z6_recorder_v1.py <dir holding fwd_realquotes_v1.py and fwd_z6_recorder_v1.py>"""
import json, os, shutil, subprocess, sys, tempfile, textwrap
import pandas as pd

SRC = os.path.abspath(sys.argv[1]); TMP = tempfile.mkdtemp(prefix="fwdz6_test_"); PASS = []; FAILS = []


def check(name, cond, extra=""):
    (PASS if cond else FAILS).append(name); print(("ok   " if cond else "FAIL ") + name, "" if cond else extra)


FAKE = textwrap.dedent('''
    import json, os
    import pandas as pd
    S = os.environ["FWDQ_SCEN"]
    def scen(): return json.load(open(S))
    def occ_k(sym): return int(sym[13:21]) / 1000
    class _Meta:
        def get_dataset_range(self, dataset): return {"start": "2013-04-01T00:00:00Z", "end": scen()["avail_end"]}
        def get_cost(self, **kw):
            assert (pd.Timestamp(kw["end"]) - pd.Timestamp(kw["start"])) <= pd.Timedelta(minutes=5) and len(kw["symbols"]) <= 60
            if scen().get("cost_raises"): raise RuntimeError("simulated cost-check outage")
            return scen().get("cost", 6e-5 if len(kw["symbols"]) > 1 else 3e-6)
    class _Sym:
        def resolve(self, dataset, symbols, stype_in, stype_out, start_date, end_date):
            sc = scen(); return {"result": {s: [1] for s in symbols if start_date in sc["expiry_days"]}}
    class _Data:
        def __init__(self, df): self._df = df
        def to_df(self): return self._df
    class Historical:
        def __init__(self, key):
            assert key == "db-testkey"
            self.metadata, self.symbology, self.timeseries = _Meta(), _Sym(), _TS()
    class _TS:
        def get_range(self, **kw):
            sc = scen(); one = len(kw["symbols"]) == 1; open(sc["calls_file"], "a").write(kw["start"][:16] + " " + str(len(kw["symbols"])) + "\\n")
            if sc.get("fail_paid") or (one and sc.get("fail_single")): raise RuntimeError("simulated 500")
            t0, t1 = pd.Timestamp(kw["start"]), pd.Timestamp(kw["end"]); idx = pd.date_range(t0, t1 - pd.Timedelta(minutes=1), freq="1min")
            hm = t0.tz_convert("America/New_York").strftime("%H:%M"); spot = sc["spot"]["09:35" if hm < "10:00" else ("12:00" if hm < "12:30" else "15:55")]
            if one and hm >= "12:30" and sc.get("no_exit"):
                return _Data(pd.DataFrame(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).set_index("ts_recv"))
            rows = []
            for s in kw["symbols"]:
                K = occ_k(s); intr = max(spot - K, 0) if s[12] == "C" else max(K - spot, 0); tv = 1.2 if hm < "10:00" else (0.6 if hm < "12:30" else 0.05)
                for i, t in enumerate(idx):
                    if sc.get("no_parity") and s[12] == "P": continue
                    m = intr + tv * max(0.0, 1 - abs(spot - K) / 6) + 0.01 * i
                    rows.append(dict(ts_recv=t, symbol=s, bid_px_00=round(m - 0.02, 4), ask_px_00=round(m + 0.02, 4)))
            return _Data(pd.DataFrame(rows).set_index("ts_recv"))
''')
SIG1 = "signal_day,vix,spy_close,trade_day,trade_day_open\n2026-11-20,35.89,689.81,2026-11-23,700.4\n2026-12-01,31.0,650.0,,\n"


def setup(home, ledger=True, sig=SIG1, state=None):
    for d in ("fwdV/out", "fwdQ/out/z6", "fake/databento"):
        os.makedirs(os.path.join(home, d), exist_ok=True)
    open(os.path.join(home, "fake/databento/__init__.py"), "w").write(FAKE)
    for f in ("fwd_realquotes_v1.py", "fwd_z6_recorder_v1.py"):
        shutil.copy(os.path.join(SRC, f), os.path.join(home, "fwdQ", f))
    open(os.path.join(home, "fwdV/out/v20_fear_signal_days.csv"), "w").write(sig)
    if ledger:
        json.dump(dict(total_usd=1e-5, requests=[]), open(os.path.join(home, "fwdQ/out/spend.json"), "w"))
    if state is not None:
        json.dump(state, open(os.path.join(home, "fwdQ/out/z6/state.json"), "w"))


def run(home, scen, *args):
    sp = os.path.join(home, "scen.json"); json.dump(dict(scen, calls_file=os.path.join(home, "calls.txt")), open(sp, "w"))
    env = dict(os.environ, HOME=home, FWDQ_SCEN=sp, DATABENTO_API_KEY="db-testkey", TZ="UTC")
    w = f"import sys; sys.path.insert(0, {os.path.join(home, 'fake')!r}); sys.argv=['x']+{list(args)!r}; import runpy; runpy.run_path({os.path.join(home, 'fwdQ/fwd_z6_recorder_v1.py')!r}, run_name='__main__')"
    p = subprocess.run([sys.executable, "-I", "-c", w], env=env, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr


def calls(home):
    f = os.path.join(home, "calls.txt"); return open(f).read().split("\n")[:-1] if os.path.exists(f) else []


def J(home, name):
    f = os.path.join(home, "fwdQ/out", name); return json.load(open(f)) if os.path.exists(f) else None


BASE = dict(avail_end="2026-11-25T00:00:00Z", expiry_days=["2026-11-23"], spot={"09:35": 701.3, "12:00": 705.0, "15:55": 709.0})
h = os.path.join(TMP, "A"); setup(h); z = lambda n: os.path.join(h, "fwdQ/out/z6", n)
rc, o = run(h, BASE, "--dry-run"); check("A0 dry run: exit 0, nothing paid, no record, all three requests cost-checked", rc == 0 and calls(h) == [] and not os.path.exists(z("z6_record.csv")) and o.count("would cost") == 3, o[-400:])
rc, o = run(h, BASE); R = pd.read_csv(z("z6_record.csv")) if os.path.exists(z("z6_record.csv")) else pd.DataFrame()
check("A1 one trade day recorded with three paid requests (chain, 12:00, 15:55)", rc == 0 and len(R) == 1 and len(calls(h)) == 3 and [c.split()[1] for c in calls(h)] == ["50", "1", "1"], o[-400:])
if len(R):
    r = R.iloc[0]; exp_ask = round(0.3 + 1.2 * (1 - 0.3 / 6) + 0.01 + 0.02, 4); exp_bid = round(8.0 - 0.02, 4)
    check("A2 strike from parity (701.3 -> 701), entry at the 09:36 stamp ask", r.strike == 701.0 and str(r.entry_stamp) == "09:36" and abs(r.entry_ask - exp_ask) < 1e-6 and abs(r.spy_0935 - 701.3) < 0.02, str(r.to_dict())[:300])
    check("A3 exit bid at 15:55, the return formula, status ok", str(r.stamp_1555) == "15:55" and abs(r.bid_1555 - exp_bid) < 1e-6 and abs(r.ret_1555_pct - round(100 * (exp_bid - exp_ask - 0.014) / exp_ask, 1)) < 1e-9 and r.status == "ok")
    check("A4 the 23 Nov trade is not counted as forward", str(r.forward).lower() == "false" and J(h, "z6/z6_summary.json")["forward_trades"] == 0)
L = J(h, "spend.json"); S = J(h, "z6/state.json")
check("A5 ledger: three z6 requests added on top of the existing total; nothing left pending", len(L["requests"]) == 3 and abs(L["total_usd"] - (1e-5 + 6e-5 + 6e-6)) < 1e-12 and S["pending"] == {} and S["paid_n"]["2026-11-23"] == 3)
rc, o = run(h, BASE); check("A6 second run buys nothing", rc == 0 and len(calls(h)) == 3)

h = os.path.join(TMP, "B"); setup(h, ledger=False); rc, o = run(h, BASE); check("B1 no ledger: refused (exit 2), nothing paid, ledger not created", rc == 2 and calls(h) == [] and J(h, "spend.json") is None)

h = os.path.join(TMP, "C"); setup(h); rc, o = run(h, dict(BASE, expiry_days=[])); S = J(h, "z6/state.json")
check("C1 symbols not listed, first day: exit 1, NOT final, counted once, nothing paid", rc == 1 and calls(h) == [] and "2026-11-23" not in S["final"] and S["nolist"]["2026-11-23"]["n"] == 1, o[-300:])
rc, o = run(h, dict(BASE, expiry_days=[])); S = J(h, "z6/state.json"); check("C2 same UTC day again: still counted once", S["nolist"]["2026-11-23"]["n"] == 1)
h = os.path.join(TMP, "C3"); setup(h, state=dict(nolist={"2026-11-23": dict(n=2, last="2026-01-01")})); rc, o = run(h, dict(BASE, expiry_days=[])); S = J(h, "z6/state.json")
check("C3 not listed on the third separate day: final, nothing paid", "2026-11-23" in S["final"] and calls(h) == [])

h = os.path.join(TMP, "D"); setup(h); rc, o = run(h, dict(BASE, fail_paid=True)); L = J(h, "spend.json"); S = J(h, "z6/state.json")
check("D1 paid failure on the chain: exit 1, cost counted, one request only, failure counted", rc == 1 and len(calls(h)) == 1 and len(L["requests"]) == 1 and S["fail"]["2026-11-23"]["n"] == 1 and J(h, "z6/z6_summary.json")["errors"], o[-300:])

h = os.path.join(TMP, "E"); setup(h); rc, o = run(h, dict(BASE, avail_end="2026-11-23T12:00:00Z")); check("E1 not published yet: nothing paid, exit 0", rc == 0 and calls(h) == [])
h = os.path.join(TMP, "F"); setup(h); rc, o = run(h, dict(BASE, cost=0.02)); S = J(h, "z6/state.json")
check("F1 request above the per-request limit is not sent and not counted as a paid failure", calls(h) == [] and rc == 1 and (S or {}).get("fail", {}) == {})
h = os.path.join(TMP, "F2"); setup(h); rc, o = run(h, dict(BASE, cost_raises=True)); S = J(h, "z6/state.json")
check("F2 free cost check fails: nothing sent, exit 1, no failure counted, ledger unchanged", calls(h) == [] and rc == 1 and (S or {}).get("fail", {}) == {} and J(h, "spend.json")["requests"] == [])
h = os.path.join(TMP, "G"); setup(h); json.dump(dict(total_usd=0.99997, requests=[]), open(os.path.join(h, "fwdQ/out/spend.json"), "w")); rc, o = run(h, BASE)
check("G1 life cap: the request that would cross US$1.00 is not sent; the summary says so", calls(h) == [] and J(h, "spend.json")["total_usd"] <= 1.0 and J(h, "z6/z6_summary.json")["stopped_by_cap"] is True, o[-200:])

h = os.path.join(TMP, "H"); setup(h); rc, o = run(h, dict(BASE, fail_single=True)); S = J(h, "z6/state.json")
check("H1 exit pull fails after the entry was bought: exit 1, entry kept in state, no record yet", rc == 1 and [c.split()[1] for c in calls(h)] == ["50", "1"] and "2026-11-23" in S["pending"] and not os.path.exists(os.path.join(h, "fwdQ/out/z6/z6_record.csv")))
rc, o = run(h, BASE); R = pd.read_csv(os.path.join(h, "fwdQ/out/z6/z6_record.csv")); S = J(h, "z6/state.json")
check("H2 next run does NOT buy the chain again: two single-call requests, trade recorded", [c.split()[1] for c in calls(h)] == ["50", "1", "1", "1"] and len(R) == 1 and S["pending"] == {} and S["paid_n"]["2026-11-23"] == 4, o[-300:])

SIG2 = "signal_day,vix,spy_close,trade_day,trade_day_open\n2026-11-25,33.0,690.0,2026-11-27,700.4\n"
h = os.path.join(TMP, "I"); setup(h, sig=SIG2); rc, o = run(h, dict(BASE, avail_end="2026-11-29T00:00:00Z", expiry_days=["2026-11-27"]))
R = pd.read_csv(os.path.join(h, "fwdQ/out/z6/z6_record.csv")) if os.path.exists(os.path.join(h, "fwdQ/out/z6/z6_record.csv")) else pd.DataFrame()
check("I1 half day (27 Nov 2026): exit taken at 12:55, row saved", rc == 0 and len(R) == 1 and str(R.iloc[0].stamp_1555) == "12:55" and bool(R.iloc[0].half_day) and calls(h)[-1].startswith("2026-11-27T17:55"), o[-400:])

h = os.path.join(TMP, "J"); setup(h); rc, o = run(h, dict(BASE, no_exit=True)); R = pd.read_csv(os.path.join(h, "fwdQ/out/z6/z6_record.csv"))
ea = round(0.3 + 1.2 * (1 - 0.3 / 6) + 0.01 + 0.02, 4)
check("J1 no exit quote: row saved, counted as a total loss, flagged (exit 1), bought once", rc == 1 and len(R) == 1 and R.iloc[0].status == "no_exit_quote_counted_as_total_loss" and abs(R.iloc[0].ret_1555_pct - round(100 * (-ea - 0.014) / ea, 1)) < 1e-9 and len(calls(h)) == 3, o[-300:])
rc, o = run(h, dict(BASE, no_exit=True)); check("J2 and it is not bought again", len(calls(h)) == 3)

h = os.path.join(TMP, "K"); setup(h, state=dict(paid_n={"2026-11-23": 9})); rc, o = run(h, BASE); S = J(h, "z6/state.json")
check("K1 nine paid requests already sent for a trade day: nothing more is sent, day given up", calls(h) == [] and "2026-11-23" in S["final"] and rc == 1)

h = os.path.join(TMP, "M"); setup(h); rc, o = run(h, dict(BASE, no_parity=True)); S = J(h, "z6/state.json")
check("M1 no parity price at 09:35: no trade, final at once, chain bought once", len(calls(h)) == 1 and "2026-11-23" in S["final"]); rc, o = run(h, dict(BASE, no_parity=True)); check("M2 not bought again", len(calls(h)) == 1)
print(f"\n{len(PASS)} passed, {len(FAILS)} failed", FAILS); shutil.rmtree(TMP, ignore_errors=True); sys.exit(1 if FAILS else 0)
