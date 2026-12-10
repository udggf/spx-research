"""M2 scorecard blend, forward snapshot (PREREG_2026-12-07_crypto-realask-variants-solxrp_v1.md, PASS). As crypto_newrule_mech_v1.py: the mechanical
chance of the head start (share of past standardised 15-minute moves that would not erase it) is the starting point; a depth-4 model and a depth-1
scorecard are fitted on top of it; the two are averaged in log-odds."""
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb

lg = lambda p: np.log(p / (1 - p))  # noqa: E731


def design(X: pd.DataFrame, zs: np.ndarray):
    """(z0, logit of the mechanical chance) from the inputs H60 and rv60."""
    z0 = (55 / 60) * X.H60 / (np.maximum(X.rv60, 0.5) * np.sqrt(14 + 1 / 3))
    return z0, lg(np.clip(1 - np.searchsorted(zs, -z0.values, side="right") / len(zs), 0.02, 0.98))


class M2:
    def __init__(self, d: Path, feats: list):
        self.J = json.load(open(d / "frozen_newrule_m2_fwd_v1.json")); assert self.J["feats"] == feats + ["z0"]; self.F = self.J["feats"]
        for k, f in self.J["files"].items(): assert hashlib.sha256(open(d / f, "rb").read()).hexdigest() == self.J["sha256"][k], f
        self.m1 = xgb.Booster(); self.m1.load_model(str(d / self.J["files"]["m1"])); self.sc = xgb.Booster(); self.sc.load_model(str(d / self.J["files"]["sc"]))
        self.zs = np.load(d / self.J["files"]["zs"])

    def p(self, X: pd.DataFrame) -> np.ndarray:
        z0, bm = design(X, self.zs); D = xgb.DMatrix(X.assign(z0=z0)[self.F], base_margin=bm)
        return 1 / (1 + np.exp(-(0.5 * lg(self.m1.predict(D)) + 0.5 * lg(self.sc.predict(D)))))
