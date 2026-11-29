# Steve Nison Complete Candlestick Field Guide (2nd Ed. Reference)

Grounded directly in Steve Nison, *Japanese Candlestick Charting Techniques*, 2nd ed. (printed page citations included). Built for phone reading and aligned with your intraday chart workflow.

---

## 1. Anatomy of a Candle Bar — What Every Area Means

| Area / Part of Bar | Formula | What It Means (Order-Flow Psychology) |
|---|---|---|
| **Real Body** | `|Close - Open|` | **Who won the session.** Tall white (green) = strong buyers; tall black (red) = strong sellers. Small body = stalemate / losing steam. Relative to recent 20 bars, never a fixed % (p. 83). |
| **Body Midpoint** | `(Open + Close) / 2` | **50% battle line** (pp. 50, 55). A piercing pattern or dark-cloud cover MUST close past the prior tall body's midpoint to count; also acts as intraday support/resistance. |
| **Upper Shadow (Wick)** | `High - max(Open, Close)` | **Rejected rally / overhead supply.** Buyers pushed up, sellers slammed price back down. Repeated long upper shadows at one zone mark a ceiling *even without a named pattern* (p. 189). |
| **Lower Shadow (Tail)** | `min(Open, Close) - Low` | **Rejected selloff / underlying demand.** Sellers pushed down, buyers absorbed supply and drove price up. Repeated long lower shadows mark a floor. |
| **Shaven Head / Bottom** | `Upper ≈ 0` / `Lower ≈ 0` | **Relentless one-sided control** (marubozu / belt-hold, p. 93). Price opened or closed right at the extreme with zero pushback. |
| **Body Position in Range** | Top / Middle / Bottom | **Top of range + 2× lower tail** = umbrella (hammer / hanging man). **Bottom + long upper tail** = shooting star / inverted hammer. **Middle + tiny body** = spinning top / high-wave / rickshaw man. |
| **Window (True Gap)** | `Low[t] > High[t-1]` or `High[t] < Low[t-1]` | **Zero shadow overlap** (p. 127). A gap between bodies alone is NOT a window. The entire space is a live support/resistance **zone** until **closed** through (pp. 128–129). |

---

## 2. Single-Candle Patterns

| Pattern (Alias) | Required Prior Trend | Geometry | Next-Bar Confirmation? | Closing Invalidation |
|---|---|---|---|---|
| **Hammer** (*Takuri*; white = *Power Line*) | **Decline** (even short, p. 34) | Body at top; lower shadow `>= 2–3×` body; tiny/no upper shadow. Colour minor. | **NO** (p. 34 — most broken rule!) | Close `< low` (p. 179) |
| **Hanging Man** | **Extended rally** (near highs, p. 34) | Same umbrella shape as Hammer (`2–3×` lower shadow). | **YES — REQUIRED** (next open, better **close**, `< body`, pp. 38, 272) | Close `> high` |
| **Shooting Star** | **Advance** (p. 74) | Small body at bottom; long upper shadow (*no fixed ratio in book*); tiny lower shadow. **Lack of rising gap is MORE bearish** (p. 74). | **YES** (bearish follow-through; 1-bar warning, NOT pivotal resistance) | Close `> high` |
| **Inverted Hammer** | **Decline** (p. 78) | Same upside-down umbrella shape as Shooting Star. | **YES — REQUIRED** (higher open, especially **close `> body_high`**, trapping shorts, p. 78) | Close `< low` |
| **Bullish / Bearish Belt-Hold** | Low area (bull) / High area (bear) | Tall white shaven bottom (opens at low) / tall black shaven head (opens at high, p. 93). | Wait/watch follow-through; longer body = stronger. | Close past its open |
| **Spinning Top** | Run of long bodies | Small body; colour & shadows irrelevant (p. 26). | **Warning only** — momentum loosening, not a reversal. | — |
| **High-Wave Candle** | Directional move | Small body + **long upper AND lower shadows** (p. 161). | **Warning only** — market confused; needs location + follow-through. | — |
| **Doji / Long-Legged / Rickshaw Man** | Rally (*northern* > *southern*, p. 157) | `Open ≈ Close` (within a few ticks, p. 156). Rickshaw = body centered + long both wicks. **Shifts up -> up/neutral, NOT down** (p. 158). | **YES** (close under doji close; southern doji need *more* confirmation). Ignore if chart has many doji or mid-range. | Close beyond extreme |
| **Gravestone / Dragonfly Doji** | Rally (grave) / Decline (dragon) | Open/Close at low + long upper tail (grave, calls tops, p. 162); Open/Close at high + long lower tail (dragon, hammer-like, p. 163). | **YES** (next close confirms; grave not bearish while holding prior resistance, p. 164). | Close `> high` / `< low` |

---

## 3. Two-Candle Patterns

| Pattern | Prior Trend | Exact Book Structure | Confirmation / Key Rule | Closing Invalidation |
|---|---|---|---|---|
| **Bullish / Bearish Engulfing** | Mandatory decline (bull) / advance (bear, pp. 43, 68) | Opposite-colour 2nd real body wraps 1st real body (waived if 1st is near-doji). **Strengtheners:** tiny 1st + huge 2nd, fast move, heavy vol, engulfs `>1` body. | **Complete on formation.** High of the 2 lines = resistance; lowest low = support (p. 44). | Close past 2-bar extreme (p. 51) |
| **Dark-Cloud Cover** | Uptrend (p. 50) | Long white, then black opening **`> prior HIGH`** (strict, p. 9) and closing **`> 50%`** into white body. | Complete on formation; if it fails midpoint, **wait for confirmation** (p. 50). | Close `> max high` |
| **Piercing Pattern** | Downtrend (p. 55) | Long black, then white opening **`< prior LOW`** (true, p. 88; `< close` = weaker variant) and closing **`> 50%`** into black body. | **Hard midpoint rule** (less latitude than dark-cloud, p. 55). *Bug in skill script: omitted `open < close`!* | Close `< min low` |
| **On-Neck / In-Neck / Thrusting** | Downtrend (pp. 55–59) | White closes near prior low (on-neck), slightly into body (in-neck), or `< 50%` into body (thrusting). | **Bearish continuation** (fails midpoint), *unless* 2 thrusting patterns appear within days (p. 276). | Close `> prior high` |
| **Harami / Harami Cross** (*Petrifying*) | Strong trend (better at tops, p. 83) | Unusually long body ("mother") wraps small body ("baby"; cross = doji). Shadows may poke out; same colour legal (p. 82). | **YES** — shifts trend **up -> neutral**, NOT down (p. 85). | Close past pattern extreme |
| **Tweezers Top / Bottom** | Trend + long 1st, small 2nd (p. 87) | Matching highs/lows **PLUS** long 1st + small 2nd candle. Matching highs alone mean nothing intraday (p. 88)! | **YES** (minor intraday; strong weekly/monthly). | Close beyond matched extreme |
| **Counterattack Lines** | Decline / Advance (p. 109) | Long bar, then opposite colour gapping far past extreme and closing **equal to prior close** (doesn't enter body). | **YES** — weaker than piercing / dark-cloud. | Close past extreme |
| **Separating Lines** *(rare)* | Established trend (p. 153) | Counter-trend bar, then long trend bar opening at the **exact same open**. | **Continuation**, complete on formation. | Close past shared open |

---

## 4. Three-Candle, Multi-Candle & Continuation Patterns

- **Morning / Evening Star (& Doji Star, pp. 62–73):** Long trend bar -> small body/doji gapping away from body 1 -> strong opposite bar closing deeply (`>50%`) into body 1. **Quality:** no body overlap, light vol bar 1, heavy vol bar 3. **Abandoned Baby** *(very rare)*: shadows don't touch on either side (island doji). Invalidation: close past 3-bar extreme (pp. 67–68).
- **Three Black Crows / Three Advancing White Soldiers (pp. 97–102):** 3 long trend bars closing near extremes, each opening within/near prior body (crows opening *under* prior body is more bearish). **Advance Block** (shrinking bodies / tall upper shadows) & **Stalled / Deliberation** (2 long whites + small high white) = **protect/exit longs, usually NOT short** (p. 100).
- **Upside-Gap Two Crows *(very rare, p. 96)*:** Long white -> small black gapping up -> larger black wrapping bar 2 but closing above bar 1 close. Confirmed only if **bar 4** fails to regain highs.
- **Tri-Star *(extraordinarily rare, p. 170)*:** 3 straight doji with middle displaced.
- **Multi-Candle Structures:** **Three Mountains / Three Rivers / Three Buddha** (triple top/bottom & H&S; final peak confirmed by bearish candle; trough peak broken for bottom, pp. 103–104); **Dumpling Top / Frypan Bottom** (rounded small bodies — **MUST confirm with a window**, p. 105); **Tower Top / Bottom** (long bars -> compact pause -> opposite long bars, no gap needed).
- **Continuations:** **Windows** (trade in direction of window; dips to window = support/resistance; **gates reversals** — never buy a hammer under a falling window until close `> window top`, p. 131); **Rising / Falling Three Methods** (long bar -> `2–5` small bars inside bar 1's *entire H–L range*, zero long middle bars -> long bar closing past bar 1 close, pp. 142–148); **Tasuki / Side-by-Side White Lines / High-Low Gapping Plays** (the window itself governs, pp. 135–140).

---

## 5. Nison Part 2 — The Real Edge Rules Almost Everyone Skips

1. **Closing-Basis Rule (p. 9):** Levels, windows, and stops are broken ONLY on a **close**, not an intrabar wick poke.
2. **Major Trend Gate (pp. 32, 268):** A reversal pattern *against* the major trend means **exit existing positions, NOT open an opposite trade**. Only open new positions in the major trend's direction.
3. **Candles NEVER Give Price Targets (pp. 10, 182, 249):** Targets come strictly from Western structure (prior highs/lows, swings, boxes, retracements).
4. **Springs & Upthrusts (Wyckoff/Nison, pp. 200–205):** False break below horizontal support that **closes back above** (Spring; light vol break + heavy vol reclaim) or above resistance closing back below (Upthrust). Defined stop = closing break of the spring low / upthrust high.
5. **Scouting Parties & Beachheads (pp. 201–202):** A breakout close is only a *scouting party*; holding above the broken level builds a *beachhead*. Losing the level immediately turns it into an upthrust trap.
6. **Change of Polarity (pp. 206–210):** Old multi-touch support flips to resistance (and vice versa) because trapped traders anchor emotionally to their entry price.
7. **Convergence Without Double-Counting (pp. 182, 187–191):** Combine *independent* families (candle/cluster + polarity level + trendline/MA + oscillator/volume). A hammer + dragonfly doji at the same bar is ONE signal, not two.
8. **DISCIPLINE Checklist (p. 185):** **D**on't forget old S/R · **I**f/then branching plan · **S**tops always · **C**onsider options · **I**ntraday technicals matter · **P**ace to environment · **L**ocals · **I**ndicators (convergence) · **N**ever fight the market · **E**xamine news reaction.
