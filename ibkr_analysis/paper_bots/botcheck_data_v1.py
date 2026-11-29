"""Bot Check page data (28-29 Nov 2026; owner: "instead of me doing replay I look how the bot does it and correct"; fix the wait gate from his
corrections). 40 fresh moments on SPX-quote days never used in any desk / teach-back round / the 470 set; same moment format as the SPX desk
(candles = moomoo SPY 1m through spy_clean_wicks_v1.clean). For each moment the FROZEN bot v3's call, its top reasons in plain words and the
v3.1 wait-gate flags. Dates stay local (botcheck_key_LOCAL_ONLY.json). Outcomes are stored for later scoring but the page never shows them.
  py -3.14 -X utf8 botcheck_data_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(os.path.dirname(HERE), "anatomy"); sys.path.insert(0, AN)
src = open(os.path.join(HERE, "spx_desk_data_v1.py"), encoding="utf8").read()
top = src.split("index, chunk, key = [], [], {}")[0]
top = top.replace('OUT = os.path.join(AN, "spx_desk_src")', 'OUT = os.path.join(AN, "botcheck_src")').replace("default_rng(20261127)", "default_rng(20261129)")
top = top.replace('for kf in ("teachback_key_v1_LOCAL_ONLY.json", "teachback_r2_key_LOCAL_ONLY.json"):',
                  'for kf in ("teachback_key_v1_LOCAL_ONLY.json", "teachback_r2_key_LOCAL_ONLY.json", "spx_desk_key_LOCAL_ONLY.json"):')
top = top.replace("rng.choice(POOL, 80, replace=False)", "rng.choice(POOL, 40, replace=False)").replace("rng.integers(0, 61, 80)", "rng.integers(0, 61, 40)").replace("rng.permutation(80)", "rng.permutation(40)")
# also exclude the 470 set's dates (desk + his real US-hours entries; dates only)
cs = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read()
exec(cs.split("# ---- examples")[0].replace("AN = os.path.dirname(os.path.abspath(__file__))", "AN = AN"), G := {"__file__": os.path.join(AN, "x.py"), "AN": AN, "__name__": "x"})
exec(cs.split("# ---- examples")[1].split("S, F = [], []")[0], G)
EXTRA = set(G["E"].date)
top = top.replace("d not in used and di[d] >= 200]", "d not in used and d not in EXTRA and di[d] >= 200]"); assert "EXTRA" in top
exec(top)
assert not [d for d, _ in moments if d in EXTRA]


# frozen bot v3 + v3.1 gate flags, computed on the unified clean source (same candles)
V = {"__name__": "botv3", "__file__": os.path.join(AN, "bot_v3_1_wait_gate_v1.py")}
exec(open(os.path.join(AN, "bot_v3_1_wait_gate_v1.py"), encoding="utf8").read().split(chr(10) + 'if __name__ == "__main__":')[0], V)
FZ = json.load(open(os.path.join(AN, "FROZEN_2026-11-28_bot-v3.json"))); Xf, yf = np.array(FZ["train_X"]), np.array(FZ["train_y"])
mu, sd = Xf.mean(0), Xf.std(0) + 1e-9; Z = (Xf - mu) / sd; n = len(yf)
cw = np.sqrt((n / 3) / np.maximum(np.bincount(yf, minlength=3), 1)); sw = cw[yf] / cw[yf].mean(); Y = np.eye(3)[yf]; W = np.zeros((Z.shape[1], 3)); b = np.zeros(3)
for _ in range(500):
    L = Z @ W + b; L -= L.max(1, keepdims=True); P = np.exp(L); P /= P.sum(1, keepdims=True); g = (P - Y) * sw[:, None]; W -= 0.12 * (Z.T @ g / n + 1.5 * W); b -= 0.12 * g.mean(0)
PLAIN = {"solid1": ("last 1m candle is solid {up}", "last 1m candle is solid {dn}"), "solid5": ("last 5m candle is solid {up}", "last 5m candle is solid {dn}"),
         "star1": ("last 1m candle is a small star (indecision)", None), "short_dir": ("1m and 5m are pointing up", "1m and 5m are pointing down"),
         "long_dir": ("1h / 4h / daily are rising", "1h / 4h / daily are falling"), "long_pos": ("1h / 4h / daily sit high in their bands", "1h / 4h / daily sit low in their bands"),
         "rev_setup": ("reversal setup: short frames turning up against falling long frames", "reversal setup: short frames turning down against rising long frames"),
         "sup_d": ("price is far above your nearest support", "price is close to your nearest support"), "res_d": ("price is far below your nearest resistance", "price is close to your nearest resistance"),
         "sup_broken": ("a major low was just broken", None), "res_broken": ("a major high was just broken", None), "unclear": ("short frames are flat / unclear", None),
         "D_body": ("today's daily candle is up so far", "today's daily candle is down so far"), "D_tails": ("daily candle has a long lower tail", "daily candle has a long upper tail"),
         "4h_body": ("4h candle is up so far", "4h candle is down so far"), "4h_tails": ("4h candle has a long lower tail", "4h candle has a long upper tail"),
         "1h_body": ("1h candle is up so far", "1h candle is down so far"), "1h_tails": ("1h candle has a long lower tail", "1h candle has a long upper tail"),
         "nison15": ("bullish Nison pattern at your level (15m)", "bearish Nison pattern at your level (15m)"), "nison1h": ("bullish Nison pattern at your level (1h)", "bearish Nison pattern at your level (1h)"),
         "m1_band": ("1m is high in its band", "1m is low in its band"), "gap": ("today opened with a gap up", "today opened with a gap down")}
CL = ["buy", "hold", "sell"]


def reasons(x, call):
    z = (x - mu) / sd
    w = (W[:, 0] - W[:, 2]) if call != 1 else (W[:, 1] - 0.5 * (W[:, 0] + W[:, 2]))
    sgn = 1 if call == 0 else -1 if call == 2 else 1
    contrib = sgn * w * z; out = []
    for k in np.argsort(-contrib)[:6]:
        if contrib[k] <= 0 or len(out) == 3: break
        nm = V["NAMES"][k]; up, dn = PLAIN[nm]; txt = up if z[k] > 0 else dn
        if txt: out.append(txt.format(up="(up)", dn="(down)"))
    return out


exec(src.split("index, chunk, key = [], [], {}")[0].split("CACHE = {}")[1])            # day_bars, full_bars, cols (from the desk builder)
index, chunk, key = [], [], {}
for k, (d, t) in enumerate(moments):
    i = di[d]; p1 = days[i - 1]
    m1 = pd.concat([BY[p1].assign(date=p1), BY[d][BY[d].m < t].assign(date=d)], ignore_index=True)
    nxt = BY[d][(BY[d].m >= t) & (BY[d].m < t + 60)].assign(date=d)
    t15 = day_bars(d, 15); t15 = t15[t15.end <= t]; t60 = day_bars(d, 60); t60 = t60[t60.end <= t]
    x = np.nan_to_num(np.array(V["v3"](d, t), float)); xb5 = V["b5_of"](d, t)
    P = 0.5 * V["knnP"](Xf, yf, x[None, :], 5) + 0.5 * V["logP"](Xf, yf, x[None, :], 1.5, it=500); call = int(P.argmax())
    gate = V["gate"](x, call, xb5)[1] if call != 1 else []
    mid = f"b{k:03d}"
    chunk.append(dict(id=mid, dow=pd.Timestamp(d).day_name()[:3], t=t, m1=cols(m1, i), m15=cols(pd.concat([full_bars(15, d, 8), t15]), i),
                      m60=cols(pd.concat([full_bars(60, d, 30), t60]), i), h4=cols(full_bars(240, d, 60), i), dy=cols(full_bars(390, d, 200), i),
                      next=cols(nxt, i), bot=dict(call=CL[call], conf=round(float(P.max()), 2), why=reasons(x, call), wait=gate)))
    index.append(dict(id=mid, file=f"data/c{k // 10}.json", v1=0)); key[mid] = dict(date=d, t=t)
    if len(chunk) == 10 or k == len(moments) - 1:
        json.dump(chunk, open(os.path.join(OUT, f"c{k // 10}.json"), "w"), separators=(",", ":")); chunk = []
json.dump(index, open(os.path.join(OUT, "moments.json"), "w"), separators=(",", ":"))
json.dump(key, open(os.path.join(HERE, "botcheck_key_LOCAL_ONLY.json"), "w"), indent=0)
calls = [c["bot"]["call"] for f in sorted(glob.glob(os.path.join(OUT, "c*.json"))) for c in json.load(open(f))]
print(len(index), "moments; bot calls", pd.Series(calls).value_counts().to_dict(), "| years", pd.Series([d[:4] for d, _ in moments]).value_counts().sort_index().to_dict())
