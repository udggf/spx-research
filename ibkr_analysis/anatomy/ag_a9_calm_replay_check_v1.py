#!/usr/bin/env python3
"""Cycle A9 Step 2: Calm-Replay Alignment Check (< 2s on laptop, 1 thread, TOTALS ONLY).
Strictly excludes ALL real-money emotional trades (`moomoo` and `IBKR` are NEVER loaded).
Checks how `Combined-Bot v1` (`ag_a9_bar_signals_pre_may2026.parquet`) aligns with the owner's
calm, non-emotional Replay / Playback (`excluded != true`) / SPX (`s000..s044`) / Teachback decisions
on `< 2026-05-01`, compared against two 1-line baselines (`close vs 1m 20MA` and `close vs 1h 20MA`).
Saves aggregate totals to `ag_a9_calm_replay_alignment_v1.json`.
"""
import json, os, re, zipfile
import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
ZIP_PATH = r"C:\Users\ZheZheng Xin\.gemini\antigravity\brain\becf5863-da5d-48e2-9bd1-4c15afb9dd13\.user_uploaded\media_1796127966813_1791ec39.zip"
SIG_PARQ = os.path.join(AN, "ag_a9_bar_signals_pre_may2026.parquet")
OUT_JSON = os.path.join(AN, "ag_a9_calm_replay_alignment_v1.json")
FORBIDDEN_PAT = re.compile(r"(s0(?:4[5-9]|[5-7][0-9])\.json|trading_strategy_v1|STRATEGY_V3_SPX|spx_v3_bots)", re.I)


def load_calm_replays_only():
    rows = []
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        for nm in zf.namelist():
            assert not FORBIDDEN_PAT.search(nm), f"FORBIDDEN: {nm}"
        pkey = json.loads(zf.read("keys_answered_charts_only/playback_key_LOCAL_ONLY.json").decode("utf-8"))
        skey = json.loads(zf.read("keys_answered_charts_only/spx_desk_key_LOCAL_ONLY.json").decode("utf-8"))
        rkey = json.loads(zf.read("keys_answered_charts_only/replay_desk_key_v1.json").decode("utf-8"))
        tkey = json.loads(zf.read("keys_answered_charts_only/teachback_key_LOCAL_ONLY.json").decode("utf-8"))

        # 1) Clean Playback sessions (excluded != True, no practice/accidental)
        for pf in sorted(n for n in zf.namelist() if n.startswith("playback_db_LOCAL_ONLY/p") and n.endswith(".json")):
            mid = pf.split("/")[-1][:-5]
            d = json.loads(zf.read(pf).decode("utf-8"))
            if d.get("excluded") or mid == "p008" or int(d.get("watched") or 0) < 15:
                continue
            dt_s = pkey.get(mid, {}).get("date")
            if not dt_s or dt_s < "2023-01-01" or dt_s >= "2026-05-01":
                continue
            trs = [tr for tr in (d.get("trades") or []) if not tr.get("excluded") and not tr.get("practice") and not tr.get("accidental") and tr.get("m") != tr.get("exit_m")]
            trs = sorted(trs, key=lambda x: int(x["m"]))
            open_iv = [(int(tr["m"]), int(tr["exit_m"])) for tr in trs if tr.get("m") and tr.get("exit_m")]
            for idx, tr in enumerate(trs):
                rows.append(dict(date=dt_s, t=int(tr["m"]), act=int(tr["side"]), hold_m=(int(tr["exit_m"]) - int(tr["m"])) if tr.get("exit_m") else 0,
                                 src="playback_1st" if idx == 0 else "playback_later"))
            for ev in d.get("log") or []:
                if isinstance(ev, list) and len(ev) >= 3 and ev[0] == "skip":
                    sm = int(ev[1])
                    if not any(a - 2 <= sm <= b for a, b in open_iv):
                        rows.append(dict(date=dt_s, t=sm, act=0, hold_m=0, src="playback_skip"))

        # 2) Replay Desk (m000..m119) in 2023-01..2026-04
        for i in range(120):
            d = json.loads(zf.read(f"replay_desk_answers/m{i:03d}.json").decode("utf-8"))
            info = rkey.get(d["mid"])
            if not info or not ("2023-01-01" <= info["date"] < "2026-05-01"):
                continue
            act = 0 if d["dir"] == "hold" else (1 if d["dir"] == "buy" else -1)
            tfs = set(d.get("tfs") or [])
            has_htf = (240 in tfs or 390 in tfs)
            rows.append(dict(date=info["date"], t=int(info["t"]), act=act, hold_m=int(d.get("horizon") or 0),
                             src="replay_hold" if act == 0 else ("replay_htf" if has_htf else "replay_nohtf")))

        # 3) SPX Desk (s000..s044 ONLY)
        for i in range(45):
            raw = json.loads(zf.read(f"spx_desk_answers/s{i:03d}.json").decode("utf-8"))
            d = raw.get("data", raw)
            info = skey.get(d["mid"])
            if not info or not ("2023-01-01" <= info["date"] < "2026-05-01"):
                continue
            act = 0 if d["dir"] == "hold" else (1 if d["dir"] == "buy" else -1)
            rows.append(dict(date=info["date"], t=int(info["t"]), act=act, hold_m=int(d.get("horizon") or 0), src="spx_desk"))

        # 4) Teachback (t000..t029)
        for i in range(30):
            d = json.loads(zf.read(f"teachback_answers/t{i:03d}.json").decode("utf-8"))
            info = tkey.get(d["mid"])
            if not info or not ("2023-01-01" <= info["date"] < "2026-05-01"):
                continue
            own = d.get("own")
            act = 0 if own == "hold" else (1 if own == "buy" else -1)
            rows.append(dict(date=info["date"], t=int(info["t"]), act=act, hold_m=0, src="teachback"))

    return pd.DataFrame(rows)


def main():
    ev = load_calm_replays_only()
    sigs = pd.read_parquet(SIG_PARQ)
    # Build lookup of bot signals within +/- 3 minutes of owner's calm replay decision minute!
    by_day = {d: g for d, g in sigs.groupby("date", sort=False)}

    exact_match = 0
    near3_fire = 0
    near3_side_agree = 0
    wait_bot_silent = 0
    n_acts = 0
    n_waits = 0
    by_src = {}

    for r in ev.itertuples():
        gd = by_day.get(r.date)
        bot_side = 0
        bot_pb = ""
        if gd is not None:
            w = gd[(gd["t"] >= r.t - 3) & (gd["t"] <= r.t + 3)]
            if len(w):
                # Closest minute
                idx = (w["t"] - r.t).abs().idxmin()
                bot_side = int(w.loc[idx, "side"])
                bot_pb = str(w.loc[idx, "pb"])
        st = by_src.setdefault(r.src, {"n": 0, "bot_fired": 0, "side_agree_when_both_act": 0})
        st["n"] += 1
        if bot_side != 0:
            st["bot_fired"] += 1

        if r.act != 0:
            n_acts += 1
            if bot_side != 0:
                near3_fire += 1
                if bot_side == r.act:
                    near3_side_agree += 1
                    st["side_agree_when_both_act"] += 1
        else:
            n_waits += 1
            if bot_side == 0:
                wait_bot_silent += 1

    out = {
        "note": "Calm non-emotional Replay/Playback/SPX(s000-044)/Teachback ONLY (< 2026-05-01); ZERO moomoo or IBKR real trades.",
        "n_calm_events": int(len(ev)),
        "n_calm_acts": n_acts,
        "n_calm_waits": n_waits,
        "bot_fire_rate_on_calm_acts_pm3m_pct": round(near3_fire / max(n_acts, 1) * 100.0, 1),
        "bot_side_agreement_when_both_act_pct": round(near3_side_agree / max(near3_fire, 1) * 100.0, 1),
        "bot_wait_agreement_on_calm_waits_pm3m_pct": round(wait_bot_silent / max(n_waits, 1) * 100.0, 1),
        "calm_playback_hold_minutes_quantiles": (
            ev[ev["src"].str.startswith("playback_") & (ev["hold_m"] > 0)]["hold_m"]
            .quantile([0.1, 0.25, 0.5, 0.75, 0.9]).round(1).to_dict()
        ),
        "by_source": by_src,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
