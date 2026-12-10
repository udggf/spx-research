# Test v1.16 pick_order on every recorded decision row: default = v1.15 exactly; "log" = S1-base alone (M3 vote combos too).
import glob, json, os, sys, importlib, math
sys.path.insert(0, "/home/weatherbot/crypto_lab/pkg_nr1")
rows = []
for f in sorted(glob.glob("/home/weatherbot/crypto_lab/data/newrule_paper/decisions_*.jsonl")):
    for l in open(f):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if "side3" in r and "skip" not in r and "books" in r:
            rows.append(r)
print("rows", len(rows))


def load(name, m2=None, m3=None):
    for k, v in (("CRYPTO_NEWRULE_M2", m2), ("CRYPTO_NEWRULE_M3", m3)):
        if v is None: os.environ.pop(k, None)
        else: os.environ[k] = v
    for mod in ("newrule_paper_v115_test", "newrule_paper_v116_test"):
        sys.modules.pop(mod, None)
    return importlib.import_module(name)


bad = 0
for m3 in (None, "vote"):
    old = load("newrule_paper_v115_test", m3=m3)
    for m2 in (None, "vote", "", "LOG ", "log"):
        new = load("newrule_paper_v116_test", m2=m2, m3=m3)
        n_diff = n_ord = 0
        for r in rows:
            a = old.pick_order(dict(r)); b = new.pick_order(dict(r))
            if (m2 or "").strip().lower() != "log":
                if a[0] != b[0] or a[1] != b[1] or a[3] != b[3]: n_diff += 1
            else:
                c = b[2]; s1 = c["S1-base"]
                ok = [n for n in ("S1-base", "M3") if n in c and c[n]["ok"] and c[n].get("vote", True)]
                exp_side = None if not ok or len({c[n]["side"] for n in ok}) > 1 else c[ok[0]]["side"]
                exp_cap = None if exp_side is None else max(c[n]["cap"] for n in ok)
                if b[0] != exp_side or b[1] != exp_cap or c["M2"].get("vote") is not False: n_diff += 1
                if m3 is None and (b[0] is not None) != bool(s1["ok"]): n_diff += 1
            n_ord += b[0] is not None
        bad += n_diff
        print(f"M3={m3!s:5s} M2={m2!r:7s} orders {n_ord:4d} mismatches {n_diff}")
print("ALL OK" if bad == 0 else f"FAIL {bad}")
