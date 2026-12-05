import os, sys, json
sys.argv = ["x"]; os.environ["FR_MODE"] = "none"
src = open("fr_engine_train2_v1.py").read().split('if __name__ == "__main__":')[0]
exec(src)
WORLD = World(O0, H0, L0, C0, V0)
out = []
for n, (d, em, pick, ok) in enumerate(cases(), 1):
    day = Day(WORLD, d)
    sw5 = [(int(x[0]), x[1], round(float(x[2]), 2)) for x in day.swings[5] if x[0] <= em]
    sw1 = [(int(x[0]), x[1], round(float(x[2]), 2)) for x in day.swings[1] if x[0] <= em and x[0] > em - 90]
    zones = []
    for side in (1, -1):
        for zz in day.zones_at(em, side, kinds=("zone5", "zone1")):
            zones.append(dict(side=side, kind=zz["kind"], lo=round(float(zz["lo"]), 2), hi=round(float(zz["hi"]), 2), n=int(zz["n"])))
    bars = [[571 + j, round(float(day.o[j]), 2), round(float(day.h[j]), 2), round(float(day.l[j]), 2), round(float(day.c[j]), 2)] for j in range(em - 571 + 1) if np.isfinite(day.c[j])]
    cs = candidates_at(day, em); best = max(cs, key=clarity) if cs else None
    out.append(dict(case=n, d=d, em=em, his=pick, code=("call" if best["side"] > 0 else "put") if best else "none", verdict=best["verdict"] if best else "",
                    clarity=round(best["clarity"], 2) if best else None, trend=[day.trend(1, em), day.trend(5, em), day.trend(15, em)], sw5=sw5, sw1=sw1, zones=zones, bars=bars))
json.dump(out, open("fr_out/draw_cases.json", "w"))
print("ok", [(o["case"], len(o["sw5"]), len(o["zones"])) for o in out])
