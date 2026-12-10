"""Replay Fifteen add-on (owner 6 Dec: "include those"): 5 losing arm A trades on FOMC / tariff days, seeded, excluding trades already shown with outcomes."""
import os, sys, json
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
P = lambda x: round(float(x) / 1e4, 3)
NEWS = {20220126, 20220316, 20220406, 20220504, 20220615, 20220727, 20220921, 20221102, 20221214, 20230201, 20230322, 20230503, 20230614, 20230726,
        20230920, 20231101, 20231213, 20240131, 20240320, 20240501, 20240612, 20240731, 20240918, 20241107, 20241218, 20250129, 20250319, 20250507,
        20250618, 20250730, 20250917, 20251029} | set(range(20250402, 20250411))
shown = {tuple(int(v) for v in x.split(":")) for x in sys.stdin.read().strip().split(",") if x}
tr = pd.read_parquet(os.path.join(OUT, "trades_A_hold15.parquet"))
pool = tr[(tr["bp"] < 0) & tr["di"].isin(NEWS)].sort_values(["di", "m"]).reset_index(drop=True)
pool = pool[[(int(a), int(b)) not in shown for a, b in zip(pool["di"], pool["m"])]].reset_index(drop=True)
pick = pool.iloc[sorted(np.random.default_rng(20261207).choice(len(pool), 5, replace=False))].sample(frac=1, random_state=7)
out = json.load(open(os.path.join(OUT, "replay15.json")))
for k, t in enumerate(pick.itertuples(), 16):
    d = int(t.di); i = ROW[d]; prev = [int(x) for x in DAYS_ALL[max(0, i - 2):i]]
    def bars(dd): ii = ROW[dd]; return [[571 + j, P(O0[ii, j]), P(H0[ii, j]), P(L0[ii, j]), P(C0[ii, j])] for j in range(390) if np.isfinite(C0[ii, j])]
    pb = bars(prev[-1]) if prev else []
    out.append(dict(id=f"r{k:02d}", d=d, em=int(t.m), bot_side=int(t.side), bot_bp=round(float(t.bp), 1), bot_exit=int(t.exit_m), bot_verdict=t.verdict, bot_tf=int(t.tf), news=True,
                    pdh=max(b[2] for b in pb) if pb else None, pdl=min(b[3] for b in pb) if pb else None, pdc=pb[-1][4] if pb else None,
                    prev=[bars(dd) for dd in prev], bars=bars(d)))
json.dump(out, open(os.path.join(OUT, "replay20.json"), "w"))
print(len(pool), [(o["id"], o["d"], o["em"], o["bot_side"], o["bot_bp"]) for o in out[15:]])
