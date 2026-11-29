# Wave 1B Column Dictionary (`wave1b_dalton_afml_flow_v1.parquet`)

- **Rows:** `783,264` (`2016-01-04` .. `2023-12-29`, includes all 9 half-days up to actual close; `2024+` SEALED)
- **Key:** `(date: string YYYY-MM-DD, minute: int32 570..959)`
- **Columns:** `66` (`2` keys + `64` causal features)

| Column | Group | Dtype | Known At Rule |
|---|---|---|---|
| `L0_is_halt_ffill` | `L0` | `int8` | Minute m close (volume == 0 & price unchanged from m-1) |
| `L1_vol_vix_prev` | `L1` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L1_vol_vix_ewma_ratio_prev` | `L1` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L1_vol_vix_pct_1y_prev` | `L1` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L1_vol_rv_ratio_prev` | `L1` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L1_dalton_daily_1tf_prev` | `L1` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L3_afml_ffd_logc_daily_prev` | `L3` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L3_afml_corwin_schultz_daily_prev` | `L3` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L3_afml_kaufman_er_daily_prev` | `L3` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L3d_rsi2_daily_prev` | `L3d` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_prev_poc` | `L2` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_prev_vah` | `L2` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_prev_val` | `L2` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_prev_va_width_atr` | `L2` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_dist_prev_poc_atr` | `L2` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_dist_prev_vah_atr` | `L2` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_dist_prev_val_atr` | `L2` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_va_migration_prev` | `L2` | `int8` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_bracket_days_prev` | `L2` | `int16` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_prev_poor_high` | `L2` | `int8` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_prev_poor_low` | `L2` | `int8` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_poor_high_5d` | `L2` | `int8` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_poor_low_5d` | `L2` | `int8` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L1_dalton_prev_day_type` | `L1` | `int8` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L1_dalton_open_rel_prev_va` | `L1` | `int8` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_rth_gap_atr` | `L2` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L3_dalton_on_inventory_atr` | `L3` | `float32` | 09:30 open (strictly from day <= t-1, or 09:30 open price) |
| `L2_dalton_ib_high` | `L2` | `float32` | 10:29 close (m >= 629; NaN before Initial Balance completes) |
| `L2_dalton_ib_low` | `L2` | `float32` | 10:29 close (m >= 629; NaN before Initial Balance completes) |
| `L2_dalton_ib_width_atr` | `L2` | `float32` | 10:29 close (m >= 629; NaN before Initial Balance completes) |
| `L2_dalton_ib_ext_up_atr` | `L2` | `float32` | 10:29 close (m >= 629; NaN before Initial Balance completes) |
| `L2_dalton_ib_ext_dn_atr` | `L2` | `float32` | 10:29 close (m >= 629; NaN before Initial Balance completes) |
| `L1_dalton_open_type` | `L1` | `float32` | 09:59 close (m >= 599; NaN before A-period completes) |
| `L2_dalton_halfback_dist_atr` | `L2` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3_dalton_rot_factor_30m` | `L3` | `float32` | Completed 30m TPO period closes only (m = 599, 629, ..., 959) |
| `L1_dalton_intraday_1tf_30m` | `L1` | `int8` | Completed 30m TPO period closes only (m = 599, 629, ..., 959) |
| `L3_dalton_tpo_imb_30m` | `L3` | `float32` | Completed 30m TPO period closes only (m = 599, 629, ..., 959) |
| `L3_dalton_poc_migration_30m` | `L3` | `float32` | Completed 30m TPO period closes only (m = 599, 629, ..., 959) |
| `L3_dalton_elongated_flag` | `L3` | `int8` | Minute m close (strictly causal running 1m calculation) |
| `L3d_vwap_dist_atr_1m` | `L3d` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3d_vwap_z_1m` | `L3d` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L1_vol_rv_5m_running` | `L1` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3_afml_ffd_logc_1m` | `L3` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3d_rsi14_1m` | `L3d` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3_afml_vpin_proxy_1m` | `L3` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3_afml_entropy_1m` | `L3` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3e_cmf20_1m` | `L3e` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3e_obv_z20_1m` | `L3e` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3e_weis_wave_dir_1m` | `L3e` | `int8` | Minute m close (strictly causal running 1m calculation) |
| `L3e_weis_wave_vol_1m` | `L3e` | `float32` | Minute m close (strictly causal running 1m calculation) |
| `L3_afml_corwin_schultz_15m` | `L3` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3_afml_kaufman_er_15m` | `L3` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3_afml_roll_spread_15m` | `L3` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3_afml_amihud_15m` | `L3` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3_afml_signed_vol_imb_15m` | `L3` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3d_rsi14_15m` | `L3d` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3d_macd_hist_15m` | `L3d` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3d_grimes_3_10_16_15m` | `L3d` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3e_cmf20_15m` | `L3e` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3e_obv_z20_15m` | `L3e` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3e_weis_wave_vol_15m` | `L3e` | `float32` | Completed 15m bar closes only (m = 584, 599, ..., 959) |
| `L3_afml_kaufman_er_1h` | `L3` | `float32` | Completed 1h bar closes only (m = 629, 689, 749, 809, 869, 929, 959) |
| `L3d_rsi14_1h` | `L3d` | `float32` | Completed 1h bar closes only (m = 629, 689, 749, 809, 869, 929, 959) |
| `L3d_macd_hist_1h` | `L3d` | `float32` | Completed 1h bar closes only (m = 629, 689, 749, 809, 869, 929, 959) |
