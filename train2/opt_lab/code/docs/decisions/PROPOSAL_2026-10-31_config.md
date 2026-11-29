# Proposal: starting numbers for the config, the research copy and the bench

**Status: approved by the owner on 31 October 2026 ("config yes"), with one change: "100 aud is total invest so
i think daily loss stop needs to be percentage than absolute number ... i will maintain 500 in the account but bot
shd only be using starting 100 as the inital fund".** Built the same day: the bot's own fund (`core/capital.py`),
with both money limits as shares of it. Proposed 31 October 2026 at the owner's request ("propose configs").
These are starting numbers for a **paper** account and for research on recorded and Databento nights, sized small on
purpose. Every one is the owner's to change. `config/*.yaml` is never committed: the owner pastes these blocks into
the files on the laptop. Checked: both configs load, and arming would accept them (no refusal, no warning).

## The bot's fund (the owner's change)

The account keeps US$500 so IBKR keeps the real-time data. The bot only counts its own fund: A$100 to start, which is
about **US$65** (put your own figure if the exchange rate has moved). Its fund is that amount plus its wins and minus
its losses since the start date, after commissions. Each night it works out its two money limits from the fund:

| Setting | Value | With US$65 | Why |
|---|---|---|---|
| `trading_capital_usd` | 65 | | A$100 |
| `trading_capital_since` | the first night it trades | | wins and losses count from here |
| `max_loss_per_trade_fraction` | 0.7 | US$45.50 | one one-wide spread near SPY costs US$37–43; 70% is the least that fits one |
| `max_loss_per_trade` (ceiling) | 50 | | never more than this, however big the fund grows |
| `daily_loss_stop_fraction` | 0.5 | US$32.50 | half the fund, then flatten and halt |
| `daily_loss_stop` (ceiling) | 100 | | |
| `max_trades_per_session` | 1 | | one trade a night |

Plainly: one spread is most of a US$65 fund. The stop at half the spread's price (the rules' `stop_fraction`) makes
a usual loss about US$20; the 50% daily stop is the backstop if prices jump past it. After one full loss the fund is
about US$25: 70% of it cannot buy a spread near SPY, so the bot stops trading by itself until you start the fund
again (a new amount and a new date). The bench starts its curve from the same US$65.

## 1. `config/preview.yaml`: the sections still blank

Keep the owner's existing `mode`, `underlyings`, `eventlog`, `gateway` host/port/engine ID and the whole `data`
section, which already work for recording. Replace the blank sections with:

```yaml
gateway:                       # keep your host, port and engine_client_id; add the rest
  watchdog_client_id: 2
  order_client_id: 3
  daily_restart: '17:30'       # set IB Gateway's auto-restart to 08:30 Brisbane (17:30 ET in winter, 18:30 in summer)

session:
  entry_start: '09:45'         # skips the first 15 minutes after the open
  no_new_entries: '15:35'      # after the momentum rule's 15:30 entry
  flatten: '15:50'             # the momentum rule's time exit; everything closed by here
  flatten_margin_minutes: 10   # 15:50 + 10 = the 16:00 close (rule 7)

gate:
  trading_capital_usd: 65      # USD: the bot's own fund, A$100 (the account keeps 500 for the data)
  trading_capital_since: '2026-11-02' # the first night it may trade; wins and losses count from here
  max_loss_per_trade_fraction: 0.7 # 70% of the fund: 45.50 USD at 65, enough for one spread near SPY
  max_loss_per_trade: 50       # USD ceiling, however big the fund grows
  max_open_positions: 1
  max_trades_per_session: 1    # one trade a night
  daily_loss_stop_fraction: 0.5 # 50% of the fund: 32.50 USD at 65, then flatten and halt
  daily_loss_stop: 100         # USD ceiling
  allowed_structures: [call_debit_spread, put_debit_spread]
  max_entry_above_mid: 0.02    # USD per share: two cents above the mid at most
  max_quote_spread: 0.10       # USD per share per contract: wider means untradeable
  max_quote_age_seconds: 10    # live data: older than this, stand aside
  halt_quote_age_seconds: 60   # SPY older than this: halt
  commission_per_contract: 0.65 # approved 31 October
  max_friction_fraction: 0.15  # approved 31 October

agent:
  decision_interval_seconds: 60 # one decision a minute, on one-minute bars
  deadline_seconds: 20
  max_spend_per_night_usd: 1.00 # a cheap model costs about $0.15-0.20 a night
  max_consecutive_failures: 3
  on_repeated_failure: stand_aside

orders:
  requote_seconds: 10
  max_requotes: 2

watchdog:
  heartbeat_seconds: 5
  stale_seconds: 30

events:
  calendar: data/events.yaml
  rules:
    cpi: {mode: flag_only}       # released 08:30, before the 09:45 entry start
    jobs: {mode: flag_only}      # the owner's choice, 30 October
    election: {mode: flag_only}
    fomc: {mode: window, before_minutes: 30, after_minutes: 60}  # no new entries 13:30-15:00 on Fed days
```

Why these: one small position at a time, money limits as shares of the bot's own fund, decisions on the same one-minute
bars the rules use, the momentum rule's late entry inside the window, and a flatten that still leaves ten minutes
before the options stop trading. Early-close days (13:00) have no session with these times, which is the safe side.

## 2. `config/research.yaml`: the same, for one-minute Databento prices

Databento's option prices come once a minute, so a 10-second quote limit would make every decision stand aside.
The research copy is identical except:

```yaml
  max_quote_age_seconds: 75    # one-minute data: a minute's quote plus a margin
  halt_quote_age_seconds: 150
```

It is used only by the bench and replays; live and paper nights keep 10 and 60.

## 3. `config/bench.yaml`: the first comparison

```yaml
env: preview
config: config/research.yaml
recorded_log: D:\0dte\databento\databento.db
ledger: D:\0dte\bench\ledger.db
starting_balance_usd: 65        # the bot's fund the curve starts from (simulated); each night's limits are
                                # the config's shares of the balance
commission_per_contract_usd: 0.65
budget_usd: 0                   # rules only: no AI spend
spot_from_options: false        # Databento's SPY prices are real-time
shift_delayed: false
split:
  development_nights: 170       # about the first eight months: tune here
  evaluation_nights: 80         # about the last four: sealed, each run counted

candidates:
  - name: flat
    rule: {name: stand_aside}
    bar_seconds: 60
    bars_lookback: 30
  - name: breakout
    rule:
      name: opening_range
      opening_range: {range_start: '09:30', range_end: '10:00', structure: debit_spread, stop_fraction: 0.5,
                      target_multiple: 2, time_exit: '15:00'}
    bar_seconds: 60
    bars_lookback: 30
  - name: momentum
    rule:
      name: intraday_momentum
      intraday_momentum: {measure_start: '09:30', measure_end: '10:00', entry_after: '15:30', min_move_fraction: 0.002,
                          structure: debit_spread, stop_fraction: 0.5, target_multiple: 2, time_exit: '15:50'}
    bar_seconds: 60
    bars_lookback: 30
```

The split numbers fit about 250 imported days; the bench assigns them by date once and never moves a sealed day back.

## The owner's decision

1. The numbers in section 1: yes ("config yes", 31 October), with the fund above.
2. The research copy (section 2) and the bench settings (section 3): yes.
3. Still yours: whether US$65 is the right figure for A$100, and the start date.
