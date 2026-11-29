"""Where does the bot fail on calls that are NOT the owner's own uncertainty? (diagnosis, 28 Nov 2026; nothing chosen or tuned).
v3 leave-one-out calls on the 96; his note classed sure / unsure / none with the diagnosis word list; what-if: fix only the bot's misses on
his SURE calls. Laptop only."""
import os, sys, json, glob, re
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
exec(open(os.path.join(AN, "bot_v3_1_wait_gate_v1.py"), encoding="utf8").read().split(chr(10) + 'if __name__ == "__main__":')[0])
CL = ["buy", "hold", "sell"]; EDITED = {"s014", "s016", "s022", "s024", "s040", "s041"}
KD = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json"))); KS = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
KT = json.load(open(os.path.join(IB, "paper_bots", "teachback_key_v1_LOCAL_ONLY.json")))
rows = []
for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))):
    a = json.load(open(f, encoding="utf8"))
    if int(a["mid"][1:]) >= 69: rows.append(dict(id=a["mid"], date=KD[a["mid"]]["date"], t=KD[a["mid"]]["t"], dir=a["dir"], note=a.get("note") or ""))
for i in range(45):
    j = json.load(open(os.path.join(AN, "spx_desk_answers", "data", "users", "me", f"s{i:03d}.json"), encoding="utf8")); a = j.get("data", j)
    rows.append(dict(id=a["mid"], date=KS[a["mid"]]["date"], t=KS[a["mid"]]["t"], dir=a["dir"], note=a.get("note") or ""))
M = pd.DataFrame(rows)
TB = pd.DataFrame([dict(date=v["date"], t=v["t"], dir=json.load(open(os.path.join(AN, "teachback_answers", "data", "users", "me", f"{m}.json"), encoding="utf8"))["own"]) for m, v in sorted(KT.items())])
X = np.nan_to_num(np.array([v3(r.date, r.t) for r in M.itertuples()], float)); XT = np.nan_to_num(np.array([v3(r.date, r.t) for r in TB.itertuples()], float))
y = np.array([CL.index(x) for x in M.dir]); yt = np.array([CL.index(x) for x in TB.dir]); P = np.zeros((len(y), 3))
for i in range(len(y)):
    tr = np.arange(len(y)) != i; Xa, ya = np.vstack([X[tr], XT]), np.r_[y[tr], yt]
    P[i] = 0.5 * knnP(Xa, ya, X[i:i + 1], 5)[0] + 0.5 * logP(Xa, ya, X[i:i + 1], 1.5, it=500)[0]
p = P.argmax(1)
UNS = r"could also|can hold|maybe|may |might|unclear|not sure|\?|wait|but|either|hold is reasonable|hoping|possib|potential"
M["note_class"] = ["none" if not n.strip() else "unsure" if re.search(UNS, n.lower()) else "sure" for n in M.note]
M["bot"] = [CL[k] for k in p]; M["right"] = p == y; M["conf"] = P.max(1)
M["miss"] = np.where(M.right, "", np.where((y != 1) & (p != 1), "wrong side", np.where(y == 1, "traded when he held", "held when he traded")))
print(f"v3 leave-one-out: kappa {kap(y, p):+.3f}, exact {np.mean(p == y):.1%}")
print(pd.crosstab(M.note_class, M.right.map({True: "right", False: "missed"}), margins=True).to_string())
print("\nmisses by type and note:"); print(pd.crosstab(M[~M.right].miss, M[~M.right].note_class, margins=True).to_string())
fix = p.copy(); sure = (M.note_class == "sure").values; fix[sure] = y[sure]
fix2 = p.copy(); fix2[(M.note_class != "unsure").values] = y[(M.note_class != "unsure").values]
print(f"\nWHAT-IF: bot fixes all its misses on his SURE-note calls -> kappa {kap(y, fix):+.3f} | also on no-note calls -> {kap(y, fix2):+.3f} | "
      f"(misses left only on his unsure calls)")
print("\nTHE BOT'S OWN MISSES (his note sure), with what it saw:")
for r, f in zip(M.itertuples(), X):
    if r.note_class == "sure" and not r.right:
        seen = {k: round(float(f[I[k]]), 2) for k in ("solid1", "solid5", "short_dir", "long_pos", "rev_setup", "D_tails", "4h_tails", "sup_d", "res_d")}
        print(f"  {r.id}: he {r.dir.upper()}, bot {r.bot.upper()} ({r.conf:.2f}) | {r.note[:150]}\n      bot saw {seen}")
M.drop(columns=["note"]).to_csv(os.path.join(AN, "bot_own_misses_v1.csv"), index=False)
