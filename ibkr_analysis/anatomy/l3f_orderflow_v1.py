"""L3f options order flow: the 12 causal inputs of PREREG_STAGE3_L3F_orderflow_v1.md as an importable module (the same code as
stage3_L3F_fastgate_v1.py's flow_feats). A bucket stamped S (its START, verified 79% vs 60%) is used at decision row t
(minute 570 + t, decision time 571 + t) only once S + 5 <= decision time. Callers must pass a flow extract with NY dates <=
2023-12-31 unless the owner has opened a holdout.
"""
import numpy as np
import pandas as pd

FLOW_COLS = ["F_spy_nf_15m", "F_spy_nf_60m", "F_spy_nf_sess", "F_spy_np_15m", "F_spy_np_60m", "F_spy_np_sess", "F_spy_pc_sess",
             "F_spy_act_15m", "F_qqq_np_15m", "F_qqq_np_sess", "F_iwm_np_15m", "F_iwm_np_sess"]
DIRECTIONAL = [c for c in FLOW_COLS if c != "F_spy_act_15m"]


class FlowState:
    def __init__(self, flow_path, max_date: str = "2023-12-31"):
        """flow_path: a parquet path, or an already-loaded extract (DataFrame with symbol, date, mod and the flow columns)."""
        FL = flow_path.copy() if isinstance(flow_path, pd.DataFrame) else pd.read_parquet(flow_path)
        if FL.date.max() > max_date:
            raise ValueError(f"SEAL: flow extract reaches {FL.date.max()} > {max_date}")
        FL = FL[(FL["mod"] >= 570) & (FL["mod"] <= 970) & ((FL["mod"] - 570) % 5 == 0)].copy()
        FL["k"] = ((FL["mod"] - 570) // 5).astype(int)
        FL["nf_num"] = (FL.call_ask_volume - FL.call_bid_volume) - (FL.put_ask_volume - FL.put_bid_volume)
        FL["nf_den"] = FL.call_volume + FL.put_volume
        FL["np_num"] = (FL.call_ask_premium - FL.call_bid_premium) - (FL.put_ask_premium - FL.put_bid_premium)
        FL["np_den"] = FL.call_premium + FL.put_premium
        self.days = sorted(FL.date.unique()); self.fdi = {d: i for i, d in enumerate(self.days)}
        self.cs = {}
        for sym in ("SPY", "QQQ", "IWM"):
            g = FL[FL.symbol == sym]
            have = np.zeros(len(self.days), bool); have[[self.fdi[d] for d in g.date.unique()]] = True
            for q in ("nf_num", "nf_den", "np_num", "np_den", "put_volume", "call_volume"):
                M = np.zeros((len(self.days), 81))
                M[g.date.map(self.fdi).values, g.k.values] = g[q].fillna(0.0).values
                C = np.concatenate([np.zeros((len(self.days), 1)), np.cumsum(M, axis=1)], axis=1)
                C[~have] = np.nan
                self.cs[(sym, q)] = C
        tot = self.cs[("SPY", "nf_den")]
        self.v3 = np.full_like(tot, np.nan)
        for n in range(82):
            self.v3[:, n] = tot[:, n] - tot[:, max(n - 3, 0)]
        self.med3 = np.full_like(self.v3, np.nan)
        for n in range(82):
            rows = np.where(np.isfinite(self.v3[:, n]))[0]
            self.med3[rows, n] = pd.Series(self.v3[rows, n]).shift(1).rolling(20, min_periods=20).median().values

    def feats(self, dates, t_rows) -> np.ndarray:
        """Raw inputs (n x 12, FLOW_COLS order) at decision rows t = minute - 570."""
        di = np.array([self.fdi.get(d, -1) for d in dates]); ok_d = di >= 0; di_s = np.where(ok_d, di, 0)
        n = np.clip((np.asarray(t_rows) + 1) // 5, 0, 81)

        def wsum(sym, q, w):
            C = self.cs[(sym, q)]
            lo = np.zeros_like(n) if w is None else np.maximum(n - w, 0)
            return np.where(ok_d, C[di_s, n] - C[di_s, lo], np.nan)

        def ratio(sym, kind, w):
            num, den = wsum(sym, kind + "_num", w), wsum(sym, kind + "_den", w)
            return np.where(np.isfinite(den), np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0), np.nan)

        out = {"F_spy_nf_15m": ratio("SPY", "nf", 3), "F_spy_nf_60m": ratio("SPY", "nf", 12), "F_spy_nf_sess": ratio("SPY", "nf", None),
               "F_spy_np_15m": ratio("SPY", "np", 3), "F_spy_np_60m": ratio("SPY", "np", 12), "F_spy_np_sess": ratio("SPY", "np", None),
               "F_spy_pc_sess": np.log((wsum("SPY", "put_volume", None) + 1.0) / (wsum("SPY", "call_volume", None) + 1.0)),
               "F_qqq_np_15m": ratio("QQQ", "np", 3), "F_qqq_np_sess": ratio("QQQ", "np", None),
               "F_iwm_np_15m": ratio("IWM", "np", 3), "F_iwm_np_sess": ratio("IWM", "np", None)}
        v3, m3 = self.v3[di_s, n], self.med3[di_s, n]
        out["F_spy_act_15m"] = np.where(ok_d & np.isfinite(m3) & (m3 > 0), v3 / np.where(m3 > 0, m3, 1.0), np.nan)
        return np.column_stack([out[c] for c in FLOW_COLS])
