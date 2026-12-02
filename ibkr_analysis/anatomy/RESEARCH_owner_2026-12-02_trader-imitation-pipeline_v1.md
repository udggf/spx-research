# Owner's research, saved as received: "Discretionary Trader Imitation Pipeline" (deep-research output)

**Received:** 19:38 AEST, 2 Dec 2026, uploaded by the owner to the 0DTE session with no words of his own. It answers a prompt asking how to teach a model one trader's entries from a few hundred recorded decisions. The text below the line is unchanged.

**Claim status (Claude, same evening; nothing built or tested):**
| Claim in the document | Status |
|---|---|
| Ranking pairs (his entry against bars he skipped; bot calls he agreed with against ones he rejected) suits a few hundred labels better than classifying each bar | Reasonable and NOT tried here. Earlier attempts classified his calls directly (agreement 0.21 on a scale where 0 is chance). |
| Showing a vision-language model his own earlier charts, notes and rejections at decision time ("retrieval judge") | NOT tried in this form. A chart-encoder model was tried and failed its one-shot test. Needs paid model calls per candidate bar. |
| "Discretionary traders typically agree with their own past selves 65% to 80%" | Unverified here. His own self-agreement was never measured. |
| Targets: 75-80% of his entries inside the top 10% of bars; pairwise score 0.70 | The document's own targets, not evidence. |
| "Optimize agreement with the trader first and trade PnL second" | The weak point for this project. A perfect copy earns only what the calls earn. Measured so far: his choice of moment about +5 cents against random minutes (step zero), his replay entries did not beat random minutes at the early check, and the cost of a trade is 6 to 9 cents. |
| Weekly blind labelling of 25 to 40 charts, and a 30-chart blind re-label | Needs the owner's manual work, which he has said he does not want. |
| The causality tests (future bars corrupted, features and chart must not change) | Sound; the same kind of check the A-line already passed (frozen-future test). |

---

# Discretionary Trader Imitation Pipeline: Technical Specification & Implementation Guide

## 1. Executive Overview & System Architecture

This specification defines an end-to-end, strictly time-causal pipeline for imitating a single discretionary multi-timeframe candlestick trader from a small labeled dataset paired with abundant market history.

The architecture pairs two complementary methods to overcome small-sample overfitting and brittle hand-coded rules:
* **Stage 1 — Pairwise Preference Ranker (Fast Screener):** Converts labeled calls and skipped candles into weighted pairwise comparisons so a heavily regularized tabular ranker discards 90% to 92% of non-setup bars in milliseconds.
* **Stage 2 — Causal Retrieval-Augmented Vision-Language Judge:** Runs only on top-ranked candidate bars, comparing the current multi-timeframe chart against strictly earlier positive analogs, hard-negative rejections, and a distilled grading rubric.

### Mapping Existing Data Assets

| Existing Asset | Stage 1: Preference Ranker | Stage 2: Retrieval Judge |
| :--- | :--- | :--- |
| **Plentiful OHLCV history** | Normalizes multi-timeframe features by trailing volatility/session and supplies non-entry bars around replay trades. | Provides identical chart rendering context and regime filters (volatility bin, session state). |
| **165 single chart decisions** | Builds conviction pairs (`entry` outranks `hold`; high confidence outranks low), weighted down by long hesitation (`seconds_taken`). | Core positive and hold archive: chart snapshots, canonical tags, verbatim typed notes, and timeframes viewed. |
| **130 replay trades** | Pairs each entry minute against skipped candles from the same session (10 to 60 minutes prior) to learn exact timing. | Expands the positive analog bank with live execution context and entry/exit rationales. |
| **40 bot agree/disagree cases** | Highest-signal boundary pairs: agreed bot calls outrank disagreed bot calls, directly suppressing naive false positives. | **Hard-negative bank:** retrieved as look-alike traps the trader explicitly rejected. |
| **30 graded bot explanations** | Optional tie-breaker weights separating textbook entries from marginal ones. | Distilled into the judge's system rubric (5 to 8 disqualifiers) plus good-vs-bad calibration examples. |

### Technology Stack

The pipeline runs in three deterministic modes sharing identical feature and chart-rendering code (`offline_train`, `causal_backtest`, `live_inference`) to eliminate train-serve skew:

| Layer | Technology | Responsibility |
| :--- | :--- | :--- |
| **Storage & Retrieval** | Python 3.11+, DuckDB 2.x LTS | Stores OHLCV history, unified trader archive, fixed `FLOAT[28]` feature vectors, and exact time-causal cosine retrieval (`array_cosine_distance`). |
| **Feature Engine** | `pandas`, `numpy`, `numba` | Builds as-of multi-timeframe candles and ATR/percentile-normalized tabular vectors. |
| **Stage 1 Ranker** | `scikit-learn`, `LightGBM` (optional `TabPFN` / `TabICLv2` check) | Trains pairwise setup rankers and scores every candle close in milliseconds. |
| **Chart Renderer** | `matplotlib` / `mplfinance` (headless `Agg`) | Renders deterministic, pixel-identical multi-timeframe PNGs with zero future-bar padding. |
| **Stage 2 Judge** | OpenAI-compatible VLM API + `Instructor` or `PydanticAI` | Evaluates top candidates against retrieved analogs and rubric with strict Pydantic JSON enforcement. |

### Non-Negotiable Causality Invariants
1. **As-of higher-timeframe synthesis:** At trigger timestamp $T$, every higher-timeframe (HTF) candle must be built dynamically from completed lower-timeframe bars ending at or before $T$. Never join a finalized HTF bar close from a pre-resampled table.
2. **Trailing-only normalization:** Volatility scaling (ATR), rolling percentiles, feature scalers, and Stage 1 percentile gates use strictly trailing windows ending at $T$ (or frozen training-fold statistics).
3. **Embargoed retrieval:** At evaluation or live timestamp $T$, Stage 2 retrieval excludes all archive events occurring after $T - \Delta_{\text{embargo}}$.

### Repository Structure

```text
trader-imitation/
├── configs/
│   ├── features.yaml            # Timeframes, ATR windows, lookbacks, HTF rollover offsets
│   ├── pipeline.yaml            # Gate cutoff K, embargo duration, VLM endpoint settings
│   └── rubric_v1.yaml           # Distilled disqualifiers + calibration examples
├── data/
│   ├── market_archive.duckdb    # Unified 5-table DuckDB database
│   └── rendered_charts/         # Deterministic cached PNGs keyed by snapshot & version
├── src/
│   ├── ingest/                  # Loaders for OHLCV, 165 decisions, 130 replays, 70 bot cases
│   ├── features/
│   │   ├── asof_candles.py      # Anti-leakage HTF bar synthesis
│   │   ├── extractor.py         # 28-feature vector + exact directional mirroring
│   │   └── renderer.py          # Headless pixel-deterministic multi-TF PNG renderer
│   ├── stage1/
│   │   ├── pair_builder.py      # Anchor-normalized, hesitation-weighted pair generator
│   │   ├── ranker.py            # Bradley-Terry L2, shallow LightGBM, TabPFN diagnostic
│   │   └── gate.py              # Trailing rolling percentile gate + cooldown
│   ├── stage2/
│   │   ├── retriever.py         # Time-causal, temporally diverse DuckDB cosine queries
│   │   ├── schemas.py           # Pydantic Stage2Decision contract
│   │   └── judge.py             # Instructor/PydanticAI VLM client + response cache + audit log
│   └── eval/
│       ├── split.py             # Global chronological split + embargo + session clusters
│       ├── metrics.py           # Recall@K, pairwise AUC, Macro-F1, Kappa, Brier score
│       └── ablations.py         # Shuffled-notes, no-hard-negatives, and text-only runners
└── tests/
    ├── test_causality.py        # Proves future OHLCV mutations cannot alter T features or PNG
    └── test_mirroring.py        # Proves price inversion matches long/short feature mirroring
```

---

## 2. Step 1: Data Ingestion, Normalization, and Clock Alignment

Unify raw OHLCV data and all four labeled sources into five normalized DuckDB tables before implementing any feature logic.

### DuckDB Schema

```sql
-- 1. Canonical bar store (keyed strictly by bar CLOSE timestamp in UTC)
CREATE TABLE ohlcv_bars (
    symbol        VARCHAR NOT NULL,
    timeframe     VARCHAR NOT NULL,     -- '1m', '5m', '15m', '1h', '4h', '1d'
    ts_open       TIMESTAMPTZ NOT NULL,
    ts_close      TIMESTAMPTZ NOT NULL,
    open          DOUBLE NOT NULL,
    high          DOUBLE NOT NULL,
    low           DOUBLE NOT NULL,
    close         DOUBLE NOT NULL,
    volume        DOUBLE NOT NULL,
    PRIMARY KEY (symbol, timeframe, ts_close)
);

-- 2. Unified trader archive (165 decisions + 130 replays + 40 bot feedback + future DAgger)
CREATE TABLE trader_events (
    event_id           VARCHAR PRIMARY KEY,
    source_type        VARCHAR NOT NULL, -- 'chart_decision' | 'replay_entry' | 'bot_feedback' | 'dagger_blind'
    session_cluster_id VARCHAR NOT NULL, -- groups same-symbol/same-session events for clean splits
    symbol             VARCHAR NOT NULL,
    decision_ts        TIMESTAMPTZ NOT NULL, -- aligned to trigger bar ts_close (UTC)
    trigger_tf         VARCHAR NOT NULL,
    timeframes_viewed  VARCHAR[] NOT NULL,   -- e.g. ['5m', '15m', '1h']
    action             VARCHAR NOT NULL,     -- 'buy' | 'sell' | 'hold'
    confidence         DOUBLE,               -- normalized to [0.0, 1.0]
    seconds_taken      DOUBLE,               -- hesitation proxy (outliers > 300s set to NULL)
    reason_tags        VARCHAR[],            -- mapped to 15-25 canonical tags
    note               VARCHAR,              -- verbatim typed rationale
    bot_agreed         BOOLEAN,              -- populated for source_type = 'bot_feedback'
    exit_ts            TIMESTAMPTZ,          -- populated for source_type = 'replay_entry'
    exit_reason        VARCHAR
);

-- 3. Graded bot explanations (30 cases used to compile Stage 2 rubric)
CREATE TABLE rubric_cases (
    case_id          VARCHAR PRIMARY KEY,
    event_id         VARCHAR REFERENCES trader_events(event_id),
    decision_ts      TIMESTAMPTZ NOT NULL,
    grade            DOUBLE NOT NULL,        -- normalized [0.0, 1.0]
    bot_explanation  VARCHAR NOT NULL,
    trader_critique  VARCHAR NOT NULL,
    distilled_rules  VARCHAR[]
);

-- 4. Materialized feature vectors and rendered chart pointers
CREATE TABLE feature_snapshots (
    snapshot_id      VARCHAR PRIMARY KEY,
    event_id         VARCHAR,                -- NULL for unlabeled market scan bars
    symbol           VARCHAR NOT NULL,
    ts_close         TIMESTAMPTZ NOT NULL,
    trigger_tf       VARCHAR NOT NULL,
    direction        VARCHAR NOT NULL,       -- 'long' | 'short' (direction-mirrored)
    regime_vol_bin   TINYINT NOT NULL,       -- 0=low, 1=mid, 2=high trailing ATR percentile
    regime_session   VARCHAR NOT NULL,       -- 'asia' | 'london' | 'ny' | 'overlap'
    feat_vec         FLOAT[28] NOT NULL,     -- fixed-size vector for DuckDB cosine distance
    chart_image_path VARCHAR,
    feature_version  VARCHAR NOT NULL,
    renderer_version VARCHAR
);

-- 5. Full audit trail and response cache for backtest evaluation and DAgger review
CREATE TABLE inference_audit_log (
    run_id              VARCHAR NOT NULL,
    snapshot_id         VARCHAR NOT NULL,
    symbol              VARCHAR NOT NULL,
    ts_close            TIMESTAMPTZ NOT NULL,
    direction           VARCHAR NOT NULL,
    stage1_score        DOUBLE NOT NULL,
    stage1_percentile   DOUBLE NOT NULL,
    passed_gate         BOOLEAN NOT NULL,
    retrieved_pos_ids   VARCHAR[],
    retrieved_neg_ids   VARCHAR[],
    vlm_model           VARCHAR,
    prompt_hash         VARCHAR,
    vlm_output_json     JSON,
    final_action        VARCHAR NOT NULL,
    latency_ms          INTEGER,
    created_at          TIMESTAMPTZ DEFAULT current_timestamp
);
```

### Key Implementation Details
1. **Enforce strict UTC `ts_close` alignment:** Convert all timestamps to UTC during ingestion. If a broker feed stamps bars by `ts_open`, compute `ts_close = ts_open + tf_duration` explicitly.
2. **Snap mid-bar replay clicks safely:** If the trader clicked at `10:17:42` on a 5-minute chart, enforce one consistent causal rule:
   * *Bar-close policy (recommended for v1):* Floor to the last completed trigger bar (`10:15:00`) or construct a forming trigger bar cut cleanly at `10:17:00` using 1-minute data. Never snap forward to `10:20:00`, which leaks 2 minutes and 18 seconds of future price movement.
3. **Assign `session_cluster_id`:** Tag all events occurring on the same symbol within the same trading session (or within 4 hours of each other) with the same cluster ID so related events never straddle train/validation boundaries or duplicate inside retrieved analogs.
4. **Canonicalize `reason_tags`, preserve `note`:** Collapse synonymous tags into a fixed vocabulary of 15 to 25 canonical tags (for example, map `liq_grab`, `stop_hunt`, and `sweep` to `liquidity_sweep`). Store verbatim typed notes unmodified for Stage 2.
5. **Normalize `confidence` and clean `seconds_taken`:** Linearly rescale ordinal confidence ratings to $[0.0, 1.0]$. Winsorize `seconds_taken` at the 95th percentile or nullify pauses exceeding 300 seconds (indicating distractions rather than chart hesitation).

### Critical Considerations
* **Mandatory 10-event visual spot-check:** Plot 10 randomly selected ingested rows against raw OHLCV data and compare directly against original replay logs or screenshots. A silent 1-bar shift or daylight saving offset corrupts the entire project.
* **Bar-count indexing over wall-clock windows:** Compute rolling windows (ATR, EMA, swing extremes) over contiguous trading-bar rows rather than calendar intervals so weekends, holidays, and overnight gaps do not shrink effective window lengths.

---

## 3. Step 2: As-Of Multi-Timeframe Synthesis and Causality Testing

Never join a lower-timeframe trigger bar (for example, 5m at `10:15`) with a finalized higher-timeframe candle (`10:00` to `11:00`). Synthesize running intra-bucket HTF bars strictly from completed base bars up to $T$.

### Vectorized As-Of HTF Synthesis (DuckDB SQL)

```sql
WITH base_tagged AS (
    SELECT
        symbol,
        ts_close,
        -- Adjust bucket origin to match the trader's charting platform rollover offset
        date_trunc('hour', ts_open) AS htf_bucket,
        open, high, low, close, volume
    FROM ohlcv_bars
    WHERE timeframe = '5m'
)
SELECT
    symbol,
    ts_close,
    htf_bucket,
    FIRST_VALUE(open) OVER w AS htf_open_asof,
    MAX(high)         OVER w AS htf_high_asof,
    MIN(low)          OVER w AS htf_low_asof,
    close                    AS htf_close_asof,
    SUM(volume)       OVER w AS htf_vol_asof
FROM base_tagged
WINDOW w AS (
    PARTITION BY symbol, htf_bucket
    ORDER BY ts_close
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
);
```

### Zero-Lookahead HTF Indicators
1. Compute recursive HTF indicators (`EMA(20)`, `EMA(50)`, `ATR(14)`) across **strictly completed** prior HTF bars first.
2. Update the active forming HTF candle at timestamp $T$ using `htf_close_asof` via the exact EMA recurrence:
   $$\text{EMA}_{\text{asof}}(T) = \alpha \cdot C_{\text{htf, asof}}(T) + (1 - \alpha) \cdot \text{EMA}_{\text{prev\_completed}}, \quad \alpha = \frac{2}{N + 1}$$

### Mandatory Automated Causality Guard (`tests/test_causality.py`)
Write and pass this test before training any model:
1. Sample 20 random timestamps $T_1, \dots, T_{20}$ spanning multiple sessions and symbols.
2. Compute `feat_vec(T)` and render PNG bytes `chart(T)` on the intact database.
3. Clone the OHLCV slice and corrupt every row strictly after $T$ (`ts_close > T`): multiply all OHLC prices by $10.0$ and randomize volumes.
4. Recompute `feat_vec_mutated(T)` and `chart_mutated(T)`.
5. Assert `np.array_equal(feat_vec, feat_vec_mutated)` and identical SHA-256 hashes for the rendered PNG bytes.

### Critical Considerations
* **Partial-bar HTF volume distortion:** Five minutes into an hourly candle, `htf_vol_asof` represents only $1/12$ of an average hour. Compute volume ratios strictly on the trigger timeframe, or scale `htf_vol_asof` by the elapsed fraction of the HTF bucket.
* **Rollover anchor alignment:** Confirm how the trader's charting platform anchors 4-hour and daily candle boundaries (UTC midnight, NY 17:00 rollover, or exchange RTH open) and parameterize that exact offset in `configs/features.yaml`.

---

## 4. Step 3: 28-Feature Vector Extraction and Directional Mirroring

Cap the tabular vector at **28 continuous features** to match the ~335-label budget and apply **directional mirroring** so both Long and Short setups train one unified ranker with double the effective sample size.

### 28-Dimensional Feature Set

| Group | Count | Feature Definitions (All Strictly Trailing / As-Of $T$) |
| :--- | :---: | :--- |
| **Trigger Candle Geometry** | 6 | Body-to-range ratio; signed body / $\text{ATR}(14)$; upper wick / $\text{ATR}(14)$; lower wick / $\text{ATR}(14)$; close position in bar range $(C - L)/(H - L)$; bar range / $\text{ATR}(14)$. |
| **Short-Term Momentum** | 5 | 3-bar, 8-bar, and 20-bar returns divided by $\text{ATR}(14)$; consecutive same-color candle count; distance from VWAP or $\text{EMA}(20)$ in ATR units. |
| **Local Structure & S/R** | 6 | Distance to trailing 20-bar high and 20-bar low (in ATR); distance to 60-bar swing high and low (in ATR); sweep flag (wick breached 20-bar extreme and closed back inside); bars since last swing extreme. |
| **HTF Alignment (2 Tiers)** | 6 | For HTF-1 ($4\times$ trigger TF) and HTF-2 ($12\times$ trigger TF): $\text{EMA}(20)$ slope / ATR; close position within current as-of HTF bar; price distance vs. HTF $\text{EMA}(50)$ in ATR. |
| **Regime & Session Context** | 5 | Trailing 100-bar ATR percentile rank; relative volume $\text{vol} / \text{median\_vol}(20)$; range compression ratio $\text{ATR}(5)/\text{ATR}(50)$; cyclical session clock ($\sin$, $\cos$ of session minute). |

### Exact Directional Mirroring Rules

Every market bar at timestamp $T$ produces two rows in `feature_snapshots`: `direction = 'long'` (raw) and `direction = 'short'` (mirrored).

| Transform Type | Mathematical Rule | Features Affected |
| :--- | :--- | :--- |
| **Sign Flip** | $x' = -x$ | Signed body/ATR; 3-, 8-, and 20-bar returns/ATR; consecutive same-color count; distance to VWAP/EMA(20); HTF-1 and HTF-2 EMA(20) slopes; price vs. HTF EMA(50). |
| **Pair Swap** | $(a', b') = (b, a)$ | Upper wick/ATR $\leftrightarrow$ lower wick/ATR; distance to 20-bar high $\leftrightarrow$ 20-bar low; distance to 60-bar high $\leftrightarrow$ 60-bar low; upside sweep flag $\leftrightarrow$ downside sweep flag. |
| **Unit Reflection** | $x' = 1.0 - x$ | Close position in trigger bar $(C - L)/(H - L)$; close position in as-of HTF-1 and HTF-2 bars. |
| **Invariant** | $x' = x$ | Bar range/ATR; trailing 100-bar ATR percentile; relative volume; compression ratio $\text{ATR}(5)/\text{ATR}(50)$; cyclical session $\sin$/$\cos$; bars since last swing extreme. |

### Key Implementation Details
1. **Numerical guards:** Add $\epsilon = 10^{-8}$ to every denominator ($H - L$, $\text{ATR}(14)$, $\text{median\_vol}(20)$). Exclude warmup bars before HTF-2 $\text{EMA}(50)$ and $\text{ATR}(50)$ converge.
2. **Fold-strict standardization:** Fit feature means and standard deviations (or median/IQR for heavy-tailed features) exclusively on training-fold data. Apply those frozen parameters to validation/test bars and clip all scaled features to $[-5.0, 5.0]$.
3. **Version stamping:** Hash `configs/features.yaml` into `feature_snapshots.feature_version` and assert version equality before any training or retrieval query.

### Critical Considerations
* **Unit test for mirroring (`tests/test_mirroring.py`):** Invert a synthetic OHLCV series via $P_{\text{inv}} = 2 P_0 - P$ (swapping highs and lows) and assert that extracting `long` features on the inverted series matches extracting `short` features on the original series within floating-point tolerance ($10^{-6}$).
* **Optional directional asymmetry check:** Markets and traders can behave asymmetrically on shorts versus longs. Keep Stage 1 mirrored as the low-variance default, pass directional side as explicit text context to Stage 2, and benchmark side-specific Stage 1 models only after the unified baseline clears its recall gate.
* **Retrieval distance geometry:** Z-scoring and clipping prevent single spiky features from dominating cosine distance in Stage 2. Once Stage 1 converges, optionally test weighting vector dimensions by $\sqrt{|w_i| + 0.1}$ during retrieval so setup-critical features drive analog matching.

---

## 5. Step 4: Chronological Splitting, Embargo, and Self-Agreement Audit

Lock the evaluation protocol before fitting any model so validation insights never bleed into the final holdout.

### Key Implementation Details
1. **Global calendar cutoff:** Sort all labeled events in `trader_events` by `decision_ts` and place $T_{\text{split}}$ at the 75th percentile event timestamp.
2. **Purge / embargo gap:** Set $\Delta_{\text{embargo}}$ at least as wide as the longest rendered HTF chart lookback (minimum 5 trading days for intraday charts up to 4-hour HTF; minimum 20 trading days if daily bars are rendered). Drop all events inside $[T_{\text{split}}, T_{\text{split}} + \Delta_{\text{embargo}}]$ from both training and holdout.
3. **Internal walk-forward CV:** Partition the earliest 75% training block into 3 expanding chronological folds separated by $\Delta_{\text{embargo}}$ and grouped by `session_cluster_id`. Tune regularization $C$, pair weights, and Stage 2 prompts exclusively on these folds; keep the final 25% holdout untouched until all parameters are frozen.
4. **Measure the trader's self-agreement ceiling:** Sample 30 past training-pool charts, render them through the anonymized Stage 2 renderer (no tickers, no dates), randomize order, and have the trader label `buy` / `sell` / `hold` blind. Record raw agreement and Cohen's Kappa.

### Critical Considerations
* **Respect the noise ceiling:** Discretionary traders typically agree with their own past selves 65% to 80% of the time. Optimizing validation accuracy above this empirical ceiling guarantees overfitting; prioritize high-conviction precision instead.
* **Rubric temporal hygiene:** Exclude any of the 30 graded bot explanations timestamped after $T_{\text{split}}$ when compiling `configs/rubric_v1.yaml`.

---

## 6. Step 5: Stage 1 Pairwise Builder, Ranker Training, and Rolling Gate

Stage 1 is a high-recall candidate funnel. Its target is discarding 90% to 92% of dead bars while retaining at least 75% to 80% of unseen trader entries.

### Pairwise Dataset Construction
Generate ordered training pairs $(x_{\text{pos}}, x_{\text{neg}}, w)$ strictly inside each training fold and within matching `direction`:

1. **Replay timing pairs (130 replays, base weight $1.0$):** Pair each `replay_entry` at $T$ with $M = 8$ skipped bars from the same symbol and session in $[T - 60\text{m}, T - 10\text{m}]$, excluding bars within $\pm 2$ bars of any logged entry in that session. Split the 8 negatives into **4 random skipped bars** and **4 active skipped bars** (above-median bar range or near a 20-bar extreme) so Stage 1 cannot exploit a naive volatility shortcut.
2. **Bot boundary pairs (40 agree/disagree cases, base weight $2.0$):** Pair `bot_agreed = TRUE` bars against `bot_agreed = FALSE` bars of the same direction and matching `regime_vol_bin`.
3. **Decision conviction pairs (165 chart decisions):**
   * Active `buy`/`sell` entries outrank `hold` calls in the same `regime_vol_bin` (base weight $1.2$).
   * High-confidence entries outrank low-confidence entries of the same action when $\Delta\text{confidence} \ge 0.25$ (base weight $0.8$).

### Hesitation Decay and Anchor-Count Normalization
Cap any single event at `max_pairs = 8` (preferring same-volatility-bin matches) so one noisy chart cannot dominate the loss via Cartesian expansion, then scale by hesitation speed and anchor frequency:

```python
def hesitation_multiplier(seconds_taken: float | None, p75_seconds: float) -> float:
    if seconds_taken is None or seconds_taken <= p75_seconds:
        return 1.0
    # Smooth decay down to 0.4 for slowest-quartile decisions
    return max(0.4, 1.0 - 0.6 * ((seconds_taken - p75_seconds) / p75_seconds))

def compute_pair_weight(
    base_source_weight: float,
    pos_sec: float | None,
    neg_sec: float | None,
    p75_sec: float,
    pos_pair_count: int,
    neg_pair_count: int,
) -> float:
    w_pos = hesitation_multiplier(pos_sec, p75_sec)
    w_neg = hesitation_multiplier(neg_sec, p75_sec)
    anchor_norm = 0.5 * (pos_pair_count + neg_pair_count)
    return (base_source_weight * w_pos * w_neg) / max(1.0, anchor_norm)
```

### Model Candidates
Benchmark on identical walk-forward folds and deploy the simplest model that clears the recall gate:

1. **Primary (Low-Variance Baseline): L2 Bradley-Terry Linear Ranker**
   * For each pair $(x_{\text{pos}}, x_{\text{neg}}, w)$, create two balanced rows: $d = x_{\text{pos}} - x_{\text{neg}}$ ($y = 1$, weight $w/2$) and $-d$ ($y = 0$, weight $w/2$).
   * Fit `LogisticRegression(fit_intercept=False, penalty="l2", C=C)` sweeping $C \in \{0.01, 0.03, 0.1, 0.3, 1.0\}$.
   * Inference score for any bar $x$: $s(x) = w^\top x$.
2. **Challenger (Non-Linear): Shallow LightGBM Pairwise Ranker**
   * Binary logloss on difference vectors or `objective="lambdarank"` grouped by session/regime.
   * Strict regularization: `max_depth=2`, `num_leaves=4`, `min_child_samples=25`, `colsample_bytree=0.7`, `reg_lambda=15.0`, `learning_rate=0.03`, early stopping on chronological validation fold.
   * Adopt over Bradley-Terry only if it improves walk-forward Recall@Top-10% by at least 3 to 5 percentage points consistently.
3. **Diagnostic Ceiling Check: Zero-Shot Tabular Foundation Model**
   * Run one offline benchmark using `TabPFN` or `TabICLv2` on the pairwise table to test whether meaningful non-linear feature interactions exist before spending engineering time tuning trees.

### Rolling Trailing Percentile Gate (`gate.py`)
* Maintain a trailing ring buffer of the last $N = 2000$ scored bars per `(symbol, trigger_tf, direction)`.
* Compute `stage1_percentile` strictly relative to that trailing buffer.
* Forward bar $T$ to Stage 2 only if $\text{stage1\_percentile} \ge 1.0 - K$ (default $K = 0.08$, top 8% of bars).
* Enforce a 2-to-3 bar per-direction cooldown after any Stage 2 trigger to prevent redundant calls on consecutive candles of the same swing.

### Critical Considerations
* **Never use fixed raw score thresholds:** Regime shifts drift raw scores up or down; trailing percentiles keep Stage 2 call volume stable across volatility regimes.
* **Domain sanity audit of linear weights:** Review the top 10 positive and negative Bradley-Terry coefficients with the trader. If a spurious variable (such as raw time-of-day sine) dominates, check for session sampling bias in the replay logs.
* **Simultaneous long/short triggers:** On extreme two-sided volatility candles where both directions clear the top $K\%$ gate, forward only the side with the higher percentile rank and attach a `two_sided_volatility = True` note in Stage 2 context.

---

## 7. Step 6: Deterministic Renderer, Causal Retrieval, and Stage 2 VLM Judge

### Pixel-Deterministic Chart Renderer (`renderer.py`)
1. Force `matplotlib.use("Agg")`, pin figure size (`12.8 x 7.2` inches at `100 DPI` = `1280 x 720`), fixed font family, and fixed margins.
2. Render 2 to 3 synchronized subplots matching the trader's standard `timeframes_viewed` (e.g., HTF-2, HTF-1, and trigger TF) with fixed bar counts per pane (`30`, `40`, and `60` candles respectively) so visual proportions remain constant.
3. Use a clean high-contrast light background with distinct green/red bodies, crisp wicks, EMA(20), EMA(50), volume subplot, and trailing 20-bar horizontal swing lines.
4. Add a thin vertical dashed marker on the rightmost trigger bar and a subtle background tint behind the forming rightmost candle on HTF-1 and HTF-2 so the VLM distinguishes closed vs. as-of forming candles.
5. Strip calendar dates and ticker symbols from axis labels to eliminate temporal leakage during backtesting and blind reviews.
6. Cache PNGs on disk keyed by `(snapshot_id, feature_version, renderer_version)`.

### Time-Causal, Temporally Diverse DuckDB Retrieval (`retriever.py`)
Exact brute-force cosine search via `array_cosine_distance` executes in under 1 millisecond on hundreds to thousands of archive snapshots with 100% recall and exact causal filtering. If the archive later exceeds ~50,000 rows, attach DuckDB's `vss` extension with an HNSW cosine index (`CREATE INDEX ... USING HNSW (feat_vec) WITH (metric = 'cosine')`) and verify causal predicate pushdown behavior.

Query the Top 20 strictly earlier candidates per polarity, then greedily select **3 positives** and **2 hard negatives** (or 4 and 3) enforcing that no two selected analogs share the same `session_cluster_id` or fall within 4 hours of each other:

```sql
-- Query A: Top 20 strictly earlier positive candidates (post-filtered for temporal diversity)
SELECT
    e.event_id,
    e.session_cluster_id,
    e.decision_ts,
    e.action,
    e.confidence,
    e.reason_tags,
    e.note,
    f.chart_image_path,
    array_cosine_distance(f.feat_vec, $query_vec::FLOAT[28]) AS cos_dist
FROM feature_snapshots f
JOIN trader_events e ON f.event_id = e.event_id
WHERE f.direction = $direction
  AND e.action = $target_action                 -- 'buy' for long, 'sell' for short
  AND (e.source_type != 'bot_feedback' OR e.bot_agreed = TRUE)
  AND e.decision_ts < ($query_ts - $embargo_interval)
  AND abs(f.regime_vol_bin - $query_vol_bin) <= 1
  AND f.feature_version = $feature_version
ORDER BY cos_dist ASC
LIMIT 20;

-- Query B: Top 20 strictly earlier hard-negative candidates (bot disagreements + holds)
SELECT
    e.event_id,
    e.session_cluster_id,
    e.decision_ts,
    e.source_type,
    e.reason_tags,
    e.note,
    f.chart_image_path,
    array_cosine_distance(f.feat_vec, $query_vec::FLOAT[28]) AS cos_dist
FROM feature_snapshots f
JOIN trader_events e ON f.event_id = e.event_id
WHERE f.direction = $direction
  AND (e.action = 'hold' OR (e.source_type = 'bot_feedback' AND e.bot_agreed = FALSE))
  AND e.decision_ts < ($query_ts - $embargo_interval)
  AND abs(f.regime_vol_bin - $query_vol_bin) <= 1
  AND f.feature_version = $feature_version
ORDER BY cos_dist ASC
LIMIT 20;
```

### Rubric Configuration (`configs/rubric_v1.yaml`)
Compile once per training split from training-only rows of `rubric_cases`:

```yaml
rubric_version: "v1.0"
disqualifiers:
  - id: "htf_opposing_level"
    rule: "Reject entry firing directly into an unbroken HTF-1 or HTF-2 opposing swing level with less than 1.0 ATR room."
  - id: "extended_trigger_bar"
    rule: "Reject breakout entries when trigger candle range exceeds 2.2x ATR(14) and closes far from EMA(20)."
  - id: "htf_trend_conflict"
    rule: "Reject counter-trend trigger unless a clear 20-bar liquidity sweep and rejection wick printed on the trigger bar."
  # Add up to 5-8 total concrete visual disqualifiers extracted from the 30 graded cases
calibration_examples:
  high_grade:
    bot_explanation: "<verbatim high-grade explanation>"
    trader_critique: "<why this reasoning matched the trader>"
  low_grade:
    bot_explanation: "<verbatim low-grade explanation>"
    trader_critique: "<exact mistake the bot made>"
```

### VLM Selection, Context Budget, and Pydantic Contract (`schemas.py` & `judge.py`)
Route calls through any OpenAI-compatible vision-language endpoint—either a frontier cloud VLM or a dedicated open VLM (`Qwen2.5-VL-72B-Instruct`, `Qwen2.5-VL-32B-Instruct`, or lower-latency `MiniCPM-V 4.5`). Set `temperature = 0.0` (max `0.1`) and enforce structured output with `Instructor` or `PydanticAI` (`max_retries = 2`), or `Outlines` for local grammar-constrained decoding.

```python
from typing import Literal
from pydantic import BaseModel, Field

class Stage2Decision(BaseModel):
    action: Literal["buy", "sell", "hold"]
    confidence: float = Field(ge=0.0, le=1.0)
    closest_positive_ids: list[str] = Field(min_length=1, max_length=4)
    closest_negative_ids: list[str] = Field(min_length=1, max_length=3)
    disqualifiers_checked: list[str] = Field(
        description="IDs of rubric disqualifiers explicitly inspected on the current chart."
    )
    disqualifiers_triggered: list[str] = Field(
        description="Empty list if setup is clean; non-empty forces hold."
    )
    invalidation_level_desc: str = Field(
        max_length=160,
        description="Concrete price/structure event that invalidates the setup."
    )
    rationale: str = Field(
        max_length=350,
        description="Two concise sentences referencing HTF context, trigger bar, and closest analog."
    )
```

### Prompt Payload Structure and Deterministic Guardrails
1. **Context budget:** Start with **6 total images** to preserve fine candlestick attention: 3 positive analogs (`960 x 540`), 2 hard negatives (`960 x 540`), and 1 current candidate (`1280 x 720`). Benchmark 6 vs. 8 images on walk-forward CV.
2. **Numeric sidecar:** Attach a 4-line text summary alongside every image (`ATR percentile`, `HTF-1/HTF-2 trend alignment`, `trigger body & wick ATR ratios`, `20-bar sweep flag`) to prevent optical misreads of thin wicks.
3. **Payload order:**
   * *System:* Trader style framing, `rubric_v1.yaml` disqualifier checklist, and the high-grade vs. low-grade calibration contrast pair.
   * *User Block 1:* `POSITIVE ANALOG 1..3` images + (`event_id`, `action`, `confidence`, `reason_tags`, `note`, 4-line numeric summary).
   * *User Block 2:* `HARD NEGATIVE 1..2` images + (`event_id`, `REJECTED_BOT_CALL` or `HOLD`, `reason_tags`, `note`, 4-line numeric summary). Placing hard negatives right before the candidate counteracts recency over-triggering.
   * *User Block 3:* `CURRENT CANDIDATE` image + numeric summary + instruction to default to `hold` whenever any disqualifier triggers or hard-negative similarity outweighs positive analogs.
4. **Deterministic disqualifier override:** In Python post-processing, if `len(decision.disqualifiers_triggered) > 0`, override `final_action = "hold"` while logging both raw `vlm_output_json` and `final_action` in `inference_audit_log`.
5. **Content-hash caching:** Cache every Stage 2 response in DuckDB keyed by `(snapshot_id, prompt_hash, vlm_model)` so threshold tuning and metric reruns never pay twice for identical VLM calls.

### Critical Considerations
* **Early-backtest warm-up fallback:** If strict causal filtering early in a backtest returns fewer than 3 positives or 2 hard negatives inside `abs(regime_vol_bin - query_vol_bin) <= 1`, relax the volatility-bin filter first. If fewer than 2 total analogs exist, mark the bar as warm-up and skip scoring.
* **Live latency budget:** Chart rendering (~150 ms) plus DuckDB retrieval (under 2 ms) plus a multi-image VLM call (2 to 8 seconds) fits comfortably at 5-minute or higher candle closes. For 1-minute triggers, pre-render archive PNGs, use a low-latency VLM endpoint, and enforce an async timeout that fails safely to `hold`.

---

## 8. Step 7: Evaluation Harness, Mandatory Ablations, and DAgger Loop

Evaluate each stage independently before trusting combined results, then expand the archive via blind targeted labeling.

### Acceptance Gates on the Frozen 25% Holdout

| Check | Scope | Target Gate | Purpose |
| :--- | :--- | :--- | :--- |
| **Trader Self-Agreement** | 30 anonymized past charts re-labeled blind | Measure empirical ceiling (typically 65%–80%) | Defines realistic maximum agreement; prevents fitting noise. |
| **Stage 1 Recall@Top-10%** | All holdout market scan bars vs. unseen entries | At least 75%–80% | Confirms Stage 1 does not drop valid entries before Stage 2 sees them. |
| **Stage 1 Pairwise AUC** | Holdout `agreed` vs. `disagreed` bot pairs | At least 0.70 | Proves ranker separates genuine setups from naive triggers. |
| **End-to-End Macro-F1 & Precision** | Full pipeline vs. Stage 1 cutoff alone | Statistically beats Stage 1 alone | Confirms Stage 2 adds real lift over pure tabular ranking. |
| **Confidence Calibration** | Stage 2 `confidence` vs. trader agreement | Low Brier score, monotonic reliability bins | Ensures high-confidence triggers are genuinely cleaner than borderline ones. |

*Reporting standard:* Because `hold` exceeds 90% of market bars, never rely on raw accuracy. Report **Precision**, **Recall**, **Macro-F1**, **Cohen's Kappa**, and **Brier score**, showing both strict **exact-bar** agreement and **$\pm 1$-bar tolerance** agreement on replay trades.

### Three Mandatory Diagnostic Ablations
1. **Ablation 1 — Shuffled Notes:** Keep retrieved images and IDs intact, randomly permute `note` and `reason_tags` across retrieved analogs. End-to-end agreement must drop materially; otherwise the VLM is ignoring the trader's rationale and falling back on generic chart heuristics.
2. **Ablation 2 — No Hard Negatives:** Remove Query B (`bot_disagree` and `hold` analogs). False-positive rate should rise sharply, verifying that hard negatives actively enforce the decision boundary.
3. **Ablation 3 — Text/Features Only:** Remove all PNG images and pass only the 4-line numeric sidecars and retrieved notes. Measures the exact marginal lift provided by visual candlestick geometry.

### Milestone 4: Blind DAgger Active Learning Loop
1. Run the frozen pipeline on *new* unseen paper/live sessions strictly outside the frozen 25% holdout dates.
2. Export weekly review batches of 25 to 40 charts: **~70% Stage 2 `buy`/`sell` triggers** (to eliminate residual false positives) and **~30% Stage 1 near-gate misses** (`stage1_percentile` between $0.88$ and $0.92$, to recover missed entries).
3. **Strict blind UI:** Show only the anonymized multi-timeframe chart. Never display the model's predicted action, score, or rationale—anchoring biases discretionary judgment.
4. Capture 5 fields (`action`, `confidence`, 1 to 3 canonical tags, 1-line invalidation/reason, automatic `seconds_taken`) into `trader_events` with `source_type = 'dagger_blind'`.
5. Retrain Stage 1 and expose the new events immediately to Stage 2 DuckDB retrieval.

### Critical Considerations
* **Protect the frozen holdout permanently:** Never query the trader on holdout timestamps or fold holdout errors into `rubric_v1.yaml`.
* **Style drift over time:** Monitor rolling monthly agreement. If analogs older than 12 months begin clashing with current behavior, add a mild age penalty to DuckDB retrieval: `cos_dist + 0.05 * age_in_years`.
* **Separate imitation fidelity from PnL:** Optimize **agreement with the trader** first and simulated **trade PnL** second. A model with low agreement that gets lucky on 15 holdout trades is noise, not imitation. Introduce backtested PnL evaluation (using historical exit rules or fixed R-multiple stops/targets) only after imitation metrics stabilize near the self-agreement ceiling.

---

## 9. Four-Milestone Build Sequence & Exit Criteria

| Milestone | Deliverables | Mandatory Exit Criterion |
| :--- | :--- | :--- |
| **M1: Data & Causality Guard** | `ingest/`, `asof_candles.py`, `extractor.py`, `test_causality.py`, `test_mirroring.py` | 10-event visual spot-check passes; `test_causality.py` proves bit-identical features and PNG hashes under future corruption; `test_mirroring.py` passes. |
| **M2: Stage 1 Screener** | `split.py`, `pair_builder.py`, `ranker.py`, `gate.py`, self-agreement audit | L2 Bradley-Terry baseline clears at least **75% Recall@Top-10%** and **0.70 pairwise AUC** on walk-forward CV; linear weights pass trader sanity review. |
| **M3: Stage 2 Judge & Ablations** | `renderer.py`, `retriever.py`, `rubric_v1.yaml`, `schemas.py`, `judge.py`, `ablations.py` | Full pipeline beats Stage 1 alone on frozen holdout Precision/Macro-F1; Shuffled-Notes and No-Hard-Negatives ablations confirm meaningful reliance on notes and rejections. |
| **M4: Blind DAgger Loop** | Weekly blind review exporter & ingestion script | 2 to 3 blind review rounds (60 to 120 targeted corrections) measurably tighten precision and push agreement toward the trader's self-agreement ceiling. |