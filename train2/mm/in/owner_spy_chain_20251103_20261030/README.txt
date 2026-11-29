OWNER SPY OPTION CHAIN, 3 Nov 2025 - 30 Oct 2026 (250 trading days). Copied from the owner laptop on 25 Nov 2026.

Source: the owner own Databento batch downloads of 31 Oct 2026 (jobs OPRA-20261031-5KY647MHPR, OPRA-20261031-EXAXHCT9GN,
EQUS-20261031-MCKEW88XYL), kept on the laptop in D:\0dte\databento. The raw csv.zst option files stay there (24 GB; they
do not fit here).

options/YYYY-MM-DD.parquet   OPRA.PILLAR cbbo-1m, parent SPY.OPT: EVERY strike and expiry, calls and puts, one row a contract
                             a minute. Every row and all 16 columns of the raw file, sorted by contract (symbol) then ts_recv,
                             zstd. ts_recv is the minute stamp (UTC); a row stamped T is the best bid / ask at T:00;
                             ts_event / price / size are the last trade. About 4-5 million rows a day.
manifest.csv                 one line a day: rows, contracts, first and last stamp, bytes, sha256 of the parquet.
raw/spy, raw/20251101/spy    SPY stock quotes every second (EQUS.MINI bbo-1s), raw csv.zst, same days.
raw/definitions, raw/20251101/definitions   the contract lists of each day, raw csv.zst.
raw/*/metadata.json          the download requests as Databento recorded them.

CAUTION
- These days are AFTER 2023. Scripts sealed at 2023-12-31 must not read this folder.
- Not a fresh sample: the old 0DTE bot was tested on these quotes (laptop databases databento.db, -1dte, -2dte), and SPY
  minute prices for Nov 2025 - Jul 2026 were opened on 24 Nov 2026 for playbooks B and E. Say so in any test plan.
- Nothing was read for a test when this copy was made (scripts spy_chain_to_train_v1.py, spy_chain_to_train_upload_v1.sh
  in D:\0dte\ibkr_analysis\anatomy).

COPY CHECKED 25 Nov 2026 19:15 AEST: 250 files, 1,253,907,187 rows, 6.5 GB; every file matches the sha256 and the row count
in manifest.csv. Stamps run from before the open (about 07:30-08:00 New York) to 16:16 New York.
30 Oct 2026 is NOT a full day: its file ends at 09:26 New York (before the open). Usable full days: 249 (3 Nov 2025 - 29 Oct 2026).
