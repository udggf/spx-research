# N6 facts for review (10 Dec 2026)

## Gate trades 2022 - 19 Nov 2025 (907, cents of SPY before the 9-cent cost), by year and day type (u = day volatility / frozen median, known before the session)
               count   mean
y    band                  
2022 normal      102   26.2
     volatile    140   31.8
2023 calm        216    0.1
     normal       54   28.8
2024 calm        177   11.4
     normal       36   12.6
2025 calm        108   13.8
     normal       45   -0.6
     volatile     29  126.5

## Reserved-year read (19 Dec 2025 - 2 Dec 2026, frozen model, 219 trades): words
{
 "word": "NOT CONFIRMED",
 "stretch_trades": 219,
 "stretch_mean_after_cost_c": -10.244840182648405,
 "stretch_se_day_c": 10.405959983121564,
 "stretch_95_range_c": [
  -30.640521749566666,
  10.150841384269858
 ],
 "pooled_trades": 1126,
 "pooled_mean_after_cost_c": 5.254429652162167,
 "pooled_weeks": 232,
 "pooled_weekly_bootstrap_p": 0.1712,
 "seed": 20261203
}
{
 "word": "NOT CONFIRMED",
 "cost_c": 2.0,
 "basis": "stretch alone",
 "alpha": 0.05,
 "stretch_trades": 219,
 "stretch_mean_after_cost_c": -3.2448401826484035,
 "stretch_se_day_c": 10.405959983121564,
 "stretch_95_range_c": [
  -23.640521749566666,
  17.15084138426986
 ],
 "stretch_weekly_bootstrap_p": 0.632,
 "seed": 20261203
}
## Shown items
{
 "stretch_alone": {
  "trades": 219,
  "days": 128,
  "mean_before_cost_c": -1.24,
  "mean_after_cost_c": -10.24,
  "se_day_c": 10.41,
  "t_after_cost_by_day": -0.98,
  "se_week_c": 9.77,
  "t_after_cost_by_week": -1.05,
  "weekly_bootstrap_p_after_cost": 0.8491,
  "winners_pct": 47.5,
  "total_after_cost_c": -2243.6
 },
 "by_quarter": {
  "2025Q4": {
   "trades": 5,
   "days": 4,
   "mean_before_cost_c": -34.53,
   "mean_after_cost_c": -43.53,
   "se_day_c": 46.12,
   "t_after_cost_by_day": -0.94,
   "se_week_c": 12.62,
   "t_after_cost_by_week": -3.45,
   "weekly_bootstrap_p_after_cost": 1.0,
   "winners_pct": 40.0,
   "total_after_cost_c": -217.7
  },
  "2026Q1": {
   "trades": 61,
   "days": 34,
   "mean_before_cost_c": 2.94,
   "mean_after_cost_c": -6.06,
   "se_day_c": 19.27,
   "t_after_cost_by_day": -0.31,
   "se_week_c": 16.42,
   "t_after_cost_by_week": -0.37,
   "weekly_bootstrap_p_after_cost": 0.6415,
   "winners_pct": 47.5,
   "total_after_cost_c": -369.4
  },
  "2026Q2": {
   "trades": 59,
   "days": 38,
   "mean_before_cost_c": 0.88,
   "mean_after_cost_c": -8.12,
   "se_day_c": 21.2,
   "t_after_cost_by_day": -0.38,
   "se_week_c": 19.18,
   "t_after_cost_by_week": -0.42,
   "weekly_bootstrap_p_after_cost": 0.6725,
   "winners_pct": 47.5,
   "total_after_cost_c": -478.9
  },
  "2026Q3": {
   "trades": 50,
   "days": 28,
   "mean_before_cost_c": 16.29,
   "mean_after_cost_c": 7.29,
   "se_day_c": 13.63,
   "t_after_cost_by_day": 0.53,
   "se_week_c": 14.12,
   "t_after_cost_by_week": 0.52,
   "weekly_bootstrap_p_after_cost": 0.3119,
   "winners_pct": 52.0,
   "total_after_cost_c": 364.6
  },
  "2026Q4": {
   "trades": 44,
   "days": 24,
   "mean_before_cost_c": -26.05,
   "mean_after_cost_c": -35.05,
   "se_day_c": 31.59,
   "t_after_cost_by_day": -1.11,
   "se_week_c": 33.66,
   "t_after_cost_by_week": -1.04,
   "weekly_bootstrap_p_after_cost": 0.8429,
   "winners_pct": 43.2,
   "total_after_cost_c": -1542.2
  }
 },
 "by_day_type_u": {
  "calm (u < 0.8)": {
   "trades": 126,
   "days": 76,
   "mean_before_cost_c": -1.36,
   "mean_after_cost_c": -10.36,
   "se_day_c": 8.99,
   "t_after_cost_by_day": -1.15,
   "se_week_c": 9.87,
   "t_after_cost_by_week": -1.05,
   "weekly_bootstrap_p_after_cost": 0.8541,
   "winners_pct": 46.8,
   "total_after_cost_c": -1305.5
  },
  "normal (0.8 <= u < 1.3)": {
   "trades": 87,
   "days": 48,
   "mean_before_cost_c": 4.07,
   "mean_after_cost_c": -4.93,
   "se_day_c": 19.3,
   "t_after_cost_by_day": -0.26,
   "se_week_c": 16.19,
   "t_after_cost_by_week": -0.3,
   "weekly_bootstrap_p_after_cost": 0.6156,
   "winners_pct": 49.4,
   "total_after_cost_c": -428.6
  },
  "volatile (u >= 1.3)": {
   "trades": 6,
   "days": 4,
   "mean_before_cost_c": -75.91,
   "mean_after_cost_c": -84.91,
   "se_day_c": 218.24,
   "t_after_cost_by_day": -0.39,
   "se_week_c": 182.22,
   "t_after_cost_by_week": -0.47,
   "weekly_bootstrap_p_after_cost": 0.7556,
   "winners_pct": 33.3,
   "total_after_cost_c": -509.5
  }
 },
 "slice_S1_u_ge_1.3": {
  "trades": 6,
  "days": 4,
  "mean_before_cost_c": -75.91,
  "mean_after_cost_c": -84.91,
  "se_day_c": 218.24,
  "t_after_cost_by_day": -0.39,
  "se_week_c": 182.22,
  "t_after_cost_by_week": -0.47,
  "weekly_bootstrap_p_after_cost": 0.7556,
  "winners_pct": 33.3,
  "total_after_cost_c": -509.5
 },
 "slice_S2_entered_11_00_to_12_59": {
  "trades": 54,
  "days": 41,
  "mean_before_cost_c": 22.8,
  "mean_after_cost_c": 13.8,
  "se_day_c": 25.6,
  "t_after_cost_by_day": 0.54,
  "se_week_c": 25.18,
  "t_after_cost_by_week": 0.55,
  "weekly_bootstrap_p_after_cost": 0.2966,
  "winners_pct": 53.7,
  "total_after_cost_c": 745.2
 },
 "ten_best_days": [
  {
   "date": 20260309,
   "trades": 5,
   "after_cost_c": 693.2
  },
  {
   "date": 20261125,
   "trades": 3,
   "after_cost_c": 675.6
  },
  {
   "date": 20260402,
   "trades": 3,
   "after_cost_c": 406.8
  },
  {
   "date": 20260220,
   "trades": 1,
   "after_cost_c": 290.9
  },
  {
   "date": 20260611,
   "trades": 3,
   "after_cost_c": 272.6
  },
  {
   "date": 20260804,
   "trades": 4,
   "after_cost_c": 272.2
  },
  {
   "date": 20260407,
   "trades": 1,
   "after_cost_c": 262.9
  },
  {
   "date": 20261020,
   "trades": 4,
   "after_cost_c": 230.1
  },
  {
   "date": 20260409,
   "trades": 2,
   "after_cost_c": 229.8
  },
  {
   "date": 20260303,
   "trades": 3,
   "after_cost_c": 220.3
  }
 ],
 "ten_worst_days": [
  {
   "date": 20260629,
   "trades": 3,
   "after_cost_c": -772.7
  },
  {
   "date": 20261120,
   "trades": 1,
   "after_cost_c": -631.6
  },
  {
   "date": 20261119,
   "trades": 1,
   "after_cost_c": -461.8
  },
  {
   "date": 20260205,
   "trades": 1,
   "after_cost_c": -444.1
  },
  {
   "date": 20261123,
   "trades": 1,
   "after_cost_c": -431.9
  },
  {
   "date": 20260617,
   "trades": 1,
   "after_cost_c": -425.1
  },
  {
   "date": 20260612,
   "trades": 1,
   "after_cost_c": -373.1
  },
  {
   "date": 20261001,
   "trades": 2,
   "after_cost_c": -368.2
  },
  {
   "date": 20260319,
   "trades": 3,
   "after_cost_c": -308.0
  },
  {
   "date": 20261030,
   "trades": 1,
   "after_cost_c": -223.7
  }
 ],
 "total_after_cost_c": -2243.6,
 "total_without_two_best_days_c": -3612.4,
 "by_action": {
  "call_target": {
   "trades": 182,
   "days": 115,
   "mean_before_cost_c": 1.98,
   "mean_after_cost_c": -7.02,
   "se_day_c": 11.0,
   "t_after_cost_by_day": -0.64,
   "se_week_c": 10.56,
   "t_after_cost_by_week": -0.66,
   "weekly_bootstrap_p_after_cost": 0.7428,
   "winners_pct": 46.2,
   "total_after_cost_c": -1277.5
  },
  "put_target": {
   "trades": 37,
   "days": 29,
   "mean_before_cost_c": -17.11,
   "mean_after_cost_c": -26.11,
   "se_day_c": 33.82,
   "t_after_cost_by_day": -0.77,
   "se_week_c": 36.55,
   "t_after_cost_by_week": -0.71,
   "weekly_bootstrap_p_after_cost": 0.7635,
   "winners_pct": 54.1,
   "total_after_cost_c": -966.1
  }
 },
 "gate_stats_function_on_the_stretch": {
  "trades": 219,
  "days_with_a_trade": 128,
  "mean_c": -1.24,
  "after_cost_c": -10.24,
  "se_c": 10.41,
  "t_before_cost": -0.12,
  "winners_pct": 47.5,
  "action_share_pct": {
   "call_target": 83.1,
   "put_target": 16.9
  },
  "median_u_traded": 0.74
 },
 "day_permutation": {
  "draws": 10000,
  "real_mean_before_cost_c": -1.24,
  "perm_mean_c": -1.609,
  "perm_sd_c": 7.601,
  "p_after_cost": 0.8698,
  "p_before_cost": 0.4807
 }
}
## Options
{
 "chain": "/home/replay/mm/in/owner_spy_chain_20251103_20261030",
 "timing_check_corr_by_shift": {
  "0": 0.879,
  "1": -0.01,
  "2": -0.003
 },
 "timing_days": 40,
 "trades": 219,
 "covered_by_chain": 188,
 "priced": 188,
 "not_covered": 31,
 "not_covered_spy_result_c": -30.57,
 "covered_not_priced": 0,
 "covered_not_priced_spy_result_c": null,
 "all_trades_spy_result_c": -1.24,
 "median_premium_usd_a_share": 1.32,
 "same_day_expiry_share_pct": 100.0,
 "option_cents_per_spy_cent": 0.5,
 "A_trade_prices": {
  "all priced trades": {
   "trades": 188,
   "mean_return_on_premium_pct": 0.12,
   "se_pct": 3.87,
   "t": 0.03,
   "winners_pct": 42.6,
   "mean_usd_a_contract": -0.39,
   "se_usd": 5.41
  },
  "2025Q4": {
   "trades": 5,
   "mean_return_on_premium_pct": 1.61,
   "se_pct": 39.5,
   "t": 0.04,
   "winners_pct": 40.0,
   "mean_usd_a_contract": -17.6,
   "se_usd": 23.03
  },
  "2026Q1": {
   "trades": 61,
   "mean_return_on_premium_pct": -4.42,
   "se_pct": 6.63,
   "t": -0.67,
   "winners_pct": 39.3,
   "mean_usd_a_contract": -4.7,
   "se_usd": 10.21
  },
  "2026Q2": {
   "trades": 59,
   "mean_return_on_premium_pct": 1.23,
   "se_pct": 6.69,
   "t": 0.18,
   "winners_pct": 40.7,
   "mean_usd_a_contract": -0.25,
   "se_usd": 11.17
  },
  "2026Q3": {
   "trades": 50,
   "mean_return_on_premium_pct": 9.25,
   "se_pct": 7.01,
   "t": 1.32,
   "winners_pct": 50.0,
   "mean_usd_a_contract": 8.68,
   "se_usd": 8.11
  },
  "2026Q4": {
   "trades": 13,
   "mean_return_on_premium_pct": -19.26,
   "se_pct": 19.21,
   "t": -1.0,
   "winners_pct": 38.5,
   "mean_usd_a_contract": -9.17,
   "se_usd": 17.79
  },
  "calm (u < 0.8)": {
   "trades": 116,
   "mean_return_on_premium_pct": 0.62,
   "se_pct": 4.54,
   "t": 0.14,
   "winners_pct": 42.2,
   "mean_usd_a_contract": -1.03,
   "se_usd": 5.09
  },
  "normal": {
   "trades": 72,
   "mean_return_on_premium_pct": -0.68,
   "se_pct": 7.04,
   "t": -0.1,
   "winners_pct": 43.1,
   "mean_usd_a_contract": 0.63,
   "se_usd": 11.6
  },
  "volatile (u >= 1.3)": {
   "trades": 0
  }
 },
 "B_bid_ask": {
  "quoted trades": {
   "trades": 188,
   "mean_return_on_premium_pct": -1.13,
   "se_pct": 3.8,
   "t": -0.3,
   "winners_pct": 42.6,
   "mean_usd_a_contract": -1.94,
   "se_usd": 5.35
  },
  "the same trades at trade prices": {
   "trades": 188,
   "mean_return_on_premium_pct": 0.12,
   "se_pct": 3.87,
   "t": 0.03,
   "winners_pct": 42.6,
   "mean_usd_a_contract": -0.39,
   "se_usd": 5.41
  }
 },
 "spread": {
  "median_quoted_spread_usd": 0.01,
  "median_round_trip_cost_vs_trade_prices_usd": 0.01
 }
}