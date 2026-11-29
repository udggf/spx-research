# Setting up the Preview server for recording

For the owner. (To record on your own Windows computer instead, for free, see `SETUP_RECORDING_WINDOWS.md`.)
When you finish, a small cloud server in the US records every SPY and SPY 0DTE option quote from
the open to the close, each trading night, through your IBKR **paper** login. It cannot trade: the connection is
read-only in the code, and the gateway's own read-only switch is on as well.

Items marked [check] are menu names or settings that IBKR and the tools below have changed before. Confirm them on
the screen in front of you. Nothing here needs a number for your trading limits: the recorder only checks the
settings it uses.

## What you need

- Your IBKR account, with a paper account attached.
- About two hours for the first setup.
- A cloud server: a small one is enough (2 vCPU, 4 GB memory). Disk grows with the recordings; check the size after
  the first night and size the disk from that. Expect tens of US dollars a month [check the provider's price].
- IBKR market-data subscriptions for real-time SPY and US options (below), billed by IBKR each month.

## 1. IBKR

1. **Paper account and its login.** In Client Portal, open the paper trading settings and create (or reset) the
   paper account [check: Settings → Account Settings → Paper Trading Account]. The paper account has its own
   username; write it down. This username is the one the server uses, so your normal login stays free for your
   phone and desktop.
2. **Share your market data with the paper account.** In the same paper-account settings, turn on sharing of your
   real-time market-data subscriptions [check the wording]. Without it the paper login gets delayed data, and the
   recorder logs every quote as delayed.
3. **Subscribe to real-time data** on your live account (Settings → Market Data Subscriptions [check]). You need:
   - real-time quotes for SPY, which is listed on NYSE Arca (a US equity bundle that covers NYSE Arca), and
   - real-time US options quotes (OPRA, top of book).

   IBKR sells these in bundles whose names and prices change [check the current bundle names and the
   non-professional prices]. Answer the non-professional questionnaire truthfully.
4. **Ask IBKR, or test on the first night** (decision record and `SPEC.md` §16): does using your live login on your
   phone or desktop at the same time stop real-time data on the paper login? The first night's recorder events
   answer it: a `data_type` row with type 3 or 4 means the data went delayed.

## 2. The server

1. Create a server with **Ubuntu 24.04 LTS** in a **US East** region (any major provider). US East is close to
   IBKR's US systems [check where IBKR's nearest data centre is for your account].
2. Log in with an SSH key; turn off password login.
3. Firewall: allow SSH only, ideally only from your own address or over Tailscale, which you already use for the
   dashboard. **Never expose the gateway's API port to the internet**: the workbench connects to it on the same
   machine (127.0.0.1).
4. Leave the server clock on UTC. The workbench works in New York time through its own clock and reads holidays and
   early closes from the exchange calendar.
5. Install the basics:

   ```bash
   sudo apt update && sudo apt install -y git python3.12 python3.12-venv sqlite3
   ```

## 3. IB Gateway, kept logged in

IB Gateway is IBKR's program without a screen. It needs a virtual display and a tool that logs it in and restarts it
on a schedule (IBC). The simplest way to get all three is a maintained Docker image that bundles IB Gateway, IBC
and the virtual display, for example `gnzsnz/ib-gateway` [check that it is still maintained, read its README and
pin a version tag rather than `latest`]. Installing IB Gateway and IBC directly works too; IBC's documentation
covers it.

Whichever way, set these (the names below are what to look for; the image's README gives the exact variables):

| Setting | Value | Why |
|---|---|---|
| Trading mode | paper | this is the Preview environment |
| Login | your paper username and password | kept in a file outside the repository, readable only by you (`chmod 600`) |
| Read-only API | on | a second lock: the gateway refuses orders even if code sent one |
| API port on the host | bound to 127.0.0.1 only | nothing outside the server can reach it |
| Daily restart time | outside the US session, in Brisbane daytime | IBKR restarts the gateway daily; IBC keeps it logged in |
| The server's time zone | America/New_York (`sudo timedatectl set-timezone America/New_York`; for Docker, the image's time-zone variable, often `TZ`) | IBC reads its restart time in the computer's clock. On New York time it stays at the ET time you write in `gateway.daily_restart` all year; on Brisbane or UTC time it moves an hour against ET at each US clock change. The bot itself keeps ET whatever the server's zone |
| Two-factor | approve on IBKR Mobile when asked | IBKR asks for a full login about once a week [check whether paper logins ask at all] |

With Docker, the port mapping looks like `127.0.0.1:<host port>:<container port>`; the README says which container
port carries paper [check]. The host port is the `gateway.port` you write in the config.

## 4. The workbench

1. **Get the code.** The repository is private. Create a read-only deploy key for the server (GitHub → the
   repository → Settings → Deploy keys) and clone with it:

   ```bash
   git clone git@github.com:udggf/0dte-workbench.git ~/0dte-workbench
   cd ~/0dte-workbench
   python3.12 -m venv .venv
   .venv/bin/pip install -e .
   ```

2. **Write the config.** Copy the example and fill in the parts the recorder uses:

   ```bash
   cp config/preview.example.yaml config/preview.yaml
   chmod 600 config/preview.yaml
   ```

   | Key | What to write |
   |---|---|
   | `eventlog` | an absolute path, e.g. `/var/lib/0dte/preview/eventlog.db` (create the folder first) |
   | `gateway.host` | `127.0.0.1` |
   | `gateway.port` | the host port from step 3 |
   | `gateway.engine_client_id`, `gateway.watchdog_client_id` | two different whole numbers; the spec uses 1 and 2 |
   | `data.market_data_type` | `real_time` if your IBKR account has real-time US stock and options data shared to paper; `delayed` if it only has IBKR's free delayed data (about 15 minutes behind: fine for testing the setup and rough research, never for trading) |
   | `data.strike_band_half_width` | how far either side of SPY's price to record strikes, in dollars |
   | `data.recentre_move` | how far SPY may move before the band follows it, in dollars, not more than the half width |
   | `data.max_market_data_lines` | your account's IBKR market-data line limit [check in Client Portal or ask IBKR] |
   | `data.record_from` | when recording starts, ET, quoted: `'07:30'` includes SPY options' pre-market session |

   SPY strikes near the money are usually a dollar apart, so a half width of W records about 2W + 1 strikes, each
   with a call and a put: 2 × (2W + 1) + 1 lines in all, which must fit your line limit. The recorder refuses to
   start, and says why, if it does not. Leave `session` and `gate` blank for now; they are needed only for
   arming, once the trading code exists.

3. **Try it by hand** once the gateway is logged in:

   ```bash
   .venv/bin/python record.py --env preview
   ```

   On a trading day before your `record_from` time it connects, checks that the login is a paper account, waits
   until then (or the open, if earlier), then records until the close. On a weekend or holiday it says so and exits. Stop it with Ctrl-C if you only
   wanted to see it connect.

## 5. Run it every trading night

Two small systemd files. The recorder waits for your `record_from` time by itself, so the start time only has to
fall after the gateway's daily restart and before that.

`/etc/systemd/system/record-preview.service`:

```ini
[Unit]
Description=0DTE workbench recorder (preview, read-only)
After=network-online.target

[Service]
User=<your user>
WorkingDirectory=/home/<your user>/0dte-workbench
ExecStart=/home/<your user>/0dte-workbench/.venv/bin/python record.py --env preview
# A lost connection is retried inside the recorder until the close; this restarts it after any other error.
Restart=on-failure
RestartSec=30
```

`/etc/systemd/system/record-preview.timer`:

```ini
[Unit]
Description=Start the preview recorder before each US session

[Timer]
# Mon–Fri, New York time; pick a time after the gateway's daily restart and before data.record_from.
OnCalendar=Mon..Fri <HH:MM> America/New_York
Persistent=false

[Install]
WantedBy=timers.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now record-preview.timer
systemctl list-timers record-preview.timer
```

Holidays need nothing: on a closed day the recorder exits at once.

## 6. Check the first night

The next morning (Brisbane), the one-line summary:

```bash
.venv/bin/python record.py --env preview --summary
```

Or look directly:

```bash
journalctl -u record-preview --since yesterday | tail
sqlite3 /var/lib/0dte/preview/eventlog.db "SELECT at, kind, detail FROM recorder_events ORDER BY id;"
sqlite3 /var/lib/0dte/preview/eventlog.db "SELECT COUNT(*), COUNT(DISTINCT con_id) FROM quotes;"
sqlite3 /var/lib/0dte/preview/eventlog.db "SELECT data_type, COUNT(*) FROM quotes GROUP BY data_type;"
du -h /var/lib/0dte/preview/
```

What good looks like:

- events run `started` → `contracts` → `subscribed` → `band` (placed, then moved as SPY moved) → `stopped`;
- every quote has `data_type` 1 (real-time);
- no `failed` rows; if there are, the detail says why, and a restart row follows;
- the disk use tells you how fast it will grow.

Send me the event rows and the counts, and I will check them.

## 7. Later: shadow nights, then paper trading nights

**Shadow nights** (`shadow.py`) replace the recorder on the same timer once the config is filled in completely and
the bar settings are in `agent/profile.yaml`: change `record.py` to `shadow.py --rule-only` (no model, no cost), or to
`shadow.py` once a model is chosen and its API key is in the env file below. They are read-only too, and they also
record the night's quotes. Arm each evening first (`arm.py`).

**The env file** holds the model's API key, outside the repository and readable only by your user:

```bash
mkdir -p ~/.config/0dte && touch ~/.config/0dte/preview.env && chmod 600 ~/.config/0dte/preview.env
nano ~/.config/0dte/preview.env      # one line, e.g.  ANTHROPIC_API_KEY=...  (or the key your profile's
                                     # api_key_env names)
```

and in the `[Service]` section of the unit that runs `shadow.py` or `run.py`, one more line:

```ini
EnvironmentFile=/home/<your user>/.config/0dte/preview.env
```

**Paper trading nights** (`run.py` with `watchdog.py`) come only after the paper account exists and the paper checks
in `docs/ARCHITECTURE.md` §3 pass. Run them once, during the US session, with the gateway's Read-Only API off:

```bash
.venv/bin/python paper_check.py --env preview --contracts <n> --closeout-after-minutes <m> --stop-test
```

`--contracts` 2 or more also checks the partial-fill resizing. Send the summary it prints to Claude. Then, for the
**paper** gateway only, turn the gateway's Read-Only API setting off and fill in `gateway.order_client_id`.

A paper night is three services on timers, all on New York time. The engine records the night's quotes itself, on the
recorder's client ID, so **disable the recorder's timer** first (`sudo systemctl disable --now record-preview.timer`;
the same goes for a shadow unit). Arming stays yours: run `arm.py --env preview` each evening before the timers fire;
an unarmed night is no session.

`/etc/systemd/system/watchdog-preview.service`: its own client ID; it flattens and halts if the engine goes quiet,
and exits by itself at the close.

```ini
[Unit]
Description=0DTE workbench watchdog (preview, paper)
After=network-online.target

[Service]
User=<your user>
WorkingDirectory=/home/<your user>/0dte-workbench
ExecStart=/home/<your user>/0dte-workbench/.venv/bin/python watchdog.py --env preview
Restart=on-failure
RestartSec=30
```

`/etc/systemd/system/engine-preview.service`: no `Restart=` (a restarted engine flattens and halts; it never resumes,
so a crash loop is pointless).

```ini
[Unit]
Description=0DTE workbench engine (preview, paper orders)
After=network-online.target watchdog-preview.service
Wants=watchdog-preview.service

[Service]
User=<your user>
WorkingDirectory=/home/<your user>/0dte-workbench
EnvironmentFile=/home/<your user>/.config/0dte/preview.env
ExecStart=/home/<your user>/0dte-workbench/.venv/bin/python run.py --env preview
```

`/etc/systemd/system/report-preview.service`: the morning report, saved to a file you can read on your phone over
SSH or copy off.

```ini
[Unit]
Description=0DTE workbench morning report (preview)

[Service]
Type=oneshot
User=<your user>
WorkingDirectory=/home/<your user>/0dte-workbench
ExecStart=/home/<your user>/0dte-workbench/.venv/bin/python report.py --env preview
StandardOutput=append:/home/<your user>/0dte-reports/preview.txt
```

Three timers, each like the recorder's (`[Timer]` with `Persistent=false`, `[Install]` `WantedBy=timers.target`),
named after its service, with these `OnCalendar=` lines:

| Timer | `OnCalendar=` | Why |
|---|---|---|
| `watchdog-preview.timer` | `Mon..Fri <HH:MM> America/New_York` | a minute before the engine, so it is watching from the first order |
| `engine-preview.timer` | `Mon..Fri <HH:MM> America/New_York` | after the gateway's daily restart and before `data.record_from` |
| `report-preview.timer` | `Mon..Fri 16:20 America/New_York` | after the close (an early close is earlier, so this is always after it) |

```bash
mkdir -p ~/0dte-reports
sudo systemctl daemon-reload
sudo systemctl enable --now watchdog-preview.timer engine-preview.timer report-preview.timer
systemctl list-timers '*-preview.timer'
```

Each morning: `tail -n 80 ~/0dte-reports/preview.txt`, and `journalctl -u engine-preview -u watchdog-preview --since
yesterday` if anything looks wrong.

## Safety notes

- The recorder and shadow nights cannot place orders: the code connects read-only, and the gateway's read-only
  API is on. Turn it off only on the paper gateway, and only for paper trading nights.
- Keep your **live** login off this server until Prod is built and a release has passed `docs/PROMOTION.md`.
- Credentials stay in files outside the repository, readable only by your user. Never commit them, or your
  account number.
