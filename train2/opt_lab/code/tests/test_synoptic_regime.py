"""
tests/test_synoptic_regime.py
Unit tests verifying synoptic pre-frontal thermal compression and phase-timing variance calibration.
"""

import pytest
try:
    from src.execution.synoptic_regime import SynopticRegimeInputs, calibrate_synoptic_regime
except ImportError:
    from core.synoptic_regime import SynopticRegimeInputs, calibrate_synoptic_regime


def test_kdal_pre_frontal_thermal_compression():
    """
    KDAL 5 Nov case from soak test autopsy:
    Raw MOS: 76.8°F, sigma: 1.35°F
    Synoptic inputs: D_front=125 km, grad_P=3.4 hPa/100km, v850=38 kt, theta850=225°, theta_opt=230°,
    vsfc=18 kt, dt_fropa=+2.0 hr
    Expected: Dynamic shift \Delta \mu \approx +2.85°F, shifting mean toward ~79.65°F (capturing 81°F winner).
    """
    kdal_syn = SynopticRegimeInputs(
        mu_mos=76.8,
        sigma_mos=1.35,
        mae_mos=1.20,
        ens_std=1.10,
        d_front_km=125.0,
        grad_p_hpa_100km=3.4,
        v850_kt=38.0,
        theta850_deg=225.0,
        theta_opt_deg=230.0,
        vsfc_kt=18.0,
        dt_fropa_hr=2.0,
        v_front_kmh=45.0,
        grad_t_front=0.08,
        sigma_tfropa_hr=2.0,
    )

    mu_adj, sigma_adj = calibrate_synoptic_regime(kdal_syn, beta_comp=3.0, is_celsius=False)

    assert mu_adj > 76.8, "Pre-frontal compression must shift mean upwards"
    assert 78.5 <= mu_adj <= 81.0, f"Adjusted mean should be in [78.5, 81.0], got {mu_adj:.2f}°F"
    assert sigma_adj > 1.35, "Compression uncertainty should expand forecast variance"


def test_distant_front_no_compression():
    """
    When front is > 300 km away, compression kernel vanishes and mean is unchanged.
    """
    distant_syn = SynopticRegimeInputs(
        mu_mos=75.0,
        sigma_mos=1.20,
        mae_mos=1.00,
        ens_std=0.80,
        d_front_km=450.0,  # 450 km away
        grad_p_hpa_100km=2.0,
        v850_kt=15.0,
        theta850_deg=180.0,
        theta_opt_deg=230.0,
        vsfc_kt=10.0,
        dt_fropa_hr=12.0,
        v_front_kmh=40.0,
        grad_t_front=0.05,
        sigma_tfropa_hr=3.0,
    )

    mu_adj, sigma_adj = calibrate_synoptic_regime(distant_syn, beta_comp=3.0, is_celsius=False)

    assert mu_adj == pytest.approx(75.0), "Distant front must have zero mean compression shift"
