# Review fixes on the v1.16 candidate (10 Dec): start-up line shows M2's mode; clearer no-order reason when M2 is recorded only.
# And check_pilot_hourly.py counts M2 as a voter only when it voted.
import sys
p = sys.argv[1]; src = open(p).read()
for a, b in [
    ('    if not ok: return None, None, c, "best ask above both caps"\n',
     '    if not ok: return None, None, c, "best ask above both caps" if M2_MODE != "log" else "best ask above the cap of every model that votes (M2 recorded only)"\n'),
    ("M3 {'off (file not loaded)' if M3m is None else 'VOTES' if M3_MODE == 'vote' else 'recorded only (no vote)'}\", flush=True)",
     "M3 {'off (file not loaded)' if M3m is None else 'VOTES' if M3_MODE == 'vote' else 'recorded only (no vote)'}, \"\n"
     "          f\"M2 {'recorded only (no vote): orders by S1-base' if M2_MODE == 'log' else 'VOTES (either model)'}\", flush=True)"),
]:
    assert src.count(a) == 1, a[:70]
    src = src.replace(a, b)
open(p, "w").write(src)
q = sys.argv[2]; s2 = open(q).read()
a = '    voters = (("S1-base", "side2", "p2_side"), ("M2", "side3", "p3_side")) + '
b = ('    voters = (("S1-base", "side2", "p2_side"),) + ((("M2", "side3", "p3_side"),) if o["models"].get("M2", {}).get("vote", True) else ()) + '
     '   # v1.16 (10 Dec): M2 recorded only when the owner sets CRYPTO_NEWRULE_M2=log\n             ')
assert s2.count(a) == 1
s2 = s2.replace(a, b)
open(q + ".new", "w").write(s2)
print("ok")
