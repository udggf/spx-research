"""Offline test of pick_order with M3 (newrule_paper v1.14): recorded-only and voting modes. No network, no order."""
import importlib, os, sys
ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name)


def load(mode):
    os.environ["CRYPTO_NEWRULE_M3"] = mode
    if "nrp" in sys.modules: del sys.modules["nrp"]
    import importlib.util
    spec = importlib.util.spec_from_file_location("nrp", "newrule_paper_test.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def row(p2, s2, p3, s3, p4=None, s4=None, ask_up=0.50, ask_dn=0.52):
    r = dict(side2=s2, p2_side=p2, side3=s3, p3_side=p3, books={"Up": {"asks": [[ask_up, 100]]}, "Down": {"asks": [[ask_dn, 100]]}})
    if p4 is not None: r.update(side4=s4, p4_side=p4)
    return r


for mode in ("log", "vote"):
    N = load(mode); print(f"-- CRYPTO_NEWRULE_M3={mode}: M3_MODE={N.M3_MODE}")
    # 1. only M3 clears (S1 / M2 too weak): order only when voting
    side, cap, per, why = N.pick_order(row(0.52, "Up", 0.52, "Up", 0.58, "Up"))
    check(f"{mode}: M3 alone clears -> {'order Up' if mode == 'vote' else 'no order'}", (side == "Up") if mode == "vote" else (side is None))
    check(f"{mode}: M3 always recorded with its vote flag", per["M3"]["vote"] == (mode == "vote") and per["M3"]["ok"])
    # 2. S1 clears Up, M3 clears Down: voting -> no order (opposite); log -> order Up
    side, cap, per, why = N.pick_order(row(0.58, "Up", 0.52, "Up", 0.58, "Down", ask_dn=0.50))
    check(f"{mode}: S1 Up vs M3 Down -> {'no order' if mode == 'vote' else 'order Up'}", (side is None) if mode == "vote" else (side == "Up"))
    # 3. no M3 entry at all (inputs missing): unchanged two-model rule
    side, cap, per, why = N.pick_order(row(0.58, "Up", 0.52, "Up"))
    check(f"{mode}: no M3 -> two-model rule", side == "Up" and "M3" not in per)
    # 4. limit = the larger clearing cap
    side, cap, per, why = N.pick_order(row(0.58, "Up", 0.52, "Up", 0.62, "Up", ask_up=0.50))
    check(f"{mode}: limit is the larger clearing cap", abs(cap - (0.57 if mode == "vote" else 0.53)) < 1e-9)
print("ALL PASS" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
