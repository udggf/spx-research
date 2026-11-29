"""
Audit Script 06: Deep checks on Q7 (sweep3/4 & preds34_snapshot.tgz & ev/gx),
Q10 (hf_calibrate.log wording vs actual log), and Q12 (dividend days, regulatory fees,
margin/assignment on 112 headline trades, execution latency/price impact).
STRICT LOCKED DATA RULE: Never load any row >= 2024-01-01 from any HF derived file.
"""
import io
import json
import pathlib
import tarfile
import numpy as np
import pandas as pd

MLD = pathlib.Path(r"D:\0dte\two_tier\ml")
HFG = pathlib.Path(r"D:\0dte\market_data\hf_gemini")


def main():
    # 1. Inventory all files under D:\0dte\two_tier\ml recursively (only paths & sizes)
    print("=== 1. ALL PREDS / EV / GX / PREVIEW OUTPUTS ===")
    for sub in ["ev", "gx", "preview_out", "server_out"]:
        p = MLD / sub
        if p.exists():
            all_f = list(p.rglob("*"))
            files = [x for x in all_f if x.is_file()]
            print(f"  {sub}/: {len(files)} files | sample={[x.relative_to(MLD).as_posix() for x in files[:6]]}")

    # Inspect preds34_snapshot.tgz targets, fs, models, windows, folds, and check for preds4!
    tgz34 = MLD / "preds34_snapshot.tgz"
    with tarfile.open(tgz34, "r:gz") as tf:
        names = tf.getnames()
        js = [n for n in names if n.endswith(".json")]
        dirs = sorted({str(pathlib.PurePosixPath(n).parent) for n in js})
        print("preds34_snapshot.tgz dirs:", dirs)
        metas34 = [json.loads(tf.extractfile(n).read().decode()) for n in js]
        m34 = pd.DataFrame(metas34)
        print("preds34 kinds:", m34["kind"].value_counts().to_dict())
        print("preds34 fs:", m34["fs"].value_counts().to_dict())
        print("preds34 models:", m34["model"].value_counts().to_dict())
        print("preds34 windows:", m34["window"].value_counts().to_dict())
        print("preds34 folds:", m34["fold"].value_counts().to_dict())
        # Check fold boundaries of first kind in preds34
        k0 = m34["kind"].iloc[0]
        print("Sample fold train/test counts in preds34:", m34[(m34["kind"] == k0) & (m34["fs"] == "all") & (m34["model"] == "m2") & (m34["window"] == "exp")][["fold", "train_rows", "test_rows", "rho"]].to_string())

    # Check if sweep3 or sweep4 scored results exist anywhere in ml/
    other_txts = list(MLD.glob("*.txt")) + list(MLD.glob("*.csv")) + list(MLD.glob("*.log"))
    print("\nText/CSV/Log files in ml/:", [x.name for x in sorted(other_txts)])

    # Check scored_batch1_trades vs headline 112 trades against ex-dividend days & FOMC days & cost distribution
    sb_tr = pd.read_parquet(MLD / "scored_batch1_trades.parquet")
    hl = sb_tr[(sb_tr["kind"] == "side45") & (sb_tr["fs"] == "all") & (sb_tr["model"] == "m2") &
               (sb_tr["window"] == "exp") & (sb_tr["rule"] == "BUY") & (sb_tr["q"] == 0.02)].copy()
    ml = pd.read_parquet(MLD / "ml_2018_2023.parquet", columns=["night", "T", "right", "spot", "strike", "c_in", "cost", "x45", "mv45", "ror45"])
    all_p = pd.concat([pd.read_parquet(MLD / "server_out" / "preds" / f"side45__all__m2__exp__{i}.parquet").assign(fold=i) for i in range(5)], ignore_index=True)
    # Match exact 112 trades using score_preds logic
    qual = []
    for i in range(5):
        thr = float(json.loads((MLD / "server_out" / "preds" / f"side45__all__m2__exp__{i}.json").read_text())["cal_q"]["0.98"])
        qual.append(all_p[(all_p["fold"] == i) & (all_p["score"] >= thr)])
    qdf = pd.concat(qual).merge(ml, on=["night", "T", "right"], how="left")
    qdf["buy45"] = qdf["ror45"] / 100.0 * qdf["cost"]
    tr112 = qdf[qdf["buy45"].notna()].sort_values(["night", "T", "score"], ascending=[True, True, False]).groupby("night", as_index=False).first()

    print("\n=== 2. HEADLINE 112 TRADES PRACTICAL FRICTIONS (Q12) ===")
    print(f"Entry option c_in ($): min={tr112['c_in'].min():.2f}, median={tr112['c_in'].median():.2f}, max={tr112['c_in'].max():.2f}")
    print(f"Contract cost ($): min={tr112['cost'].min():.2f}, median={tr112['cost'].median():.2f}, mean={tr112['cost'].mean():.2f}, max={tr112['cost'].max():.2f}")
    print("Entry time T distribution (top 8):\n", tr112["T"].value_counts().head(8).to_string())
    print("Trades at T==605 (10:05 ET):", (tr112["T"] == 605).sum(), "| <=630 (first 30m):", (tr112["T"] <= 630).sum())

    # Check SPY ex-dividend & events overlap
    div_path = HFG / "batch3" / "spy_dividends.csv"
    if div_path.exists():
        div = pd.read_csv(div_path)
        print("spy_dividends cols:", list(div.columns))
        dcol = [c for c in div.columns if "date" in c.lower() or "ex" in c.lower()][0]
        div_dates = set(div[dcol].astype(str).str[:10])
        ex_hits = tr112[tr112["night"].isin(div_dates)]
        print(f"Headline trades on SPY ex-dividend date: {len(ex_hits)} ({ex_hits['night'].tolist()})")

    ev = pd.read_csv(HFG / "us_events_2018_2024.csv")
    ev = ev[ev["date"] < "2024-01-01"]
    tr_ev = tr112.merge(ev, left_on="night", right_on="date", how="inner")
    print(f"Headline trades on major macro event days: {len(tr_ev)} | by event={tr_ev['event'].value_counts().to_dict()}")
    print("FOMC-day headline trades:\n", tr_ev[tr_ev["event"].isin(["FOMC_RATE", "FOMC_MINUTES"])][["night", "T", "right", "event", "buy45"]].to_string())


if __name__ == "__main__":
    main()
