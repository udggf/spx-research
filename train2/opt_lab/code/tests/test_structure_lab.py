"""Black-Scholes and the structure lab (owner, 3 November 2026): implied volatility and Greeks from the option
quotes, and the same signal traded many ways at the real quotes."""
import math
import sys
from datetime import datetime
from pathlib import Path

import pytest

import bench as bench_cli
from core import greeks
from core.clock import ET
from test_bench import BREAKOUT, DAYS, FLAT, ShortHours, record_nights, spec_file

ROOT = Path(__file__).resolve().parent.parent


def test_black_scholes_prices_and_greeks():
    call = greeks.price("C", 100, 100, 1.0, 0.2)
    assert call == pytest.approx(7.9656, abs=1e-4)  # the textbook value without interest
    assert greeks.price("P", 100, 100, 1.0, 0.2) == pytest.approx(call)  # put-call parity at the money
    g = greeks.greeks("C", 100, 100, 1.0, 0.2)
    pdf = math.exp(-0.005) / math.sqrt(2 * math.pi)
    assert g["delta"] == pytest.approx(0.5 * (1 + math.erf(0.1 / math.sqrt(2))))
    assert g["gamma"] == pytest.approx(pdf / 20) and g["vega"] == pytest.approx(pdf)
    assert greeks.greeks("P", 100, 100, 1.0, 0.2)["delta"] == pytest.approx(g["delta"] - 1)
    assert g["theta"] < 0


def test_implied_volatility_inverts_the_price():
    years = greeks.years_to(2 * 3600)  # two hours to the close
    for right, strike in (("C", 586.0), ("P", 584.0), ("C", 585.0)):
        premium = greeks.price(right, 585.2, strike, years, 0.18)
        assert greeks.implied_vol(right, 585.2, strike, years, premium) == pytest.approx(0.18, abs=1e-5)
    assert greeks.implied_vol("C", 585.0, 580.0, years, 4.9) is None  # below its intrinsic value: no volatility
    assert greeks.implied_vol("C", 585.0, 585.0, 0.0, 1.0) is None  # no time left


def test_the_lab_prices_every_structure_at_the_real_quotes(tmp_path, write_config, capsys):
    sys.path.insert(0, str(ROOT / "tools"))
    import structure_lab
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    spec = spec_file(tmp_path, cfg_path, data, [FLAT, BREAKOUT])
    bench_cli.main(["--spec", str(spec), "--split"], now=datetime(2026, 11, 10, tzinfo=ET), hours=ShortHours())
    capsys.readouterr()
    assert structure_lab.main(["--spec", str(spec), "--only", "nothing"], hours=ShortHours()) == 1
    # the test market climbs a cent a second, so the recorder's band leaves a bought strike within minutes: short holds
    monkeypatch_holds = structure_lab.HOLDS
    structure_lab.HOLDS = (2, 3)
    try:
        assert structure_lab.main(["--spec", str(spec), "--only", "breakout"], hours=ShortHours()) == 0
    finally:
        structure_lab.HOLDS = monkeypatch_holds
    out = capsys.readouterr().out
    assert "Structure lab: breakout, 2 signals priced on 2 development nights" in out
    assert "Hold 2 minutes:" in out and "single ATM" in out and "spread ATM +1" in out
    import re
    atm = re.search(r"single ATM\s+(\d+)\s+([+-][\d.]+)\s+(\d+)%", out)
    assert atm and int(atm.group(1)) == 2 and float(atm.group(2)) > 0  # SPY rose after each upside break: calls won
    assert re.search(r"single 2 OTM\s+2\s+[+-][\d.]+", out) and "return on risk" in out


def test_the_menu_of_structures():
    import importlib
    sys.path.insert(0, str(ROOT / "tools"))
    structure_lab = importlib.import_module("structure_lab")
    names = [n for n, _ in structure_lab.structures()]
    assert names[:5] == ["single 2 ITM", "single 1 ITM", "single ATM", "single 1 OTM", "single 2 OTM"]
    assert "spread 1 ITM +3" in names and len(names) == 5 + 9
