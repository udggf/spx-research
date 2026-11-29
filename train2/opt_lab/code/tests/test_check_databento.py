"""The download checker (tools/check_databento.py), on files written by Databento's own encoder."""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_databento  # noqa: E402

FIXTURES = ROOT / "tests" / "data" / "databento"
SOURCES = {"definitions": ("opra-pillar", "definition"), "options": ("opra-pillar", "cbbo-1m"),
           "spy": ("equs-mini", "bbo-1s")}


def download(tmp_path, days=("20261029", "20261030"), skip=()):
    """Folders as a Databento download unzips: one file a day, plus its .json files."""
    folders = []
    for name, (dataset, schema) in SOURCES.items():
        folder = tmp_path / name
        folder.mkdir()
        for day in days:
            if (name, day) not in skip:
                shutil.copy(FIXTURES / f"{dataset}-20261030.{schema}.csv", folder / f"{dataset}-{day}.{schema}.csv")
        for extra in ("metadata.json", "manifest.json", "symbology.json"):
            (folder / extra).write_text("{}")
        folders.append(str(folder))
    return folders


def test_a_complete_download_is_ready(tmp_path, capsys):
    assert check_databento.main(download(tmp_path)) == 0
    out = capsys.readouterr().out
    assert "cbbo-1m: 2 days, 2026-10-29 to 2026-10-30" in out and "trading days missing: none" in out
    assert "other files, left alone: manifest.json, metadata.json, symbology.json" in out
    assert "columns: all the importer reads, in every file; first row's symbol: SPY   261030C00754000" in out
    assert "first row's symbol: SPY\n" in out
    assert "READY TO IMPORT: 2 days, 2026-10-29 to 2026-10-30, with definitions and SPY for each" in out
    # the values, read as the importer reads them: OPRA gives the expiry date only
    assert "18 SPY option definitions, read as the importer reads them:" in out
    assert "multiplier: given: 100 (18)" in out and "tick size: given: 0.01 (18)" in out
    assert "last trading time: not given; missing for 18: pass --last-trade 16:00" in out
    assert out.strip().endswith("pass these to the importer: --last-trade 16:00")


def test_definitions_without_a_multiplier_or_tick_name_every_flag(tmp_path, capsys):
    """As the owner's real OPRA files (31 October): no contract_multiplier, no unit_of_measure_qty."""
    folders = download(tmp_path)
    for path in Path(folders[0]).glob("*.csv"):
        lines = path.read_text().splitlines()
        head = lines[0].split(",")
        blank = {head.index("unit_of_measure_qty"), head.index("min_price_increment")}
        path.write_text("\n".join([lines[0]] + [",".join("" if n in blank else v for n, v in enumerate(line.split(",")))
                                                for line in lines[1:]]) + "\n")
    assert check_databento.main(folders) == 0
    out = capsys.readouterr().out
    assert "multiplier: not given; missing for 18: pass --multiplier 100" in out
    assert out.strip().endswith("pass these to the importer: --multiplier 100 --last-trade 16:00 --tick 0.01")


def test_a_missing_day_is_named(tmp_path, capsys):
    folders = download(tmp_path, days=("20261028", "20261029", "20261030"), skip={("spy", "20261029")})
    assert check_databento.main(folders) == 1
    out = capsys.readouterr().out
    assert "spy: 1 trading days missing" in out
    assert "1 days of option quotes have no spy: 2026-10-29" in out


def test_a_weekend_file_is_harmless_and_a_missing_folder_is_said(tmp_path, capsys):
    folders = download(tmp_path, days=("20261030", "20261031"))
    assert check_databento.main(folders[1:]) == 1  # no definitions folder given
    out = capsys.readouterr().out
    assert "files on days the exchange was closed: 2026-10-31 (left as they are; harmless)" in out
    assert "no definitions folder given" in out


def test_wrong_columns_are_caught_before_importing(tmp_path, capsys):
    folders = download(tmp_path)
    bad = Path(folders[1]) / "opra-pillar-20261030.cbbo-1m.csv"
    bad.write_text("ts_event,instrument_id,price\n1,2,3\n")
    assert check_databento.main(folders) == 1
    out = capsys.readouterr().out
    assert ("opra-pillar-20261030.cbbo-1m.csv has no column ask_px_00, ask_sz_00, bid_px_00, bid_sz_00, ts_recv;"
            " download with Encoding: CSV") in out
