# Past nights from Databento, for replay and the bench

For the owner. IBKR keeps no history for options that have expired, so the bot's own recordings start on the first
night the recorder runs. Databento sells past option quotes, and its free sign-up credit buys a sample. The importer
turns that sample into recorded nights in their own file, so `replay.py` and the bench can run on them today,
before the paper account exists. Nothing here touches any account.

Items marked [check] are portal names and prices that change: confirm them on the screen.

## 1. Three downloads, for the same dates

| What | Dataset | Schema | Symbols | What the bot takes from it |
|---|---|---|---|---|
| Option definitions | OPRA (`OPRA.PILLAR`) | **Definition** | `SPY.OPT`, symbology **Parent** | each option's strike, expiry, last trading time, tick and multiplier |
| Option quotes | OPRA (`OPRA.PILLAR`) | **CBBO-1m**, or CBBO-1s (section 2) | `SPY.OPT`, symbology **Parent** | the best bid and offer across all exchanges, each minute or second |
| SPY quotes | a US equities dataset that has SPY [check: Databento US Equities Mini, or NYSE Arca, SPY's home exchange] | **BBO-1s** | `SPY`, symbology **Raw symbol** | the price the bot decides on |

`SPY.OPT` with Parent symbology means every SPY option. The importer keeps only the ones expiring the day they
were quoted (0DTE: SPY has an expiry every weekday) and drops the rest. The definitions and SPY's quotes cost
little next to the option quotes.

## 2. One quote a minute, or one a second

Your screenshot: OPRA, CBBO-1m, 29 September to 28 October, **$18.19** for 9.77 GB. That size looks like SPY's
options alone (all of OPRA would be many times bigger), but check that Symbols shows `SPY.OPT` before you buy.

- **CBBO-1m** (one quote a minute): cheap. It works when `agent.decision_interval_seconds` is a multiple of 60, so
  each decision falls just after a minute's quote. With any other interval most decisions see quotes older than
  `gate.max_quote_age_seconds` and stand aside. Stops and targets are checked once a minute, coarser than live,
  where they work on every quote. The importer points this out when it sees a one-a-minute file.
- **CBBO-1s** (one a second): close to what the bot sees live, but up to sixty times as many rows. [check: enter a
  single day first and read the estimate, then multiply by the days you want.]

**With the free credit**, a reasonable sample: the whole month of CBBO-1m first, plus a few days of CBBO-1s if one
day's estimate is small. Add the definitions and SPY's quotes for the same dates. The portal shows the cost before
you confirm; keep the total well inside the credit (Databento's sign-up credit was US$125 [check your account page]).

## 3. Customize download

| Setting | Choose | Why |
|---|---|---|
| Encoding | **CSV** | The importer reads CSV and refuses Databento's binary DBN files. |
| Compression | **Zstd**, or None | Zstd files are several times smaller; the importer reads them after one install: `.venv\Scripts\python -m pip install -e ".[databento]"`. None needs nothing extra but takes much more disk. |
| Pretty prices, pretty timestamps | either | The importer reads both forms. |
| Map symbols | either | Without it, the importer matches quotes to options through the definitions. |
| Split by | day, or none | A download split by day is a folder: pass the folder. |

[check: the cost is worked out on the data, not the encoding, so it should not change when you pick CSV.]
Uncompressed CSV takes much more disk than the GB the estimate shows: a month of CBBO-1m could take tens of GB,
so choose Zstd unless the disk has plenty of room.

## 4. Import

In PowerShell, in the bot's folder, with the three downloads where you saved them:

```powershell
.venv\Scripts\python tools\import_databento.py `
    --definitions D:\0dte\databento\definitions `
    --options D:\0dte\databento\options `
    --underlying D:\0dte\databento\spy `
    --last-trade 16:00 `
    --out D:\0dte\databento\databento.db
```

`--last-trade 16:00` is needed because OPRA's definitions hold each option's expiry date only (Databento writes it at
midnight UTC): SPY's options stop trading at the 16:00 ET close on their expiry day, and on a day the exchange
closes early the importer uses that day's close instead. A folder may hold the download as Databento delivers it
(the `.csv.zst` files of each day plus `metadata.json`, `manifest.json`, `symbology.json` and `condition.json`,
which are left alone). The symbol column may hold each option's own name or `SPY.OPT`: both import.

Each of the three can be a file, several files or a folder. It writes `replay\databento.db`, its own event log,
never your recordings (`--out` to choose another). A month of one-minute quotes took about a quarter of an hour on
made-up files of that size [your laptop may differ]. It prints each night it made, like this (numbers from a
made-up file):

```
  2026-10-01: 48,000 option quotes from 400 0DTE options
  ...
  1,452 SPY quotes. Skipped: 1,752,000 quotes of later expiries, 0 with no definition.
```

Importing the same file twice is refused, so a night is never counted double (`--again` only if you mean to). If the definitions do not give an option's multiplier or its last trading time, it stops and says
so: pass them (`--multiplier 100`, `--last-trade 16:00`, in ET) only after checking them; they are never guessed.

Checked against files written by Databento's own encoder (`tests/data/databento/`): the definitions, cbbo-1m and
bbo-1s columns, both price and time forms (decimal and ISO, or raw integers), and the mapping of each column the bot
uses: `ts_recv` → when the quote was known (the end of its minute or second), `bid_px_00`/`ask_px_00` and sizes →
the quote, `price`/`size`/`ts_event` → the last trade, `raw_symbol`/`instrument_class`/`strike_price` → the
contract, `unit_of_measure_qty` → its multiplier, `min_price_increment` → its tick.

## 5. Run the bot on them

```powershell
.venv\Scripts\python replay.py --env preview --day 2026-10-01 --rule-only --log replay\databento.db
```

The bench takes them as its recorded nights: `recorded_log: replay/databento.db` in `config/bench.yaml`. Rule-only
replays and rule candidates are free; a model on a night costs what it would live, unless it is the laptop model
(`docs/COSTS.md` §6a). Both need your config filled (`docs/guides/CONFIG_WORKSHEET.md`).

## 6. How an imported night differs from one the recorder made

- The quotes are what Databento received from the exchanges' consolidated feed, timed when Databento received
  them, not when IBKR passed them on: a real-time feed without IBKR's own small delays.
- IBKR's contract IDs are not in Databento's files, so each option is given a fixed ID made from its symbol.
- No IBKR events (positions, orders, connection drops) are in it: a replay fills orders against these quotes at
  the far side, as with any recorded night.
- A sampled file shows the book at each minute or second, not every change between.

So an imported night is good for comparing strategies and settings on the bench. The promotion test still uses
paper nights (`docs/PROMOTION.md`).

### Check a recorded night against Databento

The differences above can change results (on one-minute data a simulated entry waits a minute for its next quote;
on a recording, a fraction of a second; the recorder also keeps only a band of strikes around SPY). To see how far
apart the two are, download Databento's files for a night you also recorded (the three downloads above, for that
one day: a few cents of credit), import them into **a separate file**, so the bench's own nights are not changed:

```powershell
.venv\Scripts\python tools\import_databento.py --definitions <defs> --options <options> --underlying <spy> `
    --last-trade 16:00 --multiplier 100 --tick 0.01 --out D:\0dte\databento\compare.db
.venv\Scripts\python tools\compare_sources.py --recorded <your event log> --databento D:\0dte\databento\compare.db --day 2026-11-02
```

It prints, minute by minute over the session, how far apart the two sources' midpoints and spreads are for every
option both hold, and for SPY. Your recorder's delayed SPY quotes (while the live account has no real-time data) are
left out, since they belong to about 15 minutes earlier; add `--shift-delayed` to move them back by the delay
measured from that night's own trade times and compare them too. Read-only; nothing here can send an order.

## 7. If it stops

An import that stops keeps nothing, so after fixing the cause, run the same command again.

| It says | Do |
|---|---|
| `in Databento's binary form` | Download again with Encoding: CSV. |
| `is compressed: install the reader` | Run `.venv\Scripts\python -m pip install -e ".[databento]"` once. |
| `no column ...` | That file is not the schema in the table above: check which download it came from. |
| `no quote is for an option expiring the day it was quoted` | The option quotes and the definitions cover different dates, or the symbols are not `SPY.OPT`. |
| `has no SPY quotes on those days` | The SPY download covers other dates, or another symbol. |
| `already imported` | It is in `replay\databento.db` already. |

Formats checked against Databento's own Python library (`databento` 0.89, `databento_dbn` 0.70): column names,
both price forms, both time forms, and its markers for a missing value.
