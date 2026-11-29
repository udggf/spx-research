"""Exit simulator stage 2 (server): per-entry result and exit day for a SHORTLIST of exit policies (regions from stage 1, not single
winners), saved so the laptop can combine them with the model's top picks under one-position-at-a-time. 2018-2023 only; 2024 locked."""
from pathlib import Path

HERE = Path(__file__).parent
exec(open(HERE / "exit_sim.py", encoding="utf-8").read().split("rows = []")[0])      # same matrices as stage 1

SHORT = {"hold": (None, None, None, "hold to expiry", "none"),
         "spy05": (None, None, None, "hold to expiry", "SPY 0.5% against entry"),
         "stop50": (None, 0.5, None, "hold to expiry", "none"),
         "stop50_spy05": (None, 0.5, None, "hold to expiry", "SPY 0.5% against entry"),
         "trail30": (None, None, 0.3, "hold to expiry", "none"),
         "trail30_2d": (None, None, 0.3, "out after 2 days", "none"),
         "tp200_trail30_spy05": (2.0, None, 0.3, "hold to expiry", "SPY 0.5% against entry"),
         "nextclose": (None, None, None, "out at next day's close", "none"),
         "daybefore": (None, None, None, "out at 15:45 the day before expiry", "none"),
         "ylow": (None, None, None, "hold to expiry", "yesterday's low/high broken"),
         "tp100_stop50": (1.0, 0.5, None, "hold to expiry", "none"),
         "ema": (None, None, None, "hold to expiry", "15-min close beyond 20-bar average")}
out = W[["night", "T", "expiry", "right", "itm"]].copy(); i0s = np.array([di[d] for d in W.night]); darr = np.array(days)
for nm, (tp, sl, tr, tm, tc) in SHORT.items():
    trig = np.zeros((N, L), bool)
    if tp is not None:
        trig |= R >= tp
    if sl is not None:
        trig |= R <= -sl
    if tr is not None:
        trig |= (peak >= fill * 1.2) & (Of <= peak * (1 - tr))
    if TIME[tm] is not None:
        trig |= TIME[tm]
    if TECH[tc] is not None:
        trig |= TECH[tc]
    trig &= valid & (steps >= 1)
    has = trig.any(axis=1); ix = np.where(has, trig.argmax(axis=1), last); early = has & (ix < last)
    usd = np.where(early, (np.maximum(0, Of[np.arange(N), ix] - SLIP) * 100 - FEE) - (fill[:, 0] * 100 + FEE), usd_exp)
    out[f"usd_{nm}"] = usd.astype("float32"); out[f"free_{nm}"] = darr[i0s + DAYK[np.arange(N), ix]]
    print(nm, round(float(usd[right == "C"].mean()), 2), round(float(usd[right == "P"].mean()), 2), flush=True)
out.to_parquet(HERE / "exit_sim_stage2.parquet", index=False); print("saved", len(out), flush=True)
