# Erratum fixes to crypto_forward_read_1214_v1.py before the read (10 Dec 2026, review of the M2 switch, finding 7). Writes ..._v2.py; v1 kept.
src = open("crypto_forward_read_1214_v1.py").read()
E = [
    # 1. who cleared: S1-base and M2 only (M3 is recorded only and must not make a trade "both")
    ('by=("both" if all(m.get("ok") for m in models.values()) else "S1" if models.get("S1-base", {}).get("ok") else "M2") if o.get("side") else None))',
     'by=("both" if models.get("S1-base", {}).get("ok") and models.get("M2", {}).get("ok") else "S1" if models.get("S1-base", {}).get("ok") else "M2") if o.get("side") else None,\n'
     '                     rule=o.get("rule") if models else None))   # v2: the order rule in force (v1.16 from 10 Dec 19:32 AEST: S1-base, M2 recorded only)'),
    # 2. HOLD split by the rule in force
    ('H = stats(T.t0, T.ret); print("LIVE RULE (HOLD):"); show("HOLD", H)\n',
     'H = stats(T.t0, T.ret); print("LIVE RULE (HOLD):"); show("HOLD", H)\n'
     'for rl, g in T.groupby("rule"): show(f"HOLD under \'{rl}\' ({pd.to_datetime(g.t0.min(), unit=\'s\'):%d %b %H:%M} - {pd.to_datetime(g.t0.max(), unit=\'s\'):%d %b %H:%M} UTC)", stats(g.t0, g.ret))\n'),
    # 3. the four rules of PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md
    ('def select(maxfee, margin, calibrated):',
     'def select(maxfee, margin, calibrated, mode="either"):'),
    ('    c1, c2 = cl["2"], cl["3"]; take = (c1 | c2) & ~(c1 & c2 & (s["2"] != s["3"]))\n',
     '    c1, c2 = cl["2"], cl["3"]\n'
     '    take = {"either": (c1 | c2) & ~(c1 & c2 & (s["2"] != s["3"])), "S1-base alone": c1, "M2 alone": c2, "both clear": c1 & c2 & (s["2"] == s["3"])}[mode]\n'
     '    if mode == "M2 alone": c1 = np.zeros(len(c1), bool)   # side and ask from M2\n'),
    ('    show(nm, select(*args))\n',
     '    show(nm, select(*args))\n'
     'print("The four rules of PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md (margin 0.03, largest fee; owner: highest Sharpe):")\n'
     'for mode in ("either", "S1-base alone", "M2 alone", "both clear"): show(mode, select(lambda c: np.full(len(c), 0.0175), 0.03, False, mode))\n'),
]
for a, b in E:
    assert src.count(a) == 1, a[:70]
    src = src.replace(a, b)
open("crypto_forward_read_1214_v2.py", "w").write(src)
print("written crypto_forward_read_1214_v2.py")
