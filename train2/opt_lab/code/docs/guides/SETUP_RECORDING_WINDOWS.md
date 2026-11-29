# Recording on your Windows computer

For the owner. The cheapest way to start banking real nights: your own Windows computer records every SPY and SPY
0DTE option quote from the open to the close, through your IBKR **paper** login, while you sleep. It costs nothing
beyond the IBKR market data, which you may already pay for. It cannot trade: the code connects read-only and you
switch on IB Gateway's own read-only setting.

A laptop at home is fine for recording, where a missed night only leaves a gap. For paper trading later, a cloud
server is steadier (`SETUP_PREVIEW_SERVER.md`).

Items marked [check] are menu names that IBKR or Windows have changed before. Confirm them on your screen.

## 1. IBKR (once)

1. **Check what data you already have.** Client Portal → Settings → Market Data Subscriptions [check]. You need
   real-time quotes for SPY (a US equity bundle that covers NYSE Arca) and US options (OPRA). Without them you can still
   record IBKR's free delayed data (`market_data_type: delayed`, step 4). Since you trade SPX
   options at IBKR you may already have them. If not, subscribe as a non-professional ([check] current bundle names:
   "US Securities Snapshot and Futures Value Bundle" plus "US Equity and Options Add-On Streaming Bundle").
2. **Paper account.** Client Portal → Settings → Paper Trading Account [check]: create or reset it and note its
   username.
3. **Share your data with paper.** In the same settings, turn on sharing of real-time market data with the paper
   account [check the wording]. Without it the recorder logs every quote as delayed.

## 2. IB Gateway (once, then keep it logged in)

1. Download **IB Gateway** for Windows (the "stable" version) from IBKR's website and install it.
2. Open it, choose **IB API** and **Paper Trading**, and log in with your **paper** username.
3. Configure → Settings → API → Settings [check]:
   - **Enable ActiveX and Socket Clients**: on.
   - **Read-Only API**: on. This is the gateway's own lock: it refuses orders even if code sent one.
   - **Socket port**: note the number (IBKR's default for paper is 4002).
   - **Allow connections from localhost only**: on.
4. Configure → Settings → Lock and Exit [check]: turn on **auto restart**, so the gateway restarts itself each day
   and stays logged in. IBKR still asks for a full login about once a week.
5. Each evening, before bed, glance at IB Gateway: it should say it is connected. If it has logged out, log in again.

## 3. Python and the code (once)

1. Install **Python 3.12** from python.org. In the installer, tick **Add python.exe to PATH**.
2. Install **Git for Windows** from git-scm.com (the defaults are fine).
3. Open **PowerShell** and run:

   ```powershell
   cd $HOME
   git clone https://github.com/udggf/0dte-workbench.git
   cd 0dte-workbench
   py -3.12 -m venv .venv
   .\.venv\Scripts\pip install -e .
   ```

   Git asks you to sign in to GitHub the first time, because the repository is private.

## 4. The config (once)

```powershell
mkdir C:\0dte\preview
Copy-Item config\preview.example.yaml config\preview.yaml
notepad config\preview.yaml
```

Fill in the parts the recorder uses, and leave `session` and `gate` blank:

| Key | What to write |
|---|---|
| `eventlog` | `C:/0dte/preview/eventlog.db` (forward slashes are simplest) |
| `gateway.host` | `127.0.0.1` |
| `gateway.port` | the socket port from step 2 |
| `gateway.engine_client_id`, `gateway.watchdog_client_id` | two different whole numbers; the spec uses 1 and 2 |
| `data.market_data_type` | `real_time` if your IBKR account has real-time US stock and options data shared to paper; `delayed` if it only has IBKR's free delayed data (about 15 minutes behind: fine for testing the setup and rough research, never for trading) |
| `data.strike_band_half_width` | how far either side of SPY's price to record strikes, in dollars |
| `data.recentre_move` | how far SPY may move before the band follows it, in dollars, not more than the half width |
| `data.max_market_data_lines` | your account's IBKR market-data line limit [check in Client Portal, or ask IBKR] |
| `data.record_from` | when recording starts each night, New York time, in quotes: `'07:30'` records SPY options' pre-market session as well (exchanges began it in October 2026); `'09:30'` only the regular session |

SPY strikes near the money are usually a dollar apart, so a half width of W records about 2W + 1 strikes, each with
a call and a put: 2 × (2W + 1) + 1 lines in all, which must fit your line limit. The recorder refuses to start, and
says why, if it does not.

## 5. Try it

**One click (2 November):** open the Strategy Lab (double-click `0DTE.cmd`); on Today, the "Tonight's recording" card
says whether IB Gateway is answering and whether a recorder is running, and **Record tonight** opens the recorder in
its own window (leave it open; closing the Lab is fine). Double-clicking `Record.cmd` does the same without the Lab.
The card refuses a second recorder while one is recording.

Or by hand, with IB Gateway logged in:

```powershell
.\.venv\Scripts\python record.py --env preview
```

On a trading day before your `record_from` time it connects, checks that the login is a paper account, says it is
waiting, and starts then (or at the open, if that is earlier); press Ctrl-C if you only wanted to see it connect. On a weekend or holiday it says so and exits. If it says it
cannot reach IB Gateway, check that the gateway is logged in and that the port matches.

## 6. Run it every weeknight

The recorder waits for your `record_from` time by itself, so one start time works all year: **9:00 pm Brisbane,
Monday to Friday**. 07:30 New York time is 9:30 pm Brisbane while the US is on daylight saving (March to November)
and 10:30 pm after it ends; the regular open is two hours later.

**One click:** the Lab's "Tonight's recording" card → **Every weeknight: turn on** (and **turn off**, **Is it on?**);
it runs `tools\record_task.ps1`, which sets up exactly the task below. Or paste this into PowerShell once:

```powershell
$repo = "$HOME\0dte-workbench"
$action = New-ScheduledTaskAction -Execute "$repo\.venv\Scripts\python.exe" -Argument "record.py --env preview" -WorkingDirectory $repo
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At 9pm
$settings = New-ScheduledTaskSettingsSet -WakeToRun -AllowStartIfOnBatteries -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit (New-TimeSpan -Hours 12)
Register-ScheduledTask -TaskName "0DTE recorder (preview)" -Action $action -Trigger $trigger -Settings $settings
```

On `delayed` data the recorder stays on after the close for as long as the feed runs behind (measured from that
night's own exchange trade times, about 15 minutes), so the last minutes of the session are saved too.

You will find it afterwards in Task Scheduler as "0DTE recorder (preview)". Holidays need nothing: on a closed day the
recorder exits at once. If IB Gateway drops or is not logged in, the recorder tries again every minute until the
close, and the gap shows in the morning summary.

## 7. Keep the computer awake

- Leave it **plugged in** and **logged in** (locking the screen is fine).
- While the recorder runs it asks Windows not to sleep. Closing the lid can still put it to sleep: leave the lid
  open, or set Control Panel → Power Options → "Choose what closing the lid does" → **Do nothing** when plugged in
  [check].
- Windows Update can restart the computer at night. Set Settings → Windows Update → Advanced options → **Active
  hours** to cover the night [check how long a window Windows allows].

## 8. Check the night, each morning

```powershell
.\.venv\Scripts\python record.py --env preview --summary
```

It prints the night's events and the quote count. Good looks like:

- events run `started` → `contracts` → `subscribed` → `band` (placed, then moved as SPY moved) → `stopped`;
- every quote is the type your config asks for (`data.market_data_type`); it warns you if any were not. On
  `delayed`, some contracts can still come real-time (your account may still stream them): it says so in one
  line, and that the delayed ones are about 15 minutes out of step with the others;
- no `failed` lines; if there are, they say why.

Send me what it prints after the first night and I will check it.

## Safety notes

- The recorder cannot place orders: the code connects read-only, and IB Gateway's Read-Only API is on.
- Use your **paper** login on this computer. Keep your live login off it for this project.
- Never commit `config/preview.yaml`, your passwords or your account number. Git already ignores the config file.
