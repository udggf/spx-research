#!/bin/bash
# read-only progress view of the wick test: prints once (loop it from the terminal)
python3 - <<'PY'
import os, re, time
os.chdir(os.path.expanduser("~/mm/ag_work/lw_out"))
def rd(f):
    try: return open(f, errors="ignore").read()
    except OSError: return ""
c4, c6, r = rd("chain4.log"), rd("chain6.log"), rd("chain3_real.log"); n3 = rd("chain3_noise.log")
fold = lambda s: len(re.findall(r"(?:fold|wf) \d trees", s))  # noqa: E731
S = [("False-alarm check (bodies and wicks shuffled)", 70, "== shuf_b12 done" in c4, fold(c4.split("== shuf_b12 done")[0]) / 6),
     ("False-alarm check (no candle effect)", 90, "== planted_b0 done" in c4, fold(c4.split("== shuf_b12 done")[-1].split("== planted_b0 done")[0]) / 18 if "== shuf_b12 done" in c4 else 0),
     ("No-peeking check", 30, "== trunc done" in c4, 0.5), ("Practice run of the final script", 25, "CHAIN4_END" in c4, 0.4), ("Start-up check", 5, "== gates recomputed" in c6, 0.3),
     ("REAL wick test, part 1", 45, "== trees folds done" in r, fold(r) / 18), ("REAL wick test, part 2", 42, "== trees wf done" in r, fold(r.split("== trees folds done")[-1]) / 12 if "== trees folds done" in r else 0),
     ("Result", 5, "CHAIN6_END" in c6, 0)]
done = 0.0; tot = sum(w for _, w, _, _ in S); cur = None; rows = []
for n, w, ok, part in S:
    if ok: done += w; rows.append("  done   " + n)
    elif cur is None: cur = n; p = min(max(part, 0), 0.97); done += w * p; rows.append(f"  NOW    {n}  ({p * 100:.0f}%)")
    else: rows.append("  later  " + n)
pct = int(100 * done / tot); stop = "STOPPED" in c6 or "started=no" in c6
print("WICK TEST   [" + "#" * (pct // 4) + "." * (25 - pct // 4) + f"]  {pct}%\n"); print("\n".join(rows)); print()
if stop: print("STOPPED before the real run: a check failed. Ask Claude why.")
elif "CHAIN6_END" in c6: print("FINISHED. Ask Claude for the result.")
print("Updated " + time.strftime("%H:%M", time.gmtime(time.time() + 36000)) + " AEST")
PY
