- **Prior fixes verified:** strict `<` excludes exit-minute ties; `j < 20` with `j-20:j` correctly permits `j == 20` and uses exactly 20 preceding bodies; the trade-rate guard enforces ±1% of `rate_at_cA`. OWN must also reproduce the book’s bp.
- **XR/XBR:** causal and correctly timed. Colours and engulfing direction match the position, decisions use data through bar \(j\)’s close, and fills use the next open. At the first post-entry decision, \(j-1\) may be pre-entry; that follows the prereg’s “sign at bar \(j\)” definition and is not look-ahead. XBR arms on exactly the XB condition. Updating `armed` **after** the exit test correctly prevents an arming-bar exit and permits only a reversal sign on a later bar.
- **Primary bounds:** the bootstrap resamples days, uses the **1.25th percentile**, and each pass flag correctly requires positive mean difference, `lb_1_25 > 0`, and positive 2019 and 2020 differences.

No blocking off-by-one, look-ahead, or amended-prereg mismatch found.

RUN