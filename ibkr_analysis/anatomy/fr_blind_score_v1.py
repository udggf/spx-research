"""Score Blind 440 answers (PREREG_2026-12-06_blind-440_v1.md). Input: fr_out/blind/answers.json ({id: {pick, conf}}). Uses the frozen exits and
first touch unchanged. Output: fr_out/blind/scored.json (per chart) and a summary with random-side shuffles."""
import os, sys, json
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_hisexit_v1.py").read().split("A = pd.read_parquet")[0])                                # WORLD, his_exit (frozen)
_s = open("fr_ft_v1.py").read(); exec(_s[_s.index("def load_sec"):_s.index("def job")]); SEC = os.path.expanduser("~/mm/spy1s/out")
KEY = {k["id"]: k for k in json.load(open(os.path.join(OUT, "blind", "blind_key.json")))}
ANS = json.load(open(os.path.join(OUT, "blind", "answers.json")))
rows = []
for cid, a in sorted(ANS.items()):
    k = KEY[cid]; d, m = k["d"], k["m"]; day = Day(WORLD, d); i = ROW[d]
    res = {}
    for side in (1, -1):
        pct, hold = his_exit(day, m, side); ft = first_touch(day, load_sec(d, i), m, side, 1.0)[0]; res[side] = (pct, hold, ft)
    pick = a.get("pick"); s_chart = {"Call": 1, "Put": -1}.get(pick, 0); s_real = -s_chart if k["mirror"] else s_chart
    je = m - 571 + 1; e = O0[i, je]; mv = lambda h: float((C0[i, min(389, je + h)] / e - 1) * 100 * (-1 if k["mirror"] else 1)) if np.isfinite(C0[i, min(389, je + h)]) else None
    r = dict(id=cid, kind=k["kind"], minute_rule=k["minute_rule"], pick=pick, conf=a.get("conf"), real_side=s_real,
             chart_move_pct={"5m": mv(5), "15m": mv(15), "30m": mv(30), "60m": mv(60)},          # as seen on his chart (mirrored if the chart was)
             call_pct=res[1][0] if not k["mirror"] else res[-1][0], put_pct=res[-1][0] if not k["mirror"] else res[1][0])
    if s_real:
        r["his_pct"], r["his_hold"], r["his_ft"] = res[s_real]
    if k["kind"] == "repeat": r["repeat_of"] = next(x["id"] for x in KEY.values() if x["kind"] == "normal" and x["d"] == d and x["m"] == m)
    rows.append(r)
json.dump(rows, open(os.path.join(OUT, "blind", "scored.json"), "w"), indent=0)
T = [r for r in rows if r.get("his_pct") is not None and r["kind"] != "mirror"]
x = np.array([r["his_pct"] for r in T]); rng = np.random.default_rng(9)
alt = np.array([[r["call_pct"], r["put_pct"]] for r in T])
sh = np.array([alt[np.arange(len(T)), rng.integers(0, 2, len(T))].mean() for _ in range(10000)])
ft = [r["his_ft"] for r in T if r["his_ft"] != 0]
summ = dict(answered=len(rows), calls_puts_normal_and_repeat=len(T), skips=sum(1 for r in rows if r["pick"] == "Skip"),
            mean_pct=float(x.mean()) if len(x) else None, winners=int((x > 0).sum()), total_pct=float(x.sum()),
            shuffle_mean=float(sh.mean()), shuffle_p=float((sh >= x.mean()).mean()) if len(x) else None,
            always_call_mean=float(np.mean([r["call_pct"] for r in T])) if T else None,
            first_touch_share=float(np.mean([f > 0 for f in ft])) if ft else None, first_touch_n=len(ft))
print(json.dumps(summ))
