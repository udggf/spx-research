# spx-research

Private research on short-term SPY / SPX direction, 0DTE options, Mag 7 and a few index-futures side lines.
**Research and paper only:** nothing here places orders or touches a brokerage account.
Weather and crypto prediction-market work lives in a separate repo (`udggf/weatherbot`).

## What is in this repo, and what is not

Code, notes, every prereg / decision file and the small result files behind them are committed (`.py .md .sh .bat .ps1 .ipynb .out .txt`, plus `FROZEN_*` / summary / results / report / verdict JSON; see `.gitignore`, which is a whitelist).
These stay on the laptop and are never pushed:

- **Market data:** `databento/` (SPY option chain, 1-minute quotes), `market_data/`, `bench/`, `two_tier` data files, moomoo minute bars.
- **The owner's raw trade records and strategy text:** IBKR / moomoo records, trade CSVs, per-fill reports, `trading_strategy_v1.txt`, `STRATEGY_V*`, `spx_v3_bots.py`.
  (Scripts and prereg files that analyse his trades are committed; the records themselves are not.)
- **Keys:** every `*key*`, `*LOCAL_ONLY*`, token or `.env` file. That includes the answer keys of the replay desks.
- **Backups and apps:** `backup/`, `train_server_backup/`, `preview/`, `Bionic/` and virtual environments.

The heavy jobs (downloads, long tests) run on the training server, `train2`, not on the laptop. `train2/` here is a copy of that server's SPY / SPX code, notes and small results (29 Nov 2026), folder for folder (`~/mm`, `~/fwd*`, `~/opt0dte*`, `~/opt_lab`, `~/spxopt`, `~/spy_*`, `~/stage2_bundle` and others); its data stays on the server.

## Layout

| Folder | What it holds |
|---|---|
| `ibkr_analysis/anatomy/` | The main SPY / SPX work: trade-anatomy layers, the dip-buy rule, 0DTE option tests on real quotes, the bots that copy the owner's chart reading (v2, v3, v3.1, v3.2), Nison candle screens, pre-registrations, audits and Antigravity prompts |
| `ibkr_analysis/anatomy/pages/` | Builders for the replay-desk, SPX-desk and Bot Check pages |
| `ibkr_analysis/anatomy/research/`, `book_extracts/`, `book_skills/`, `.claude/skills/` | Notes from trading and options books (Nison, Augen, McMillan, Passarelli and others) |
| `ibkr_analysis/paper_bots/` | Builders for the desk and Bot Check data, plus the paper-bot scoreboard |
| `ibkr_analysis/spy_bt/`, `guardrails/`, `paper_test/`, `ticker_exit_test/` | Earlier SPY back-tests and the layer protocols |
| `two_tier/` | SPY data audits and the two-tier screens (19 Nov 2026) |
| `mag7/` | Mag 7 cross-section and earnings-run-up tests |
| `kospi/`, `n225/`, `mes/` | Side lines: KOSPI 200, Nikkei 225 mini, MES futures |
| `gex_live/` | moomoo GEX recorder, history pull and dashboard (read-only, no orders) |
| `colab_kit/` | Colab / A100 notebooks and builders, plus a crypto perp CTA paper engine |
| `replay_desk/`, `live_replay/`, `crypto_cta_paper/` | Small tools |
| `train2/` | Copy of the training server's SPY / SPX work: Stage 2-6 option tests and GEX runs (`mm/`), forward paper recorders (`fwd*/`), 0DTE labs (`opt0dte*/`, `opt_lab/`) |
| `docs/handovers/` | Handover notes (the 8 Nov 2026 0DTE execution-engine note moved here from weatherbot) |
| `PROMPT_*.md` | Briefs sent to Antigravity / Gemini |

## How the work is done

- **Pre-register before results.** Every test has a `PREREG_*.md`, filed (with an AEST time) before it is run. The result is appended to the same file, pass or fail.
- **Out of sample.** Tests use nested leave-one-out, splits clustered by day, a random-direction or shuffled-label placebo and Benjamini–Hochberg control across many tests. A holdout is opened once.
- **Real option prices.** Options are bought at the ask and sold at the bid, using the latest quote at or before the exit minute. A missing bid counts as **$0** (`max(np.nan_to_num(bid), 0)`), never NaN.
- **Clean candles.** SPY minute candles come from moomoo (from 20 Nov 2018) through `spy_clean_wicks_v1.clean`. The older minute file has bad high / low prints. SPY stands in for SPX where SPX quotes are missing.
- **Frozen means frozen.** Frozen bots (`FROZEN_*.json` and their scorers) are not edited after freezing.
- **Desk answers stay private.** Answers on the unseen desk moments are never peeked at or tuned on.

## Status (29 Nov 2026)

- **Chart-reading copy bot:** the best agreement with the owner is kappa 0.33 (Antigravity hybrid), against a goal of 0.45. The owner is now correcting the frozen v3 bot's calls on the Bot Check page, to fix its wait gate.
- **Single Nison candle patterns:** closed as SPY 15-minute / 1-hour signals.
- **0DTE structures and option selling:** no edge at real spreads. Work has moved to short-term direction.
- **Dip-buy rule:** forward paper only.
