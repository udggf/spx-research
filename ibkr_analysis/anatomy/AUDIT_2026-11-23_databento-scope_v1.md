# Audit: Antigravity's Databento scope (Claude, 23 Nov 2026, 15:55 AEST)
**Files audited:**
- `SCOPE_DATABENTO_SPY_QUOTES_2026-11-23_v1.md` (sha 697beb87)
- `databento_spy_quote_scope_v1.py` (sha ade62c58)

**Verdict:**
- **The free cost estimate is SAFE to run** once the owner has an account and key.
- **NOT READY for any data pull.** There is no download code yet, and the design has 4 must-fixes before a pre-registration.

## 1. Safety (all PASS)
| Check | Result |
|---|---|
| Spending path | **None exists.** `main()` has only `--self-test` and `--estimate-only`; with no flag it runs the self-test. The docstring and section 3 mention `--download --confirm-spend --max-usd`, but that code does not exist. This is safer, but any pull needs a separate script, audited before it runs. |
| API key | Read only from the environment variable `DATABENTO_API_KEY`. Never printed. Never written: the output JSON holds request specs and sizes only. |
| Holdout seal | Every request ends at `2024-01-01T00:00:00Z`. Databento's end is exclusive, so the last NY date is 2023-12-31. The 2024-25 lockbox and the Massive holdout are never requested. |
| Estimate calls | Only `metadata.get_billable_size` and `metadata.get_cost`. Databento's docs say metadata calls are free. |
| OPRA | A one-day probe (15 Jun 2023), for the estimate only. |
| Offline self-test | Ran here: 4 / 4 PASS. Seal refusals, the OFI arithmetic, trade signing, and the imbalance snapshot ignoring messages after 15:50:02. |

## 2. Claims checked
| Claim | Status |
|---|---|
| $125 free credit for new accounts; historical data billed by size; metadata free | **Confirmed** (Databento FAQ and metered-pricing docs). The 6-month expiry comes from a 2023 notice; check the portal. |
| "Step 1 $0.00" (account creation) | **True for charges**, but Databento asks for a **payment card at sign-up** (their blog). Billing starts only once usage passes the credit. This is the owner's decision. |
| "Verified start date 2018-05-01" for the Arca / NYSE / Nasdaq imbalance and quote data | **Not confirmed.** The docs I found state no start date. Section 3 says the script calls `get_dataset_range`, but it does not. |
| "Q1 + Q2a + Q2b close window about $15-60" | **Not confirmed (a guess).** The code prices **full days** (opening-auction messages, all-day 1-second quotes, every SPY trade in `tbbo`), not the 15:40-16:00 window. `tbbo` for SPY over 5.7 years may be far above $125. |
| M-Q1 "honest expected out-of-sample AUC 0.59-0.66" | **A prior, not evidence** (see section 4). |

## 3. Must-fix before any pull or pre-registration (for Antigravity)
- **M1 Date ranges:** call the free `metadata.get_dataset_range` for each dataset and print the real start. Also run the free `symbology.resolve` for every basket symbol (`BRK.B`, `GOOG` / `GOOGL`), and report any name that is not listed for the whole 2018-05..2023-12 window.
- **M2 Close-window estimate:** price the 15:40-16:00 ET window (imbalance, `bbo-1s`) per day, or a 20-day sample scaled up. The full-day figure alone gives the wrong budget. Keep `tbbo` out of the first pull.
- **M3 Basket look-ahead (the important one):** the 45 names were picked as today's mega-caps (NVDA, TSLA, AVGO, AMD, META, NFLX, COST). That is the same trap as the tennis top-25-by-volume filter: choosing with information from after the test period. Fix it with one of:
  - the largest S&P 500 names by market cap on 2018-04-30, fixed in advance; or
  - price every NYSE and Nasdaq symbol's closing imbalance and sum over the index members of each day.
- **M4 Snapshot bug:** `compute_imbalance_snapshot` uses `groupby(...).last()`, which takes the last non-missing value per column. If a field is blank on the newest message, one row can mix fields from different messages. Use the last message per (date, symbol) (`drop_duplicates(keep="last")` after sorting), and add a self-test with a blank field.

## 4. Pre-registration points (owner's bar)
- **P1 Latency:** decide at 15:50:02 and fill at 15:50:05 is not retail-realistic (a VPS or laptop through IBKR). The owner's 0.60 bar should be judged at the delayed entry (15:50:30 decision, quote at 15:50:33), with 15:50:05 reported for information only. In the scope this is a "kill test"; make it the headline.
- **P2 Big-imbalance days:** if the "|imbalance| > median" subset is scored, pre-register it as its own head and count it in the ledger. Never pick it after seeing results.
- **P3 Sample size:** about 1,420 days per checkpoint, so the AUC standard error is about 0.015. An AUC >= 0.60 with the 97.5% lower end > 0.55 needs a clear signal. The 6-block CPCV (2018 = 8 months) is fine.
- **P4 Ledger:** each head and checkpoint counts. The closing times overlap with C2f's "flow predicts direction into the close", so report M-Q1 with and without the C2f flow inputs.

## 5. Claude's prior (stated before any data)
- **Claude's prior:** M-Q1 AUC 0.53-0.58 at a 30-second delay.
- **Reason:** closing imbalances are public at 15:50:00. Every fast trader watches them, and S&P futures trade until 16:15, so SPY's price moves within seconds. Part of the indicated move is already in the price by 15:50:30.
- **Why it is still the best paid-data idea:** it is mandatory, disclosed order flow, which is the kind of input that added direction information here (L3f), and the first pull is small.
- **Plausibility:** 0.60 is possible but not likely.

## 6. Owner steps, if they want the free estimate
1. **Account:** the owner creates the Databento account and the API key themselves; it needs a card on file. Claude does not create accounts or handle keys.
2. **Package:** `databento` is not installed on the laptop (`py -3.14`) or on train2 (`~/mm/venv`, Python 3.12). Installing it from PyPI needs the owner's yes. Recommended place: train2, where any later pull would run.
3. **Run:** the owner types the key into their own shell session only. Not in chat and not in a file; it ends when the session closes. Then they run `--estimate-only`. The estimate costs $0.
4. **Pull:** any pull, even inside the free credit, is a separate owner decision, after M1-M4 are fixed, a pre-registration exists, and a download script is audited.

**Sources:**
- https://databento.com/docs/faqs/usage-pricing-and-data-credits
- https://databento.com/docs/api-historical/basics/metered-pricing
- https://databento.com/blog/why-payment-information-required
- https://databento.com/docs/datasets/arcx-pillar
