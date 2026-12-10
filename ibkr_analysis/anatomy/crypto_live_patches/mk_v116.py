# Build newrule_paper v1.16 candidate from the live v1.15 file (owner 10 Dec 2026: "Do it now" - a switch to stop M2-only orders).
# Only change: owner switch CRYPTO_NEWRULE_M2. Unset or anything but "log" = M2 votes exactly as v1.15. "log" = M2 recorded only.
import sys
src = open(sys.argv[1]).read()
edits = [
    ('M3_MODE = os.getenv("CRYPTO_NEWRULE_M3", "log").strip().lower()      # owner\'s switch: "vote" = M3 is a third vote; anything else = recorded only\n',
     'M3_MODE = os.getenv("CRYPTO_NEWRULE_M3", "log").strip().lower()      # owner\'s switch: "vote" = M3 is a third vote; anything else = recorded only\n'
     'M2_MODE = os.getenv("CRYPTO_NEWRULE_M2", "vote").strip().lower()     # v1.16 owner\'s switch: "log" = M2 recorded only (orders by S1-base alone); unset / anything else = M2 votes as v1.15\n'),
    ('VERSION = "newrule_paper_v1.15"   #',
     'VERSION = "newrule_paper_v1.16"   # v1.16 (10 Dec, owner: "Do it now" after M2-only trades won 1 of 9 live): owner switch CRYPTO_NEWRULE_M2=log makes M2 recorded only, so orders go by S1-base alone (or S1-base / M3 when M3 votes); unset = v1.15 exactly\n# was "newrule_paper_v1.15"   #'),
    ('    if "M3" in c: c["M3"]["vote"] = M3_MODE == "vote"                # v1.14: M3 always recorded; it decides only when the owner sets CRYPTO_NEWRULE_M3=vote\n',
     '    if "M3" in c: c["M3"]["vote"] = M3_MODE == "vote"                # v1.14: M3 always recorded; it decides only when the owner sets CRYPTO_NEWRULE_M3=vote\n'
     '    if M2_MODE == "log": c["M2"]["vote"] = False                     # v1.16: M2 still worked out and recorded; with the owner\'s switch it no longer decides\n'),
    ('r["order"] = dict(rule="real-ask 3c, either model" + (" or M3" if M3_MODE == "vote" else ""),',
     'r["order"] = dict(rule=("real-ask 3c, S1-base (M2 recorded only)" if M2_MODE == "log" else "real-ask 3c, either model") + (" or M3" if M3_MODE == "vote" else ""),'),
]
for a, b in edits:
    assert src.count(a) == 1, a[:80]
    src = src.replace(a, b)
open(sys.argv[2], "w").write(src)
print("written", sys.argv[2])
