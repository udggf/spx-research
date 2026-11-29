# Layer 5 - the owner's reversal rule traded with 0DTE options (written 22 Nov 2026 BEFORE running; owner "go")
Rule: as layer58_owner.py (confidential, local only). Bearish signal -> buy a put; bullish -> buy a call.

## Option data (unit check done 22 Nov)
- Columns a0-a5 of colab_kit\spx_all_1m_0to30dte_2022_2025.parquet, built by colab_kit\export_all_1m_0to30dte.py from REAL SPY 0DTE
  1-minute option trade prices.
  - Strike: the one nearest SPY (ATM). Entry: the option price one minute after the signal minute. Entries below $0.12 are skipped.
  - a0 / a1: exit 5 minutes later. a2 / a3: up to 20 minutes, take profit +25% / stop -20%. a4 / a5: up to 60 minutes, +50% / -25%.
  - No position after 15:45.
  - Value = (exit - entry) x 1000 - 23.20, i.e. dollars for 10 contracts after $2.32 per contract of costs.
- Correction: anatomy_build.py also took a further $2 per contract (opt_* = value / 10 - 2). Here the value is used as built, divided by
  10 = dollars per contract. A second line adds the extra $2 to show the effect of a wider spread.
- Prices are last trades, not bid / ask.
- Available only from 2022. 2024-25 are locked and not read, so the only years are 2022 and 2023 (0DTE every day only from late 2022).

## Test (2022-2023 only: this is a CONFIRM-period description, not a design / confirm test)
- For every signal with an option value: mean $ per contract, win rate, t, per year, for each of the three exits.
- Compared with SPY shares on the same signals: 50 shares (about the delta of one ATM contract), exits at 5 / 20 / 60 minutes and 30
  minutes (the owner's best), $0.0045 per share per side.
- PASS (options worth using for this rule) needs:
  - option mean > 0 with t >= 2 over 2022-23;
  - > 0 in both years;
  - above the shares result on the same signals.
- Even a PASS would need the 2024-25 check before any use, because there is no design period.
