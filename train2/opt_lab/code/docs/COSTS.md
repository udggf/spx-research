# What the project costs

As of 2026-10-29. All amounts in US dollars. **Every price here is an estimate to confirm before paying:** the
Claude prices come from Anthropic's model table as cached on 2026-10-06; the others come from web searches on
2026-10-29, mostly third-party pages, because the vendors' own pages could not be opened from this session. Sources
are at the end.

## 0. The owner's budget: A$200 a month, from 13 November 2026

The owner's limit for the whole project (owner, 2026-10-30): **A$200 a month, starting 13 November 2026**, about
**US$130** at 0.65 US dollars to the Australian dollar [check the day's rate]. The owner spends on AI testing only
where it is necessary. How the project fits inside it, using the estimates below:

| Monthly, before any live trade | US$ | A$ (at 0.65) |
|---|---|---|
| Server: none (your own computer records), or the cheapest US East plan | 0–30 | 0–46 |
| IBKR real-time data, shared to paper (perhaps already paid for your SPX trading) | 4.50–14.50 | 7–22 |
| AI: rule-only nights | 0 | 0 |
| AI: one cheap model every minute, every trading night (about 22 a month) | about 3.50 | about 5 |
| **Total, lean** | **about 5–50** | **about 7–75** |

That leaves room under A$200 without touching it. What would break it: Sonnet 5.5 every minute on every night (about
US$70, A$110, a month on its own) or Opus 5.5 (about US$140, A$215). The nightly spend cap is the guard: the most the
AI can cost in a month is the cap times about 22 trading nights, so a cap of US$1 a night bounds the AI at about US$22
(A$34) a month, whatever happens. The bench has its own budget per run.

Not part of this budget: once (and only if) a release goes live, commissions of about US$2.75 per one-lot spread round
trip are paid from the trading account (§5); the scorecard already counts them against the strategy.

## 1. By phase

| Phase | What is running | Monthly estimate |
|---|---|---|
| **1. Recording** (now) | the Preview server, IBKR market data | **about $20–45** |
| **2. Building and research** | as above, plus historical options data and research runs of the agent | **$20–45**, plus data (**$0–200 a month**) and research runs (**one-off, from tens to hundreds of dollars**, §4) |
| **3. Preview nights** (the agent trading paper) | as above, plus the AI model every decision | **$25–50 plus the AI bill: from under $10 to several hundred dollars a month**, set by the model and how often it decides (§3) |
| **4. Prod** (live, after a release passes `PROMOTION.md`) | as above, plus the live login's data and the cost of each real trade | **phase 3 plus about $15 a month, plus about $2.75 per one-lot spread traded** (§5) |

Prod stays idle, and costs nothing, until a release passes.

## 2. Fixed monthly costs

| Item | Estimate | Notes |
|---|---|---|
| Cloud server, US East, 2 vCPU / 4 GB | **$5–30** | Hetzner is cheapest at about $5, if its small plans are offered in its US region [check]; DigitalOcean and Linode about $18–24; AWS more. One server can hold both environments' containers; a separate Prod server would add the same again. |
| Disk for recordings | **under $10** for a year of nights | Estimate: 0.5–4 million quote rows a night (23–43 streams × 1–4 updates a second × 6.5 hours), about 45–350 MB a night, 11–90 GB a year. Measure after the first night (`du -h`, guide §6). |
| Backups of the recordings | **about $1–2** | Object storage at a few cents per GB-month. |
| IBKR real-time data on the live login, shared to paper | **$14.50** ($10 + $4.50) | "US Securities Snapshot and Futures Value Bundle" $10, **waived in any month the account pays at least $30 in commissions**; "US Equity and Options Add-On Streaming Bundle" $4.50, which covers NYSE Arca (SPY) and OPRA (options). Non-professional prices. [check] |
| IBKR data on a second live login, for Prod | **about $14.50** (phase 4 only) | Market data is billed per login [check]; the paper login shares the live one's for free. |
| IBKR paper account, TWS API, IB Gateway, IBC, `ib_async`, `exchange_calendars` | **free** | |
| GitHub private repository, Tailscale for one person, the Fed and BLS event calendars | **free** | |

If IBKR's quote-line limit is ever too small for the strike band, extra lines cost money ("Quote Booster") [check]. The
recorder refuses to start rather than go over the limit, so keep the band inside it.

## 3. The AI model: the cost that depends on your choices

The agent is called once per decision interval, and every call is billed per token by Anthropic's API. Two
numbers decide the bill, and both are yours to set (`SPEC.md` §16, "Agent model, prompt and decision interval (after
cost estimate)"; this page is that estimate):

- **the model**, and
- **the decision interval**: how often the agent is asked.

**Assumptions per call** (to be measured in M5): about 6,000 tokens of fixed instructions, playbook and limits, read
from Anthropic's prompt cache; about 2,000 tokens of fresh market data; 300–1,500 tokens out, counting the model's
thinking. A session is 6.5 hours, and a month has about 21 sessions.

**Asked every 60 seconds** (390 calls a night):

| Model | Per call | Per night | Per month |
|---|---|---|---|
| Claude Haiku 5.5 | $0.0004–0.001 | $0.16–0.39 | **$3–8** |
| Claude Sonnet 5.5 | $0.008–0.020 | $3.20–7.90 | **$67–165** |
| Claude Opus 5.5 | $0.015–0.039 | $5.90–15.30 | **$125–320** |
| Claude Fable 5.1 | $0.037–0.097 | $14.20–37.60 | **$300–790** |

Asked every 5 minutes: divide by 5. Every 15 seconds: multiply by 4. The cache writes (once a night, and again after
any pause longer than five minutes) add cents a night.

Prices used, per million tokens (input / output / cache read): Haiku 5.5 $0.10 / $0.50 / about $0.01;
Sonnet 5.5 $2 / $10 / $0.20; Opus 5.5 $4 / $20 / $0.20; Fable 5.1 $10 / $50 / $0.25. A cache write costs 1.25 times
the input price on the five-minute cache.

### How many calls

One decision is one call: the agent answers once, with no tool loop, and a late or malformed answer is not retried
(it means no entry, `SPEC.md` §6). So the number of calls is set by the schedule alone. The session runs 390
minutes (09:30–16:00 ET, 12:30–7:00 am in Brisbane after 1 November), about 21 sessions a month.

| Asked every | Calls a night | Calls a month | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 | Fable 5.1 |
|---|---|---|---|---|---|---|
| 15 s | 1,560 | 32,760 | $13 | $432 | $826 | $2,015 |
| 30 s | 780 | 16,380 | $7 | $216 | $413 | $1,007 |
| 1 min | 390 | 8,190 | $3 | $108 | $206 | $504 |
| 2 min | 195 | 4,095 | $2 | $54 | $103 | $252 |
| 5 min | 78 | 1,638 | $1 | $22 | $41 | $101 |
| 15 min | 26 | 546 | $0.22 | $7 | $14 | $34 |

Monthly cost, mid case: 6,000 cached + 2,000 fresh tokens in, and 300 tokens out for Haiku (thinking off) or 800
for the others (thinking included). Per call: Haiku $0.0004, Sonnet $0.013, Opus $0.025, Fable $0.062.

**Asking only when needed** cuts this further, because the agent has nothing to decide when it is flat after the
entry cut-off, past the trade limit, or halted. For example, every 5 minutes while flat in a 315-minute entry window
and every minute during 60 minutes with a trade open is about 123 calls a night, 2,600 a month: Haiku $1,
Sonnet $34, Opus $65, Fable $159. The windows and intervals are the owner's numbers, set in M5.

Try other schedules in the calculator: https://claude.ai/artifact/WCdi5Gv1wBDoX3iEzd9gCG (private to the
owner's Claude account).

What brings the bill down:

- **Planning ahead.** The approved conditional entries ("enter if SPY trades above X before HH:MM") let code act on
  every quote between calls, so the agent does not need to be asked as often.
- **Prompt caching.** The fixed part of the prompt goes first and is read from the cache at a fraction of the price.
  It is part of the M5 design.
- **The model.** Haiku costs about a twentieth of Sonnet. Whether it decides as well is unknown until it is measured
  on recorded nights in M5. The choice is yours, and the promotion test applies whatever model you pick.

Other providers (Qwen, DeepSeek, OpenAI, Gemini) are compared in `research/AI_MODELS_2026-10-29.md`: at the cheap
end every provider costs a few dollars a month.

**The API is billed separately from your Claude plan.** The agent needs an Anthropic API account (the Claude
Console) with its own billing; the Claude plan you use with Claude Code does not cover it. Set a monthly spend
limit or alert in the Console before the first Preview night [check where the Console offers it]. If the account
runs on prepaid credits with auto-reload off, it cannot spend more than what was loaded [check].

**Why the agent does not run on the Claude subscription** (owner's question, 2026-10-29). Running the agent through
`claude -p` on the subscription is technically possible, but:

- Anthropic's terms say subscription sign-in "is designed to support ordinary use of Claude Code", that the plans'
  usage limits "assume ordinary, individual usage", and that developers building with Claude "should use API key
  authentication" (Claude Code docs, *Legal and compliance*). A bot calling every minute through the US night is
  not ordinary use, and Anthropic may enforce "without prior notice": the same account carries your Claude Code
  and the dashboard's 复盘 assistant.
- The subscription's five-hour and weekly limits are shared with your own Claude use. A night of calls can run out
  mid-session (the agent stops answering, and the bot fails closed), and leave less for building in the day.
- Each `claude -p` call starts a coding agent with its own long instructions: seconds slower than a direct API
  call, and its built-in prompt changes with every Claude Code update, so a release cannot pin it.
- Claude Code has shell and file tools. Running it on the trading server would put an AI with tools next to the
  gateway, against rule 1 (no AI output reaches IBKR); the API call has no tools at all.
- Anthropic announced, for 15 June 2026, moving `claude -p` and Agent SDK use off the plans' limits into a monthly
  credit billed at API rates. Most reports say it was paused, and its status is unclear [check]; if it returns,
  the subscription saves nothing for this.

The subscription stays the right tool for building, reviewing and the research conversations; the bot's calls go
through the API, kept small by the model, the interval, prepaid credits and the nightly cap (§6).

## 4. Research and replay runs

Testing an AI model on recorded nights costs the same as running it live, once per night and per model or prompt
tried; replaying answers already logged costs nothing, and fixed rules cost nothing to test. At the measured size of a
call (about 2,000 tokens, §6a): a cheap model (Haiku 5.5, Qwen Flash, GPT-5 nano) is about US$0.11–0.16 a night at one
call a minute, Sonnet 5.5 about US$3.24, Opus 5.5 about US$6.48. So 10 nights on three cheap models is about US$4; the
same 10 nights on Sonnet about US$32. (An earlier version of this page assumed 8,000 tokens a call and the Batch API;
both were wrong for this project.)

Historical options data (`research/DATA_VENDORS_2026-10-29.md`): **$0 for a first sample** with Databento's $125 free
credit (the owner's portal priced a month of SPY options at one quote a minute, CBBO-1m, at $18.19 on 30 October;
import: `guides/DATABENTO_SAMPLE.md`), then roughly **$40–200 a month** for a plan, or a one-off usage-based pull. Nothing is bought until you
decide.

## 5. Per trade, once Prod is live

| Item | Estimate | Notes |
|---|---|---|
| IBKR commission | **$0.65 per contract** (Fixed), or $0.15–0.65 (Tiered) | One one-lot debit spread is four contracts: two legs opened, two closed (rule 7 always closes). **About $2.60 a round trip.** [check the minimum per order] |
| Exchange, clearing and regulatory fees | **a few cents per contract** | OCC clearing about $0.025 a contract, plus small exchange and regulatory fees. |
| Bid-ask spread | **often more than the commission** | Paying the ask and selling at the bid. The promotion test already counts it (`PROMOTION.md` part C). |
| Exercise and assignment | no commission | Flattening before the bell avoids it altogether. |

So a one-lot spread costs **about $2.75 a round trip** in commissions and fees, before the spread. One trade a night is
about $58 a month per contract traded. Preview's paper commissions are simulated and cost nothing.

## 6. The lean path

Nothing has been spent yet: costs start when the server is rented and the data is subscribed. Kept lean, the
project runs at **about $15–50 a month** until the first live trade:

| Item | Lean choice | Monthly |
|---|---|---|
| Server | the cheapest US East plan that fits (Hetzner, if offered there) | about $5 |
| IBKR data | the $10 bundle is waived in months your live account pays $30 in commissions | $4.50–14.50 |
| Historical options data | Databento's free credit for a sample; no plan until the bench needs one | $0 |
| Research | fixed rules first (free), on SPY bars from IBKR (free with the data) and our own recordings | $0 |
| The agent on paper | Haiku 5.5 at 60 seconds ($3–8), or Sonnet 5.5 every 5 minutes ($13–33) | $3–33 |

Cheaper still, while nothing trades: run the recorder on your own computer left on overnight instead of a server
($0, but it must stay awake through the US session), and check whether your IBKR account already pays for
real-time US equity and options data for your own SPX trading, in which case sharing it to paper adds nothing.
Testing never uses trading money: the paper account's money is simulated. Real money is used only after a release
passes `PROMOTION.md`, at minimum size, and only if you choose to.

Built in M5: **a spend cap per night**, `agent.max_spend_per_night_usd` in your config. When the night's agent bill
reaches it, the agent is no longer called; open positions keep their broker-held stops and targets, and no new
entries are made. Each call's cost is worked out from the token prices in `agent/profile.yaml` and logged with it.
The promotion test also compares the agent with a fixed rule that costs nothing to run: if the rule does as well,
the agent is not worth its bill.

## 6a. Testing on a small budget: what the AI credits cost (2026-10-30)

The owner's question: how much will the testing alone cost in API credits? Measured from the code, each call sends
about 2,000 tokens and the answer is about 130 tokens plus the model's thinking; the figures below allow 500 back. A
night's calls depend on your interval and your entry window; the table takes a 6-hour window, for illustration.

| Per night, 6-hour window | Every minute (360 calls) | Every 5 minutes (72 calls) |
|---|---|---|
| GPT-5 nano | $0.11 | $0.02 |
| Qwen Flash | $0.14 | $0.03 |
| Claude Haiku 5.5 | $0.16 | $0.03 |
| DeepSeek chat | $0.15–0.39 | $0.03–0.08 |
| Claude Sonnet 5.5 | $3.24 | $0.65 |
| Claude Opus 5.5 | $6.48 | $1.30 |

**Free, no AI credits at all:** recording nights, shadow nights with `--rule-only`, replays with `--rule-only` or
of answers already logged (a night is paid for once, then replayed for nothing), bench runs of rule candidates, the
paper checks.

**The cheapest path to promotion, with a cheap model every minute:**

| Step | AI credits |
|---|---|
| Record nights; shadow and bench with the rules | $0 |
| One cheap model in shadow on 10 live nights | about $1.50 |
| Bench: three cheap models (Haiku, Qwen Flash, GPT-5 nano) on 10 recorded nights | about $4 (under $1 at every 5 minutes) |
| 40 paper nights with the cheap model that wins | about $6.50 |
| **Total** | **about $12** |

The same path with Sonnet 5.5 in shadow and on paper is about $165, with Opus 5.5 about $330: try a dearer model only once a cheap one has
shown something on the bench.

Two hard stops keep a mistake from costing more: `agent.max_spend_per_night_usd` in your config (no more calls that
night once reached) and `budget_usd` in the bench spec (no more fresh answers that run). The first nights' morning
reports list each call's real cost, so the estimate is replaced by the bill within a night or two. One unknown: a
model that thinks at length writes far more than 500 tokens back, which can double or triple these figures; the caps
hold either way.

**Free AI, where possible** (owner, 2026-10-30): the rules cost nothing; Groq's and OpenRouter's free tiers and
Google's Gemini free tier allow a limited number of calls a day, which sets how often the agent can be asked (about
every 5 minutes on Groq's free Qwen); a Qwen run on your own computer costs nothing per call but needs a capable
machine. Details and trade-offs: `docs/research/AI_MODELS_2026-10-29.md`, "Free options". Alibaba's Model Studio has
also given new accounts a free token allowance [check].

## 7. Not costs, but money at risk

- **The Prod account's trading capital.** It is capped per night by your daily loss stop, per trade by your max loss
  per trade, and starts at minimum size (`SPEC.md` §14).
- **Your own time:** the weekly IBKR login approval, arming each evening, the morning report.

Tax treatment and accounting are not covered here.

## Sources

- Claude model prices: Anthropic's model table in the Claude API reference, cached 2026-10-06; confirm at
  [the Claude pricing page](https://www.anthropic.com/pricing).
- IBKR market data: [IBKR market data pricing](https://interactivebrokers.com/en/index.php?f=14193);
  [IBKR Knowledge Base: subscription considerations for US market data (non-professionals)](https://ibkb.interactivebrokers.com/fr/node/2840);
  [IBKR API cost, itemised (PickMyTrade)](https://blog.pickmytrade.io/ibkr-api-cost-every-charge-itemised-2026.md).
- IBKR commissions: [IBKR options commissions](https://www.interactivebrokers.com/en/pricing/commissions-options.php);
  [Interactive Brokers review 2026 (InvestorMint)](https://investormint.com/software-tools/interactive-brokers-review-2026-3).
- Servers: [Best cheap VPS for developers 2026 (DeployHandbook)](https://deployhandbook.com/best/cheap-vps-hosting);
  [Cloud VPS comparison, June 2026 (API Calculators)](https://apicalculators.com/cloud-vps-comparison);
  [2026 VPS price comparison (VPSSOS)](https://vpssos.com/how-much-do-1-vcpu2gb-2-vcpu-4gb-and-4-vcpu-8gb-servers-cost/);
  [Linode 4GB (Holori calculator)](https://calculator.holori.com/linode/vm/g6-standard-2).
- Historical options data: see the sources in `research/DATA_VENDORS_2026-10-29.md`.
