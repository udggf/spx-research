"""
core/synoptic_regime.py
Boundary-Layer Synoptic Frontal Regime Calibration.
Computes dynamic pre-frontal compressional mean shift and phase-timing variance.
"""

from dataclasses import dataclass
from typing import Tuple
import numpy as np


@dataclass
class SynopticRegimeInputs:
    mu_mos: float            # Raw XGBoost MOS temperature forecast
    sigma_mos: float         # Base calibrated standard deviation
    mae_mos: float           # Out-of-sample station MAE at current lead time
    ens_std: float           # Multi-model (HRRR, GFS, ECMWF) ensemble spread
    d_front_km: float        # Upstream distance to cold front (km; <=0 if passed, >300 if none)
    grad_p_hpa_100km: float  # Upstream pressure gradient (hPa per 100 km)
    v850_kt: float           # 850 hPa wind speed (knots)
    theta850_deg: float      # 850 hPa wind direction (degrees, e.g., 225 for SW)
    theta_opt_deg: float     # Station optimal downslope/warm-advection azimuth
    vsfc_kt: float           # Surface 10m wind speed (knots)
    dt_fropa_hr: float       # Forecast frontal passage time minus peak solar heating (hours)
    v_front_kmh: float       # Frontal propagation speed (km/h)
    grad_t_front: float      # Cross-frontal temperature gradient (deg per km)
    sigma_tfropa_hr: float   # Historical frontal timing RMSE (hours)


def calibrate_synoptic_regime(
    syn: SynopticRegimeInputs,
    beta_comp: float = 3.0,
    is_celsius: bool = False
) -> Tuple[float, float]:
    """
    Computes dynamic pre-frontal compressional mean shift and phase-timing variance.
    """
    scale_unit = 5.0 / 9.0 if is_celsius else 1.0

    # 1. Frontal proximity kernel K(D_front) active for 0 < D_front <= 300 km
    if 0.0 < syn.d_front_km <= 300.0:
        k_front = float(np.exp(-0.5 * ((syn.d_front_km - 110.0) / 95.0) ** 2))
    else:
        k_front = 0.0

    # 2. Upstream isobaric packing factor
    packing_factor = float(max(0.0, syn.grad_p_hpa_100km / 2.5) ** 0.85)

    # 3. 850 hPa directional momentum projection
    angle_rad = np.deg2rad(syn.theta850_deg - syn.theta_opt_deg)
    v850_proj = syn.v850_kt * np.cos(angle_rad)
    llj_factor = float(max(0.0, (v850_proj - 20.0) / 15.0))

    # 4. Surface turbulent mixing gate (activates sharply above 14-15 kt)
    sfc_gate = float(1.0 / (1.0 + np.exp(-(syn.vsfc_kt - 14.0) / 2.5)))

    # 5. Diurnal frontal timing alignment S(dt_fropa)
    sigmoid_early = float(1.0 / (1.0 + np.exp(-1.5 * (syn.dt_fropa_hr + 1.5))))
    decay_late = float(np.exp(-0.5 * (max(0.0, syn.dt_fropa_hr - 1.5) / 4.0) ** 2))
    diurnal_factor = sigmoid_early * decay_late

    delta_mu_front = (
        beta_comp * scale_unit * k_front * packing_factor
        * llj_factor * sfc_gate * diurnal_factor
    )
    mu_adj = syn.mu_mos + delta_mu_front

    # Dynamic variance calibration (NGR + compression + frontal timing error)
    g_phase = float(np.exp(-0.5 * (syn.dt_fropa_hr / 3.0) ** 2)) if syn.d_front_km <= 300.0 else 0.0
    timing_std = syn.v_front_kmh * syn.grad_t_front * syn.sigma_tfropa_hr

    var_adj = (
        syn.sigma_mos ** 2
        + 0.25 * (syn.ens_std ** 2)
        + 0.18 * (delta_mu_front ** 2)
        + 0.35 * g_phase * (timing_std ** 2)
    )
    return float(mu_adj), float(np.sqrt(var_adj))
