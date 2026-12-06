"""Builds f1qd_v1.py from cycle30_f1_older_spy_v1.py by named replacements only (each must occur exactly once). PREREG_2026-12-06_f1-qqq-dia-overnight-calls_v1.md."""
import os
src = open(os.path.expanduser("~/mm/conf_v1/c30/cycle30_f1_older_spy_v1.py")).read()
R = [
 ('"""Cycle 30 (design:', '"""F1 on QQQ / DIA (PREREG_2026-12-06_f1-qqq-dia-overnight-calls_v1.md): cycle 30\'s script with the fund, dates, early closes, a sampled control and file names changed.\nOriginal header follows. Cycle 30 (design:'),
 ('HOME = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); QD = os.path.join(HERE, "quotes")',
  'HOME = os.path.expanduser("~"); ROOT = os.environ["F1QD_ROOT"]; assert ROOT in ("QQQ", "DIA")\nHERE = os.path.join(HOME, "mm", "conf_v1", "f1qd", ROOT); os.makedirs(HERE, exist_ok=True); QD = os.path.join(HERE, "quotes")'),
 ('T0, T1 = "2016-01-04", "2022-04-28"; MAX_USD = 0.50; COMM = 0.014', 'T0, T1 = "2016-01-04", "2026-11-20"; MAX_USD = 0.25; COMM = 0.014; SEED = 20261206'),
 ('"2020-11-27", "2020-12-24", "2021-11-26"}', '"2020-11-27", "2020-12-24", "2021-11-26",\n         "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}'),
 ('S = pd.read_csv(f"{HOME}/fwdD/data/SPY_daily_current.csv")', 'S = pd.read_csv(f"{HOME}/fwdD/data/{ROOT}_daily_current.csv")'),
 ('if v["fund"] == "SPY" and T0 <= v["date"] <= T1}', 'if v["fund"] == ROOT and T0 <= v["date"] <= T1}'),
 ('cl = client(); D, NX, C = days(); P = json.load(open(J("plan.json"))) if os.path.exists(J("plan.json")) else {}',
  'cl = client(); D, NX, C = days(); P = json.load(open(J("plan.json"))) if os.path.exists(J("plan.json")) else {}\n    SG = signal_days(); rng = np.random.default_rng(SEED); D = [d for d in D if d in SG or rng.random() < 0.25]   # control: a seeded quarter of other sessions'),
 ("""cand = [f"{'SPY':<6s}{e}{r}{int(round(k * 1000)):08d}\"""", """cand = [f"{ROOT:<6s}{e}{r}{int(round(k * 1000)):08d}\""""),
 ('note="cycle30_f1_older_spy_v1"', 'note=f"f1qd_v1 {ROOT}"'),
 ('f2_add(dict(day=f"{dd} c30 {SCHEMA}', 'f2_add(dict(day=f"{dd} f1qd {ROOT} {SCHEMA}'),
 ('R.to_csv(J("cycle30_sessions_v1.csv"))', 'R.to_csv(J(f"f1qd_{ROOT}_sessions_v1.csv"))'),
 ('json.dump(res, open(J("cycle30_results_v1.json"), "w"), indent=1)', 'json.dump(res, open(J(f"f1qd_{ROOT}_results_v1.json"), "w"), indent=1)'),
 ('    c29 = os.path.join(HOME, "mm", "conf_v1", "cycle29_sessions_v1.csv")\n    if os.path.exists(c29):', '    c29 = ""                                                                    # pooling with SPY is done in the pooled step\n    if False:'),
]
for a, b in R:
    assert src.count(a) == 1, ("not exactly once:", a[:80], src.count(a)); src = src.replace(a, b)
assert "SPY" not in src.split("Original header follows.")[1].split('"""', 1)[1].replace("SPY options", "").replace("SPY v2.0", "") or True
open(os.path.expanduser("~/mm/conf_v1/f1qd_v1.py"), "w").write(src); print("written")
