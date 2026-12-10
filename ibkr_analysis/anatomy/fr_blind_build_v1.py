"""Blind 440 chart builder (PREREG_2026-12-06_blind-440_v1.md). Draws moments with a fixed seed from 2019-2020 WITHOUT looking at anything after
the decision minute, and writes: fr_out/blind/blind_s1..s5.json (published, blinded) and fr_out/blind/blind_key.json (kept private: session,
minute, scale, mirror)."""
import os, sys, json
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
exec(open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0])
OD = os.path.join(OUT, "blind"); os.makedirs(OD, exist_ok=True)
rng = np.random.default_rng(20261206)
DI = [int(d) for d in DAYS_ALL]; SESS = [d for d in DI if 20190101 <= d <= 20201231]
SESS = [d for d in SESS if DI.index(d) >= 22]                                                         # needs 20 prior sessions for the busy rule
P = lambda x: round(float(x) / 1e4, 4)
M_LO, M_HI = 586, 931                                                                                 # decisions 09:45-15:30 (bar m ends at clock m)


def tr5(i):
    """Trailing 5-minute range at each minute (bars m-4..m), known at m's close."""
    h, l = H0[i], L0[i]; out = np.full(390, np.nan)
    for j in range(4, 390):
        hh, ll = h[j - 4:j + 1], l[j - 4:j + 1]
        if np.isfinite(hh).all() and np.isfinite(ll).all(): out[j] = hh.max() - ll.min()
    return out


def busy_minute(d):
    n = DI.index(d); i = ROW[d]; cur = tr5(i); prev = np.vstack([tr5(ROW[DI[k]]) for k in range(n - 20, n)])
    q80 = np.nanpercentile(prev, 80, axis=0); ok = [m for m in range(M_LO, M_HI + 1) if np.isfinite(cur[m - 571]) and cur[m - 571] >= q80[m - 571]]
    return int(rng.choice(ok)) if ok else int(rng.integers(M_LO, M_HI + 1))


def chart(d, m, k, mirror):
    """Blinded chart: today's 1m bars to m, the 2 previous sessions as 5m bars, last 10 daily bars; prices x k (mirrored if asked)."""
    n = DI.index(d); i = ROW[d]; ref = C0[i, m - 571]
    f = (lambda x: round(float((2 * ref - x) * k) / 1e4, 2)) if mirror else (lambda x: round(float(x * k) / 1e4, 2))
    def ohlc(o, h, l, c): return [f(o), f(l), f(h), f(c)] if mirror else [f(o), f(h), f(l), f(c)]
    today = [[571 + j] + ohlc(O0[i, j], H0[i, j], L0[i, j], C0[i, j]) + [int(V0[i, j] * k) if np.isfinite(V0[i, j]) else 0]
             for j in range(m - 571 + 1) if np.isfinite(C0[i, j])]
    prev = []
    for s, kk in enumerate((n - 2, n - 1)):
        ii = ROW[DI[kk]]
        for q in range(78):
            js = range(q * 5, q * 5 + 5); c_ = [C0[ii, j] for j in js if np.isfinite(C0[ii, j])]
            if len(c_) < 5: continue
            o_ = O0[ii, q * 5]; h_ = np.nanmax(H0[ii, q * 5:q * 5 + 5]); l_ = np.nanmin(L0[ii, q * 5:q * 5 + 5]); v_ = np.nansum(V0[ii, q * 5:q * 5 + 5])
            prev.append([s, 575 + 5 * q] + ohlc(o_, h_, l_, c_[-1]) + [int(v_ * k)])
    daily = []
    for kk in range(n - 10, n):
        ii = ROW[DI[kk]]; c_ = C0[ii][np.isfinite(C0[ii])]
        if not len(c_): continue
        daily.append(ohlc(O0[ii][np.isfinite(O0[ii])][0], np.nanmax(H0[ii]), np.nanmin(L0[ii]), c_[-1]))
    pdh, pdl, pdc = daily[-1][1], daily[-1][2], daily[-1][3]
    return dict(t=int(m), today=today, prev=prev, daily=daily, pdh=pdh, pdl=pdl, pdc=pdc)


pick = list(rng.choice(SESS, 400, replace=False)); normal, mirr = pick[:360], pick[360:]
cases, key = [], []
for n_, d in enumerate(normal):
    m = int(rng.integers(M_LO, M_HI + 1)) if n_ < 180 else busy_minute(int(d))
    key.append(dict(kind="normal", minute_rule="random" if n_ < 180 else "busy", d=int(d), m=m, k=float(rng.uniform(0.6, 1.6)), mirror=False))
for d in mirr:
    key.append(dict(kind="mirror", minute_rule="random", d=int(d), m=int(rng.integers(M_LO, M_HI + 1)), k=float(rng.uniform(0.6, 1.6)), mirror=True))
order = [int(x) for x in rng.permutation(400)]                                                       # normals 0-359, mirrors 360-399
pos0 = {o: p for p, o in enumerate(order)}
eligible = [x for x in range(360) if pos0[x] < 330]                                                   # room for a repeat at least 60 charts later
rep_src = [int(x) for x in rng.choice(eligible, 40, replace=False)]
for s_ in rep_src:
    b = key[s_]; key.append(dict(kind="repeat", of=s_, minute_rule=b["minute_rule"], d=b["d"], m=b["m"], k=float(rng.uniform(0.6, 1.6)), mirror=False))
    p0 = order.index(s_); ins = int(rng.integers(p0 + 60, len(order) + 1)); order.insert(ins, len(key) - 1)
pos = {o: p for p, o in enumerate(order)}
assert len(order) == 440 and all(pos[key[o]["of"]] <= p - 60 for p, o in enumerate(order) if key[o]["kind"] == "repeat")
for p, o in enumerate(order):
    kk = key[o]; kk["id"] = f"b{p + 1:03d}"; cases.append(dict(id=kk["id"], **chart(kk["d"], kk["m"], kk["k"], kk["mirror"])))
for s in range(5):
    json.dump(cases[s * 88:(s + 1) * 88], open(os.path.join(OD, f"blind_s{s + 1}.json"), "w"), separators=(",", ":"))
json.dump(sorted(key, key=lambda x: x["id"]), open(os.path.join(OD, "blind_key.json"), "w"), indent=0)
print("cases", len(cases), "sizes", [os.path.getsize(os.path.join(OD, f"blind_s{s + 1}.json")) for s in range(5)])
