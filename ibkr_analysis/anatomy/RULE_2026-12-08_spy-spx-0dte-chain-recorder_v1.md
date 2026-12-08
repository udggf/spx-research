# Rule: nightly record of the SPY and SPX same-day option chains (v1), written 16:30 AEST 8 Dec 2026 before the first pull

Owner, 8 Dec 2026: asked whether SPY / SPX option data is being recorded, said "Yes" to a recorder (relayed by the setup-1 session), then to my cost note: "Approved 40dollar for databento as long as you need valid for whole day today".
My reading, stated so he can correct it: the recorder I proposed (about 1 cent a night, cap US$5 for its first year) is approved inside that US$40; anything else bought from Databento under the US$40 is for today only.

- What: Databento OPRA, 1-minute consolidated quotes (cbbo-1m), contracts expiring the same day, 09:30-16:15 New York, calls and puts.
- Strikes: SPY every $1 from 10 below the day's low to 10 above its high (stored SPY minute bars); SPX (root SPXW) every 5 points over the same range x 10.03, widened 125 points each side.
- Days: New York sessions from 3 Dec 2026 on (new days; nothing kept back is pulled). One file per day and root in `~/mm/in/chain_0dte_rec/`, written once, never overwritten; a sha256 line per file in `hashes.log`.
- Money: free cost check before every request; a request above US$0.05 is not sent; at most US$0.10 a run; US$5.00 for the recorder's life; own ledger `spend.json`. The friend2 key is loaded by the existing helper and never printed.
- It stores quotes only. It computes no result, places no order, and has no trade path. Script `chain_rec_train2_v1.py` (init | dry | run), train2, once a day.

## First pull, 16:32 AEST 8 Dec
- 3 and 4 Dec stored: SPY 60 / 66 contracts (24,229 / 26,648 rows), SPX 134 / 146 contracts (52,290 / 57,021 rows). Spent US$0.0239 of US$5.00.
- Runs daily at 22:10 AEST (12:10 UTC) on train2, new cron line (no existing line changed); a day is pulled once its quotes are published, up to 6 days of catch-up a run.
- Not checked yet: a stored day against another quote source; half days. A day whose SPY minute bars are missing is skipped and logged, not guessed.

## Addition 1, 16:33 AEST 8 Dec (owner: "I need out of money as well"), written before the wider pull
- Outer strikes are stored too, in a second file per day and root (`<day>_otm.parquet`): SPY from 40 below the day's low to 40 above its high (was 10), SPX the same range x 10.03 widened 400 points each side (was 125). Both sides, calls and puts, so every out-of-the-money strike to about 5% away is kept.
- The first files stay as written; 3 and 4 Dec get their outer file too. Same caps, same ledger, quotes only.
- Result, 16:34 AEST: outer files stored for 3 and 4 Dec. 4 Dec: SPY 116 contracts, strikes 685-777; SPX 208 contracts, strikes 6875-7780. Spent in all US$0.0593. A full day now costs about 3.5 cents, so the US$5 cap lasts about 140 trading days, not a year; the recorder stops itself at the cap (the cap is the owner's to raise).

## Addition 2, 17:21 AEST 8 Dec: cap US$5 -> US$9 (owner: "Raise the recorder's cap if you want. I'll reply 9."). Per-request (5c) and per-run (10c) limits unchanged. Strikes stay at about 5% each side (owner: "I don't need a further strike").
