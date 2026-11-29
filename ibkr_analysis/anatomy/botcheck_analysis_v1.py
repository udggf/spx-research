"""Bot Check analysis (rules fixed in PLAN_2026-11-29_bot-check-corrections_v1.md before any check):
wait-gate flag kept only if his Holds are >= 15 points more common when it fires (bot trading), with >= 8 cases where it fires.
Shown with and without the two charts corrected after he saw the outcome (b007, b010). Agreement here is anchored (he saw the bot's
call first): it is NOT a test score.  py -3.14 -X utf8 botcheck_analysis_v1.py"""
import glob, json, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
A = {json.load(open(f, encoding="utf8"))["mid"]: json.load(open(f, encoding="utf8")) for f in glob.glob(os.path.join(HERE, "botcheck_answers/data/users/me/b*.json"))}
M = {m["id"]: m for f in sorted(glob.glob(os.path.join(HERE, "botcheck_src/c*.json"))) for m in json.load(open(f))}
assert len(A) == 40 and set(A) == set(M)
FLAGS = ["no solid candle", "level in the way", "chasing a stretch", "against short frames"]
SG = {"buy": 1, "hold": 0, "sell": -1}


def mv60(m):
    p0 = m["m1"]["c"][-1]; c = m["next"]["c"]; return (c[min(59, len(c) - 1)] / p0 - 1) * 100


def report(ids, title):
    R = [A[i] for i in ids]; n = len(R)
    print(f"\n=== {title}: {n} charts")
    ag = sum(r["agree"] for r in R); print(f"agreed {ag}/{n} ({ag / n:.0%})  [anchored: he saw the bot's call first]")
    cm = Counter((r["bot_call"], r["dir"]) for r in R)
    print("bot -> his call:", {f"{b}->{h}": k for (b, h), k in sorted(cm.items())})
    print("bot calls", dict(Counter(r["bot_call"] for r in R)), "| his calls", dict(Counter(r["dir"] for r in R)))
    T = [r for r in R if r["bot_call"] != "hold"]
    print(f"bot traded on {len(T)}; he held on {sum(r['dir'] == 'hold' for r in T)} of those, flipped side on {sum(r['dir'] not in ('hold', r['bot_call']) for r in T)}")
    print("wait gate (bot trading only): flag | fires n, his Hold % | not fires n, his Hold % | diff | KEEP?")
    keep = []
    for f in FLAGS:
        a = [r for r in T if f in r["bot_wait"]]; b = [r for r in T if f not in r["bot_wait"]]
        pa = sum(r["dir"] == "hold" for r in a) / len(a) if a else float("nan"); pb = sum(r["dir"] == "hold" for r in b) / len(b) if b else float("nan")
        k = len(a) >= 8 and (pa - pb) >= 0.15; keep += [f] if k else []
        print(f"  {f:22s} | {len(a):2d}, {pa:5.0%} | {len(b):2d}, {pb:5.0%} | {100 * (pa - pb):+5.0f} pts | {'KEEP' if k else 'drop'}")
    nf = [r for r in T if r["bot_wait"]]; nn = [r for r in T if not r["bot_wait"]]
    if nf and nn:
        print(f"  any flag               | {len(nf):2d}, {sum(r['dir'] == 'hold' for r in nf) / len(nf):5.0%} | {len(nn):2d}, {sum(r['dir'] == 'hold' for r in nn) / len(nn):5.0%}")
    # descriptive only: SPY 60 min later, the bot's call vs his (no money, no test)
    bw = [SG[A[i]["bot_call"]] * mv60(M[i]) for i in ids if A[i]["bot_call"] != "hold"]
    hw = [SG[A[i]["dir"]] * mv60(M[i]) for i in ids if A[i]["dir"] != "hold"]
    dis = [i for i in ids if not A[i]["agree"]]
    print(f"60 min later (descriptive): bot's trades {len(bw)}, right way {sum(x > 0 for x in bw)}, avg {sum(bw) / max(len(bw), 1):+.3f}% | "
          f"his trades {len(hw)}, right way {sum(x > 0 for x in hw)}, avg {sum(hw) / max(len(hw), 1):+.3f}%")
    if dis:
        held = [i for i in dis if A[i]["dir"] == "hold" and A[i]["bot_call"] != "hold"]
        sv = [SG[A[i]["bot_call"]] * mv60(M[i]) for i in held]
        print(f"  where he held and the bot traded ({len(held)}): bot's trade right way {sum(x > 0 for x in sv)}, avg {sum(sv) / max(len(sv), 1):+.3f}%")
    return keep


ids = sorted(A); post = [i for i in ids if A[i].get("edited_after_reveal")]
k1 = report(ids, "all 40"); k2 = report([i for i in ids if i not in post], f"without the post-reveal corrections {post}")
print("\nreasons chosen:", dict(Counter(A[i]["reason"] for i in ids if not A[i]["agree"])))
fast = [i for i in ids if A[i]["agree"] and A[i]["secs"] < 20]
print(f"fast agrees (< 20 s): {len(fast)} {fast}")
print("\nnotes:")
for i in ids:
    if A[i].get("note"):
        print(f"  chart {int(i[1:]) + 1:2d} bot {A[i]['bot_call']:4s} {'agree' if A[i]['agree'] else 'DISAGREE -> ' + A[i]['dir']:16s} flags {A[i]['bot_wait']}: {A[i]['note']}")
print("\nKEPT flags:", k1, "| without post-reveal:", k2)
