# Config worksheet: every number, in plain words

For the owner. Every value in `config/preview.yaml` (and later `config/prod.yaml`) is yours; the code has no defaults
and will not run with a blank. This sheet explains what each one does, what the code checks, and what to weigh, so
you can fill them in one sitting. It suggests no numbers: they are trading decisions, and only you make them.

How to use it: copy `config/preview.example.yaml` to `config/preview.yaml`, write your answers into it, then run

```bash
.venv/bin/python arm.py --env preview --check
```

which lists everything arming would refuse, without arming anything: values still missing or out of bounds, the
agent profile, the release, the event calendar and tonight's times. Repeat until nothing is left. Each evening you
then arm as usual (`arm.py --env preview`), and the config is locked for the night. Arming is for the US session of
today's New York date: from Brisbane, arm after 15:00 (14:00 while New York is on summer time, March to November)
and before your entry start; `--check` says which session it would be.

**Before the first night: a release.** Arming accepts only a clean, tagged checkout, so that every night names the
exact code it ran. Your `config/*.yaml` files stay outside git, so editing them never matters. But three committed
files also hold your choices: `agent/profile.yaml` (the model and the bar settings), `agent/rule.yaml` (only if you
choose the opening-range rule) and `data/events.yaml` (the dates checked, and `complete_through`). Do not edit those
on the bot's computer: send the values to Claude, who commits them and tags a release (`v1`, then `v2` for the next
change). Then, in the bot's folder:

```bash
git fetch --tags
git checkout v1
```

and `arm.py --env preview --check` shows `release: v1 (...)`.

Times are 24-hour **New York (ET)** times in quotes, like `'10:15'`. From 1 November 2026 to March 2027 New York is
15 hours behind Brisbane: 09:30 ET is 00:30 Brisbane the next day, 16:00 ET is 07:00 Brisbane. On early-close days
(the day after Thanksgiving, Christmas Eve) the market shuts at 13:00 ET; if your flatten is too close to that,
arming refuses and that night simply has no session, so one set of times works all year.

## 1. Where things are

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `eventlog` | Full path of the night's log file, e.g. on Windows `C:/0dte/preview/eventlog.db` | must be an absolute path | |
| `gateway.host` | Where IB Gateway runs: `127.0.0.1` when on the same computer | text | |
| `gateway.port` | IB Gateway's API port. IBKR's defaults: 4002 paper, 4001 live | 1–65535 | |
| `gateway.engine_client_id` | ID of the engine's read-only market-data connection | whole number, all three IDs differ | |
| `gateway.order_client_id` | ID of the one connection that places orders | as above | |
| `gateway.watchdog_client_id` | ID of the watchdog's connection | as above | |
| `gateway.daily_restart` | When IBC restarts IB Gateway each day (IBC's `AutoRestartTime`), in ET. IBC reads it in the gateway computer's clock: keep that computer on New York time, or a US clock change moves it an hour | arming refuses it inside the session; `arm.py --check` warns when it is within an hour of the session | |

The three client IDs are labels only; any three different whole numbers work. The restart time must be outside the
09:30–16:00 ET session; IBKR forces one restart a day.

## 2. The night's timetable (`session`)

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `entry_start` | Earliest time a new trade may open | at or after the open | |
| `no_new_entries` | From here, exits only | after `entry_start` | |
| `flatten` | Everything is closed from this time | after `no_new_entries` | |
| `flatten_margin_minutes` | Minimum gap between `flatten` and the close (and the options' last trade) | whole minutes ≥ 1 | |

To weigh: the first minutes after the open have the widest option spreads; the last hour has the fastest 0DTE
price swings (gamma). The flatten time is also when IBKR's held close-out order wakes up, so leave room after it for
a stubborn spread to be closed leg by leg before the bell (rule 7: SPY spreads left at the bell can become shares).

## 3. Risk limits (`gate`)

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `trading_capital_usd` | The bot's own starting fund in USD. The account may hold more (for example to keep IBKR's real-time data); the bot only ever counts this fund | above 0 | |
| `trading_capital_since` | The night the bot's wins and losses start counting toward its fund, `YYYY-MM-DD`. Change it together with the amount to start the fund again | a date | |
| `trading_capital_floor_usd` | Below this the fund is used up: no session, and the bench stops that strategy there, until you start the fund again. Your choice of 31 October: half the starting fund, to stop and review after losing half | 0 or more, below the starting fund | |
| `max_loss_per_trade_fraction` | Share of the fund one trade may lose at worst, worked out each night | above 0, up to 1 | |
| `max_loss_per_trade` | Ceiling: the most one trade may lose in USD, however big the fund grows; `none` for no ceiling (the share alone) | above 0, or `none` | |
| `daily_loss_stop_fraction` | Share of the fund: realised plus open loss that ends the night (flatten, halt) | above 0, up to 1 | |
| `daily_loss_stop` | Ceiling: the most a night may lose in USD, however big the fund grows; `none` for no ceiling (the share alone) | above 0, or `none` | |
| `max_open_positions` | Positions open at the same time | whole number ≥ 1 | |
| `max_trades_per_session` | Entries per night | whole number ≥ 1 | |
| `allowed_structures` | Which of `long_call`, `long_put`, `call_debit_spread`, `put_debit_spread` | from that list | |
| `max_entry_above_mid` | How far above the mid (per share) an entry may pay | 0 or more | |
| `max_quote_spread` | A contract whose bid-ask spread (per share) is wider is not traded | above 0 | |
| `max_quote_age_seconds` | SPY quote older than this: no decision that interval | whole seconds ≥ 1 | |
| `halt_quote_age_seconds` | SPY quote older than this: halt | not below the line above | |
| `commission_per_contract` | Your broker's commission per contract, per leg, each side (IBKR's standard is $0.65; check your plan) | 0 or more | |
| `max_friction_fraction` | The most of an entry's price a round trip's friction (commissions plus paying above the mid, in and out) may take; the first night's study measured 11–17% on one-wide spreads near SPY | above 0, below 1 | |

The bot's fund: its starting amount, plus every win and minus every loss of its closed trades since
`trading_capital_since`, after commissions, up to last night. A trading night counts the broker's trades and
commissions; a shadow night counts its own simulated ones. At the start of each night the code works out tonight's
two limits: max loss per trade = the fund × `max_loss_per_trade_fraction`, daily loss stop = the fund ×
`daily_loss_stop_fraction`, each rounded down to the cent and never above its USD ceiling. The night's log shows the
fund and both limits. When the fund falls below `trading_capital_floor_usd` (or is too small to give a cent), it is used up: no session until you start it again
(a new amount and date). `arm.py --check` prints the fund and tonight's limits.

How sizing works: the code buys as many contracts as fit tonight's max loss per trade if the whole debit were lost. Example,
with numbers for illustration only: a spread costing 0.32 per share costs 32 USD a contract; with a max loss of
100 USD the code buys 3 (96 USD), never 4 (128 USD). If even one contract does not fit, there is no trade.

To weigh: the daily stop against the max loss decides how many losing trades a night can hold (a stop of three
max losses allows about three). Debit spreads cost less than single options and have a capped upside; single options
cost more per contract, so fewer fit the same max loss. `max_entry_above_mid` trades fill rate against price: zero
means only mid-or-better fills, which 0DTE spreads rarely give.

## 4. Market data (`data`)

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `market_data_type` | `real_time`, or `delayed` (IBKR's free 15-minute-late data; recording only) | one of the two | |
| `strike_band_half_width` | How far either side of SPY (in dollars) the strikes are streamed | above 0 | |
| `recentre_move` | SPY moves this far from the band's centre: the band follows | not above the half width | |
| `max_market_data_lines` | Your IBKR market-data line limit (IBKR's base allowance is 100 lines [check yours]) | ≥ 3 | |
| `record_from` | When recording starts each night, ET, quoted: `'07:30'` includes SPY options' pre-market session (since October 2026); the regular open if that is earlier | an ET time | |

The band needs one line per option plus one for SPY. SPY lists a strike every dollar near the money, with a call and
a put each, so a band of ±H dollars uses about 4H + 3 lines; the recorder refuses a band that needs more lines than
your limit.

## 5. The agent (`agent`)

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `decision_interval_seconds` | How often the agent is asked | whole seconds ≥ 1 | |
| `deadline_seconds` | An answer later than this is ignored (no entry; open positions keep their exits) | not above the interval | |
| `max_spend_per_night_usd` | AI bill at which the agent stops being called tonight | above 0 | |
| `max_consecutive_failures` | Failed answers in a row before the line below applies | whole number ≥ 1 | |
| `on_repeated_failure` | `rule` (the rule baseline decides), `stand_aside` (no new entries) or `halt` (flatten now) | one of the three | |
| `ask_on` (optional) | Plan-ahead design (2 November): `interval` as before, or `events`: the agent is asked at `entry_start`, when a waiting entry fires or lapses, and on the events below; left out, as before | `interval` or `events` | |
| `max_waiting_entries` (optional) | How many waiting entries a plan may leave: 2 waits to buy above one level and below a lower one, and one cancels the other; left out, 1 | 1 or 2 | |
| `events.move_fraction` | With `events`: SPY moving this share of its price within `events.move_minutes` asks again | above 0, up to 1 (0.003 = 0.3%) | |
| `events.move_minutes` | The window for that move | 1 or more | |
| `events.position_progress` | An open position this share of the way to its target or its stop asks again | above 0, up to 1 | |
| `events.heartbeat_minutes` | Ask at least this often with nothing happening, or `none` | 1 or more, or `none` | |
| `events.max_calls_per_night` | No more asks after this many tonight (the spend cap still applies) | 1 or more | |
| `orders.walk_fractions` (optional) | The price walk (3 November): each try's limit this share of the way from the mid to the ask, re-priced every `requote_seconds`, every step re-checked by the gate; left out, the mid plus `max_entry_above_mid` each time | a rising list, each above 0 up to 1, e.g. `[0.25, 0.5, 0.75, 1]` | |
| `size_view` (optional) | The AI's size view (2 November): `use` lets an entry's `size_view` (0 to 1) lower code's size, rounded down; at one contract a view below 1 means no trade; left out or `ignore`, code's size alone | `use` or `ignore` | |

Cost: calls per night ≈ (seconds from `entry_start` to `flatten`) ÷ interval; `docs/COSTS.md` and the calculator
turn that into dollars per model. The deadline trades speed against quality: thinking models answer more slowly.

In `agent/profile.yaml` (pinned by the release, so changing it is a new release): the `model`, `max_tokens`, `effort`,
the bars (`bar_seconds` long, the last `bars_lookback` of them) and the token prices from the provider's price list.
Shadow nights with `--rule-only` need only the two bar settings.

### The rule baseline (`agent/rule.yaml`, pinned by the release)

The agent must beat this rule on the same nights (`docs/PROMOTION.md` item 8). `stand_aside` never trades: the agent
only has to beat zero. `opening_range` is a common day-trading baseline: it watches SPY from `range_start` to
`range_end`, and the first time SPY then trades above that range's high it buys calls (below the low, puts), once a
night. `intraday_momentum` follows a published finding that SPY's early move weakly predicts its late one: it
measures the move from `measure_start` to `measure_end`, and at `entry_after` buys calls after a rise (puts after a
fall) if the move was big enough, once a night.

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `name` | `stand_aside`, `opening_range` or `intraday_momentum` | one of the three | |
| `range_start`, `range_end` | The opening range, ET, on bar boundaries | start before end | |
| `structure` | `debit_spread` (the nearest strike past SPY, plus the next one out sold) or `long_option` | one of the two | |
| `stop_fraction` | Stop at this fraction of what was paid | above 0, below 1 | |
| `target_multiple` | Target at this multiple of what was paid (a spread's is capped at its width) | above 1 | |
| `time_exit` | Out by this time, ET | after `range_end`; not after your flatten | |

For `intraday_momentum` (its own block; `structure`, `stop_fraction`, `target_multiple` and `time_exit` as above):

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `measure_start`, `measure_end` | The morning window whose move is measured, ET, on bar boundaries | start before end | |
| `entry_after` | The first decision at or after this time may enter; inside your entry hours | not before `measure_end`; before `time_exit` | |
| `min_move_fraction` | The smallest move that counts, as a share of SPY's price at `measure_start` (0.002 is 0.2%) | above 0, below 1 | |

## 6. Orders and the watchdog

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `orders.requote_seconds` | An unfilled entry is re-priced after this long | whole seconds ≥ 1 | |
| `orders.max_requotes` | Re-pricings before the entry is cancelled as missed | whole number ≥ 0 | |
| `watchdog.heartbeat_seconds` | How often the engine says it is alive | whole seconds ≥ 1 | |
| `watchdog.stale_seconds` | Silence after which the watchdog cancels, flattens and halts | longer than the heartbeat | |

The re-quote numbers also set the flatten's patience: a spread that has not closed as one order after
`requote_seconds × (max_requotes + 1)` past the flatten time is closed leg by leg, and before the first leg order
the account must stay quiet for `requote_seconds` more, so an exit that filled while it was being cancelled shows
in IBKR's positions first (the watchdog's emergency flatten waits the same). The watchdog's silence also sets
how long after the flatten it waits before closing anything still held, if the engine is not closing it (stopped,
or sure it is flat): while the engine is alive and flattening, the watchdog leaves it to the engine.

## 7. Market events (`events`)

The calendar, `data/events.yaml`, lists each event's ET date, time and type; the config says what each type does. A
night after the calendar's `complete_through` date has no session, so the list has to be kept up to date (once a
month is enough: the Fed and the BLS publish their dates a year ahead). It holds the 3 November 2026 midterm
election, the FOMC statement days (14:00 ET), the CPI releases and the jobs reports (08:30 ET), complete through 31
December 2026; send Claude the Fed's 2027 dates to run into 2027. Its types today are `election`, `fomc`, `cpi` and
`jobs`, and each needs a rule below (you chose `jobs: {mode: flag_only}` on 30 October).

| Key | What it is | Checked by the code | Your value |
|---|---|---|---|
| `events.rules.<type>.mode` | `window` (no new entries around the event's time), `all_day`, or `flag_only` (the agent is told, nothing blocked) | one of the three, for every type in the calendar | |
| `before_minutes`, `after_minutes` | For a `window`: how long before and after the event no entry may open | whole minutes ≥ 0 | |

To weigh: CPI comes out at 08:30 ET, an hour before the open, so a window on it only matters if it reaches past
09:30. FOMC statements at 14:00 ET move SPY sharply within minutes; the press conference follows at 14:30. Election
results arrive after the close, so on election day itself the market is usually ordinary. The jobs report comes out
at 08:30 ET on the first Friday of most months and can move SPY as much as CPI. An event never closes an
open position: its exits keep running.

## 8. Prod later

`config/prod.yaml` has the same keys for the live account, with port 4001 by default and its own event log, client IDs
and gateway. Fill it only when a release has passed `docs/PROMOTION.md`.
