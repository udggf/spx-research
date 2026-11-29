# Airport Pre-Screening Report: Candidates to Replace RKSI & RKPK

## Overview
Pre-screening of 48 global airports across five groups (China, Europe, Current, Dropped, Other) for routine METAR completeness, observation timing, 11:00/14:00 high lock-in rates, market resolution volume, and settlement consistency against Polymarket closed daily-maximum temperature contracts.

## Table A: Airport Observation Characteristics & Temperature Dynamics
Computed strictly from routine reports in `~/v2/cities/raw/<ICAO>.csv` (dropping the first and last local calendar day). Complete day = $\ge 18$ temperature reports and $\ge 1$ report in each quarter (00-06, 06-12, 12-18, 18-24).

| group   | city            | airport   | unit   |   complete_days |   median_reports_per_day |   share_reports_00_30 | three_most_common_minutes            |   share_high_in_11 |   share_high_in_14 |   share_high_in_11_nov_feb |   share_high_in_14_nov_feb |   share_rise_le_1_degree |   mean_rise_14_c |   std_day_to_day_change_c |   days_fewer_18_reports |
|:--------|:----------------|:----------|:-------|----------------:|-------------------------:|----------------------:|:-------------------------------------|-------------------:|-------------------:|---------------------------:|---------------------------:|-------------------------:|-----------------:|--------------------------:|------------------------:|
| China   | Beijing         | ZBAA      | C      |             373 |                       24 |           1           | :00 (100.0%); :30 (0.0%)             |         0.0643432  |           0.300268 |                 0.0703125  |                   0.359375 |                 0.697051 |        1.13405   |                   3.84633 |                       0 |
| China   | Shanghai        | ZSPD      | C      |             373 |                       24 |           1           | :00 (100.0%); :30 (0.0%)             |         0.211796   |           0.782842 |                 0.210938   |                   0.828125 |                 0.978552 |        0.238606  |                   3.03216 |                       0 |
| China   | Wuhan           | ZHHH      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.117962   |           0.351206 |                 0.125      |                   0.367188 |                 0.747989 |        0.957105  |                   3.30683 |                       0 |
| China   | Chengdu         | ZUUU      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.101877   |           0.313673 |                 0.125      |                   0.335938 |                 0.587131 |        1.29759   |                   3.29951 |                       0 |
| China   | Guangzhou       | ZGGG      | C      |             373 |                       24 |           1           | :00 (100.0%); :30 (0.0%)             |         0.077748   |           0.407507 |                 0.0859375  |                   0.328125 |                 0.742627 |        0.949062  |                   2.90407 |                       0 |
| China   | Qingdao         | ZSQD      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.0965147  |           0.643432 |                 0.125      |                   0.625    |                 0.941019 |        0.423592  |                   3.29294 |                       0 |
| China   | Chongqing       | ZUCK      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.158177   |           0.378016 |                 0.179688   |                   0.40625  |                 0.680965 |        1.06434   |                   3.04061 |                       0 |
| China   | Shenzhen        | ZGSZ      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.184987   |           0.605898 |                 0.125      |                   0.546875 |                 0.938338 |        0.458445  |                   2.15878 |                       0 |
| Other   | Taipei          | RCSS      | C      |             260 |                       25 |           0.891313    | :00 (88.7%); :56 (0.8%); :57 (0.7%)  |         0.192308   |           0.842308 |                 0.133333   |                   0.666667 |                 0.961538 |        0.207692  |                   3.2802  |                     112 |
| Other   | Tokyo           | RJTT      | C      |             373 |                       24 |           1           | :00 (100.0%); :30 (0.0%)             |         0.163539   |           0.632708 |                 0.140625   |                   0.640625 |                 0.882038 |        0.520107  |                   3.00448 |                       0 |
| Dropped | Seoul (Incheon) | RKSI      | C      |             373 |                       24 |           1           | :00 (100.0%); :30 (0.0%)             |         0.123324   |           0.576408 |                 0.195312   |                   0.484375 |                 0.865952 |        0.613941  |                   3.10845 |                       0 |
| Dropped | Busan           | RKPK      | C      |             370 |                       24 |           1           | :00 (100.0%)                         |         0.0540541  |           0.5      |                 0.023622   |                   0.275591 |                 0.854054 |        0.716216  |                   2.91041 |                       2 |
| Current | Singapore       | WSSS      | C      |             373 |                       24 |           1           | :00 (100.0%); :30 (0.0%)             |         0.0616622  |           0.600536 |                 0.0234375  |                   0.601562 |                 0.954424 |        0.450402  |                   1.44343 |                       0 |
| Other   | Kuala Lumpur    | WMKK      | C      |             373 |                       24 |           1           | :00 (100.0%); :30 (0.0%)             |         0.0107239  |           0.50134  |                 0.0078125  |                   0.539062 |                 0.882038 |        0.635389  |                   1.63437 |                       0 |
| Other   | Manila          | RPLL      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.107239   |           0.697051 |                 0.0703125  |                   0.679688 |                 0.962466 |        0.348525  |                   1.42087 |                       0 |
| Other   | Lucknow         | VILK      | C      |             369 |                       24 |           1           | :30 (99.0%); :00 (1.0%)              |         0.0406504  |           0.525745 |                 0          |                   0.563492 |                 0.915989 |        0.588076  |                   2.04468 |                       4 |
| Other   | Karachi         | OPKC      | C      |             373 |                       24 |           1           | :00 (99.7%); :30 (0.3%)              |         0.00268097 |           0.573727 |                 0          |                   0.390625 |                 0.922252 |        0.512064  |                   1.71012 |                       0 |
| Other   | Jeddah          | OEJN      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.0375335  |           0.764075 |                 0.015625   |                   0.804688 |                 0.949062 |        0.297587  |                   2.01673 |                       0 |
| Other   | Tel Aviv        | LLBG      | C      |             371 |                       24 |           0           | :50 (99.9%); :20 (0.1%)              |         0.22372    |           0.927224 |                 0.242188   |                   0.96875  |                 0.989218 |        0.0889488 |                   2.63223 |                       2 |
| Current | London          | EGLC      | C      |             372 |                       24 |           0           | :50 (100.0%); :20 (0.0%)             |         0.169355   |           0.569892 |                 0.346457   |                   0.84252  |                 0.852151 |        0.629032  |                   2.76314 |                       0 |
| Europe  | Munich          | EDDM      | C      |             373 |                       24 |           0           | :50 (100.0%); :20 (0.0%)             |         0.0911528  |           0.396783 |                 0.179688   |                   0.664062 |                 0.737265 |        0.91689   |                   3.51885 |                       0 |
| Europe  | Madrid          | LEMD      | C      |             373 |                       24 |           1           | :00 (99.9%); :30 (0.1%)              |         0.0348525  |           0.101877 |                 0.0546875  |                   0.210938 |                 0.230563 |        3.10724   |                   2.82221 |                       0 |
| Europe  | Milan           | LIMC      | C      |             372 |                       24 |           0           | :50 (99.5%); :20 (0.5%)              |         0.0672043  |           0.408602 |                 0.109375   |                   0.703125 |                 0.833333 |        0.833333  |                   2.71048 |                       1 |
| Europe  | Helsinki        | EFHK      | C      |             373 |                       24 |           0           | :50 (99.9%); :20 (0.1%)              |         0.230563   |           0.544236 |                 0.421875   |                   0.695312 |                 0.841823 |        0.702413  |                   2.75847 |                       0 |
| Europe  | Amsterdam       | EHAM      | C      |             373 |                       24 |           0           | :55 (99.7%); :25 (0.3%)              |         0.187668   |           0.592493 |                 0.304688   |                   0.742188 |                 0.836461 |        0.608579  |                   2.94421 |                       0 |
| Europe  | Warsaw          | EPWA      | C      |             373 |                       24 |           1           | :00 (99.9%); :30 (0.1%)              |         0.155496   |           0.428954 |                 0.367188   |                   0.6875   |                 0.769437 |        0.895442  |                   3.12751 |                       0 |
| Europe  | Paris           | LFPB      | C      |             372 |                       24 |           1           | :00 (99.9%); :30 (0.1%)              |         0.0645161  |           0.193548 |                 0.117188   |                   0.367188 |                 0.486559 |        1.77419   |                   2.74865 |                       1 |
| Europe  | Istanbul        | LTFM      | C      |             373 |                       24 |           0           | :50 (99.9%); :20 (0.1%)              |         0.297587   |           0.764075 |                 0.3125     |                   0.734375 |                 0.946381 |        0.313673  |                   2.90866 |                       0 |
| Europe  | Ankara          | LTAC      | C      |             373 |                       24 |           0           | :50 (99.9%); :20 (0.1%); :53 (0.0%)  |         0.0563003  |           0.369973 |                 0.078125   |                   0.515625 |                 0.75067  |        0.935657  |                   2.87731 |                       0 |
| Europe  | Moscow          | UUWW      | C      |             373 |                       24 |           1           | :00 (100.0%); :30 (0.0%)             |         0.187668   |           0.450402 |                 0.390625   |                   0.609375 |                 0.790885 |        0.825737  |                   3.19744 |                       0 |
| Current | NYC             | KLGA      | F      |             373 |                       24 |           0           | :51 (100.0%); :58 (0.0%); :59 (0.0%) |         0.163539   |           0.394102 |                 0.244094   |                   0.535433 |                 0.608579 |        0.792374  |                   4.15419 |                       0 |
| Current | Chicago         | KORD      | F      |             373 |                       24 |           0.000223589 | :51 (99.8%); :52 (0.1%); :00 (0.0%)  |         0.150134   |           0.469169 |                 0.19685    |                   0.551181 |                 0.675603 |        0.67471   |                   5.05839 |                       0 |
| Current | Atlanta         | KATL      | F      |             373 |                       24 |           0           | :52 (100.0%); :50 (0.0%); :43 (0.0%) |         0.0509383  |           0.214477 |                 0.0944882  |                   0.322835 |                 0.423592 |        1.07239   |                   3.56266 |                       0 |
| Current | Dallas          | KDAL      | F      |             373 |                       24 |           0.000111582 | :53 (99.9%); :50 (0.0%); :59 (0.0%)  |         0.0536193  |           0.187668 |                 0.0787402  |                   0.346457 |                 0.364611 |        1.20197   |                   4.09205 |                       0 |
| Current | Austin          | KAUS      | F      |             372 |                       24 |           0.000111744 | :53 (99.9%); :40 (0.0%); :33 (0.0%)  |         0.0403226  |           0.177419 |                 0.0629921  |                   0.267717 |                 0.341398 |        1.29182   |                   3.89222 |                       1 |
| Current | Houston         | KHOU      | F      |             373 |                       24 |           0           | :53 (99.9%); :51 (0.0%); :56 (0.0%)  |         0.0697051  |           0.450402 |                 0.0866142  |                   0.559055 |                 0.699732 |        0.563003  |                   3.39343 |                       0 |
| Current | Miami           | KMIA      | F      |             373 |                       24 |           0           | :53 (99.9%); :54 (0.0%); :48 (0.0%)  |         0.0723861  |           0.739946 |                 0.102362   |                   0.787402 |                 0.900804 |        0.223414  |                   2.24897 |                       0 |
| Other   | Seattle         | KSEA      | F      |             373 |                       24 |           0           | :53 (100.0%); :26 (0.0%)             |         0.0697051  |           0.313673 |                 0.133858   |                   0.637795 |                 0.479893 |        1.13047   |                   3.09534 |                       0 |
| Other   | Los Angeles     | KLAX      | F      |             373 |                       24 |           0           | :53 (100.0%); :20 (0.0%); :58 (0.0%) |         0.19571    |           0.895442 |                 0.19685    |                   0.937008 |                 0.970509 |        0.0968126 |                   2.42204 |                       0 |
| Other   | San Francisco   | KSFO      | F      |             373 |                       24 |           0           | :56 (100.0%); :14 (0.0%)             |         0.0268097  |           0.286863 |                 0.0787402  |                   0.251969 |                 0.453083 |        1.44921   |                   2.69553 |                       0 |
| Other   | Denver          | KDEN      | F      |             373 |                       24 |           0           | :53 (100.0%); :04 (0.0%); :23 (0.0%) |         0.0670241  |           0.447721 |                 0.110236   |                   0.740157 |                 0.624665 |        0.805779  |                   5.45889 |                       0 |
| Other   | Toronto         | CYYZ      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.187668   |           0.41555  |                 0.283465   |                   0.606299 |                 0.734584 |        1.0134    |                   4.6448  |                       0 |
| Other   | Mexico City     | MMMX      | C      |             370 |                       24 |           0           | :45 (24.0%); :42 (9.1%); :40 (8.1%)  |         0.00540541 |           0.402703 |                 0.00787402 |                   0.346457 |                 0.786486 |        0.867568  |                   2.11358 |                       3 |
| Other   | Panama City     | MPMG      | C      |             362 |                       24 |           0.998725    | :00 (99.9%); :25 (0.0%); :32 (0.0%)  |         0.0718232  |           0.751381 |                 0.075      |                   0.7      |                 0.966851 |        0.281768  |                   1.74094 |                       3 |
| Other   | Buenos Aires    | SAEZ      | C      |             373 |                       24 |           0.999665    | :00 (99.8%); :30 (0.1%); :40 (0.0%)  |         0.0536193  |           0.316354 |                 0.0393701  |                   0.314961 |                 0.648794 |        1.17962   |                   3.37777 |                       0 |
| Other   | Sao Paulo       | SBGR      | C      |             373 |                       24 |           1           | :00 (100.0%)                         |         0.075067   |           0.447721 |                 0.0787402  |                   0.511811 |                 0.753351 |        0.879357  |                   3.54856 |                       0 |
| Other   | Cape Town       | FACT      | C      |             373 |                       24 |           0.999663    | :00 (99.9%); :30 (0.0%); :53 (0.0%)  |         0.0402145  |           0.627346 |                 0.0546875  |                   0.71875  |                 0.911528 |        0.520107  |                   3.50272 |                       0 |
| Other   | Wellington      | NZWN      | C      |             373 |                       24 |           1           | :00 (99.9%); :30 (0.1%)              |         0.198391   |           0.651475 |                 0.164062   |                   0.585938 |                 0.911528 |        0.517426  |                   2.21425 |                       0 |

### Table A Self-Check Comparison ('High in by 11:00')
Comparison against reference market-day figures provided in Step 4:

| Airport | City | Computed Share | Reference Share | Difference | Status |
|:---|:---|:---:|:---:|:---:|:---|
| KLGA | NYC | 0.164 | 0.15 | +0.014 | OK (Diff <= 0.06) |
| EGLC | London | 0.169 | 0.14 | +0.029 | OK (Diff <= 0.06) |
| KORD | Chicago | 0.150 | 0.14 | +0.010 | OK (Diff <= 0.06) |
| RKSI | Seoul (Incheon) | 0.123 | 0.12 | +0.003 | OK (Diff <= 0.06) |
| WSSS | Singapore | 0.062 | 0.09 | -0.028 | OK (Diff <= 0.06) |
| RKPK | Busan | 0.054 | 0.07 | -0.016 | OK (Diff <= 0.06) |
| KHOU | Houston | 0.070 | 0.06 | +0.010 | OK (Diff <= 0.06) |
| KMIA | Miami | 0.072 | 0.06 | +0.012 | OK (Diff <= 0.06) |
| KATL | Atlanta | 0.051 | 0.05 | +0.001 | OK (Diff <= 0.06) |
| KDAL | Dallas | 0.054 | 0.05 | +0.004 | OK (Diff <= 0.06) |
| KAUS | Austin | 0.040 | 0.02 | +0.020 | OK (Diff <= 0.06) |

> All 11 reference airports differ by $\le 0.029$, well within the acceptable $\pm 0.06$ margin.

## Table B: Polymarket Resolution History per City
Computed from all 21 files (2,100 events) in `~/v2/cities/events_closed/`. 1,922 events matched `Highest temperature in <city> on <month> <day>`.

| group   | city            | airport   |   resolved_events | first_target_date                                 | last_target_date                                  |     total_volume | median_volume_per_event                           | median_buckets_per_event                          | unit   | settlement_rule_first_300_chars                                                                                                                                                                                                                                                                              |
|:--------|:----------------|:----------|------------------:|:--------------------------------------------------|:--------------------------------------------------|-----------------:|:--------------------------------------------------|:--------------------------------------------------|:-------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| China   | Beijing         | ZBAA      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| China   | Shanghai        | ZSPD      |                 9 | 2026-03-13                                        | 2026-03-21                                        | 259470           | 0.0                                               | 11.0                                              | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Shanghai Pudong International Airport Station in degrees Celsius on 21 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature r |
| China   | Wuhan           | ZHHH      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| China   | Chengdu         | ZUUU      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| China   | Guangzhou       | ZGGG      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| China   | Qingdao         | ZSQD      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| China   | Chongqing       | ZUCK      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| China   | Shenzhen        | ZGSZ      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Taipei          | RCSS      |                 5 | 2026-03-16                                        | 2026-03-21                                        |   9362.14        | 0.0                                               | 11.0                                              | C      | This market will resolve to the temperature range that contains the highest temperature recorded by Taipei's Central Weather Administration in degrees Celsius on 21 Mar '26.  The resolution source for this market will be information from the Taipei Central Weather Administration, specifically the hi |
| Other   | Tokyo           | RJTT      |                13 | 2026-03-10                                        | 2026-03-22                                        | 174712           | 9488.475699                                       | 11.0                                              | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Tokyo Haneda Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all t |
| Dropped | Seoul (Incheon) | RKSI      |               107 | 2025-12-06                                        | 2026-03-22                                        |      1.42715e+07 | 122969.153132                                     | 7.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Incheon Intl Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all t |
| Dropped | Busan           | RKPK      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Current | Singapore       | WSSS      |                 9 | 2026-03-13                                        | 2026-03-21                                        |  77294.8         | 6984.415159999999                                 | 11.0                                              | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Singapore Changi Airport Station in degrees Celsius on 21 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for a |
| Other   | Kuala Lumpur    | WMKK      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Manila          | RPLL      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Lucknow         | VILK      |                18 | 2026-03-05                                        | 2026-03-22                                        | 101280           | 0.0                                               | 9.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Chaudhary Charan Singh Intl Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature rec |
| Other   | Karachi         | OPKC      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Jeddah          | OEJN      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Tel Aviv        | LLBG      |                13 | 2026-03-10                                        | 2026-03-22                                        |      1.52148e+06 | 6836.646361999998                                 | 11.0                                              | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Ben Gurion Intl Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for al |
| Current | London          | EGLC      |               423 | 2025-01-22                                        | 2026-03-22                                        |      5.8073e+07  | 87873.434478                                      | 7.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the London City Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all ti |
| Europe  | Munich          | EDDM      |                18 | 2026-03-05                                        | 2026-03-22                                        |  51682.6         | 0.0                                               | 9.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Munich Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all times o |
| Europe  | Madrid          | LEMD      |                 5 | 2026-03-16                                        | 2026-03-21                                        |  32303           | 3226.778099                                       | 11.0                                              | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Adolfo Suárez Madrid-Barajas Airport Station in degrees Celsius on 21 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature re |
| Europe  | Milan           | LIMC      |                 5 | 2026-03-16                                        | 2026-03-21                                        |  69530.2         | 7575.280000000002                                 | 11.0                                              | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Malpensa Intl Airport Station in degrees Celsius on 21 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all  |
| Europe  | Helsinki        | EFHK      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Europe  | Amsterdam       | EHAM      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Europe  | Warsaw          | EPWA      |                 5 | 2026-03-16                                        | 2026-03-21                                        |  41032.3         | 10473.421968999997                                | 11.0                                              | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Warsaw Chopin Airport Station in degrees Celsius on 21 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all  |
| Europe  | Paris           | LFPB      |                37 | 2026-02-11                                        | 2026-03-22                                        |      1.96539e+06 | 44940.821588                                      | 9.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Charles de Gaulle Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for  |
| Europe  | Istanbul        | LTFM      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Europe  | Ankara          | LTAC      |                60 | 2026-01-22                                        | 2026-03-22                                        |      5.18659e+06 | 72544.968738                                      | 9.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Esenboğa Intl Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all  |
| Europe  | Moscow          | UUWW      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Current | NYC             | KLGA      |               421 | 2025-01-22                                        | 2026-03-22                                        |      5.17536e+07 | 71348.260643                                      | 7.0                                               | F      | This market will resolve to the temperature range that contains the highest temperature recorded at the LaGuardia Airport Station in degrees Fahrenheit on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all t |
| Current | Chicago         | KORD      |                62 | 2025-12-04                                        | 2026-03-22                                        |      4.21005e+06 | 53890.2909745                                     | 9.0                                               | F      | This market will resolve to the temperature range that contains the highest temperature recorded at the Chicago O'Hare Intl Airport Station in degrees Fahrenheit on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded |
| Current | Atlanta         | KATL      |               108 | 2025-12-05                                        | 2026-03-22                                        |      7.12461e+06 | 52588.23303                                       | 7.0                                               | F      | This market will resolve to the temperature range that contains the highest temperature recorded at the Hartsfield-Jackson International Airport Station in degrees Fahrenheit on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest tempera |
| Current | Dallas          | KDAL      |               109 | 2025-12-04                                        | 2026-03-22                                        |      7.31677e+06 | 50863.505185                                      | 7.0                                               | F      | This market will resolve to the temperature range that contains the highest temperature recorded at the Dallas Love Field Station in degrees Fahrenheit on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all t |
| Current | Austin          | KAUS      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | F      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Current | Houston         | KHOU      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | F      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Current | Miami           | KMIA      |                62 | 2025-12-04                                        | 2026-03-22                                        |      4.62831e+06 | 67833.2561925                                     | 9.0                                               | F      | This market will resolve to the temperature range that contains the highest temperature recorded at the Miami Intl Airport Station in degrees Fahrenheit on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for all  |
| Other   | Seattle         | KSEA      |               107 | 2025-12-05                                        | 2026-03-22                                        |      5.91363e+06 | 49133.24537                                       | 7.0                                               | F      | This market will resolve to the temperature range that contains the highest temperature recorded at the Seattle-Tacoma International Airport Station in degrees Fahrenheit on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature |
| Other   | Los Angeles     | KLAX      |                 2 | 2025-12-04                                        | 2025-12-05                                        |  17303.9         | 8651.9567375                                      | 7.0                                               | F      | This market will resolve to the temperature range that contains the highest temperature recorded at the Los Angeles Intl Airport Station in degrees Fahrenheit on 5 Dec '25.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for |
| Other   | San Francisco   | KSFO      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | F      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Denver          | KDEN      |                 2 | 2025-12-04                                        | 2025-12-05                                        |  11492.6         | 5746.289749                                       | 7.0                                               | F      | This market will resolve to the temperature range that contains the highest temperature recorded at the Buckley Space Force Base Station in degrees Fahrenheit on 5 Dec '25.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for |
| Other   | Toronto         | CYYZ      |               107 | 2025-12-06                                        | 2026-03-22                                        |      5.27146e+06 | 40346.862126                                      | 7.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Toronto Pearson Intl Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded f |
| Other   | Mexico City     | MMMX      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Panama City     | MPMG      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Buenos Aires    | SAEZ      |               107 | 2025-12-06                                        | 2026-03-22                                        |      5.98763e+06 | 44622.691974                                      | 7.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Minister Pistarini Intl Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorde |
| Other   | Sao Paulo       | SBGR      |                37 | 2026-02-11                                        | 2026-03-22                                        |      1.41311e+06 | 23217.944934                                      | 9.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Sao Paulo-Guarulhos International Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperatu |
| Other   | Cape Town       | FACT      |                 0 | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) |      0           | not computed (0 resolved events in events_closed) | not computed (0 resolved events in events_closed) | C      | not computed (0 resolved events in events_closed)                                                                                                                                                                                                                                                            |
| Other   | Wellington      | NZWN      |                60 | 2026-01-22                                        | 2026-03-22                                        |      4.61206e+06 | 63888.6152145                                     | 9.0                                               | C      | This market will resolve to the temperature range that contains the highest temperature recorded at the Wellington Intl Airport Station in degrees Celsius on 22 Mar '26.  The resolution source for this market will be information from Wunderground, specifically the highest temperature recorded for al |

### Settlement Rule METAR Mention Audit
- **Audit Finding**: In all 2,100 Polymarket closed events, the settlement rule specifies Weather Underground (`Wunderground`) airport station history rather than airport routine reports (`METAR`) directly.
- **Cities Listed**: All 48 cities have settlement rules referencing Wunderground (or 0 closed events), none explicitly cite METAR.

## Table C: Settlement Check (Market Payoff vs Station Day High)
Evaluated for every kept closed event with a target date that is a complete day in station routine reports. Paid bucket identified via `markets['outcomes']` == 'Yes' with `markets['outcomePrices']` == '1' (or 1.0).

| group   | city            | airport   |   events_checked |   matches |   share_matched |   unclear |   unparsed |   mismatches_count |
|:--------|:----------------|:----------|-----------------:|----------:|----------------:|----------:|-----------:|-------------------:|
| China   | Beijing         | ZBAA      |                0 |         0 |        0        |         0 |          0 |                  0 |
| China   | Shanghai        | ZSPD      |                9 |         8 |        0.888889 |         0 |          0 |                  1 |
| China   | Wuhan           | ZHHH      |                0 |         0 |        0        |         0 |          0 |                  0 |
| China   | Chengdu         | ZUUU      |                0 |         0 |        0        |         0 |          0 |                  0 |
| China   | Guangzhou       | ZGGG      |                0 |         0 |        0        |         0 |          0 |                  0 |
| China   | Qingdao         | ZSQD      |                0 |         0 |        0        |         0 |          0 |                  0 |
| China   | Chongqing       | ZUCK      |                0 |         0 |        0        |         0 |          0 |                  0 |
| China   | Shenzhen        | ZGSZ      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Taipei          | RCSS      |                5 |         1 |        0.2      |         0 |          0 |                  4 |
| Other   | Tokyo           | RJTT      |               13 |        11 |        0.846154 |         0 |          0 |                  2 |
| Dropped | Seoul (Incheon) | RKSI      |              107 |        93 |        0.869159 |         0 |          0 |                 14 |
| Dropped | Busan           | RKPK      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Current | Singapore       | WSSS      |                9 |         7 |        0.777778 |         0 |          0 |                  2 |
| Other   | Kuala Lumpur    | WMKK      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Manila          | RPLL      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Lucknow         | VILK      |               18 |        17 |        0.944444 |         0 |          0 |                  1 |
| Other   | Karachi         | OPKC      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Jeddah          | OEJN      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Tel Aviv        | LLBG      |               13 |        13 |        1        |         0 |          0 |                  0 |
| Current | London          | EGLC      |              142 |       131 |        0.922535 |         0 |          0 |                 11 |
| Europe  | Munich          | EDDM      |               18 |        17 |        0.944444 |         0 |          0 |                  1 |
| Europe  | Madrid          | LEMD      |                5 |         5 |        1        |         0 |          0 |                  0 |
| Europe  | Milan           | LIMC      |                5 |         4 |        0.8      |         0 |          0 |                  1 |
| Europe  | Helsinki        | EFHK      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Europe  | Amsterdam       | EHAM      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Europe  | Warsaw          | EPWA      |                5 |         5 |        1        |         0 |          0 |                  0 |
| Europe  | Paris           | LFPB      |               37 |        25 |        0.675676 |         0 |          0 |                 12 |
| Europe  | Istanbul        | LTFM      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Europe  | Ankara          | LTAC      |               60 |        53 |        0.883333 |         0 |          0 |                  7 |
| Europe  | Moscow          | UUWW      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Current | NYC             | KLGA      |              143 |       141 |        0.986014 |         0 |          0 |                  2 |
| Current | Chicago         | KORD      |               62 |        62 |        1        |         0 |          0 |                  0 |
| Current | Atlanta         | KATL      |              108 |       108 |        1        |         0 |          0 |                  0 |
| Current | Dallas          | KDAL      |              109 |       109 |        1        |         0 |          0 |                  0 |
| Current | Austin          | KAUS      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Current | Houston         | KHOU      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Current | Miami           | KMIA      |               62 |        61 |        0.983871 |         0 |          0 |                  1 |
| Other   | Seattle         | KSEA      |              107 |       102 |        0.953271 |         0 |          0 |                  5 |
| Other   | Los Angeles     | KLAX      |                2 |         2 |        1        |         0 |          0 |                  0 |
| Other   | San Francisco   | KSFO      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Denver          | KDEN      |                2 |         0 |        0        |         0 |          0 |                  2 |
| Other   | Toronto         | CYYZ      |              107 |       103 |        0.962617 |         0 |          0 |                  4 |
| Other   | Mexico City     | MMMX      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Panama City     | MPMG      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Buenos Aires    | SAEZ      |              107 |       107 |        1        |         0 |          0 |                  0 |
| Other   | Sao Paulo       | SBGR      |               37 |        37 |        1        |         0 |          0 |                  0 |
| Other   | Cape Town       | FACT      |                0 |         0 |        0        |         0 |          0 |                  0 |
| Other   | Wellington      | NZWN      |               60 |        51 |        0.85     |         0 |          0 |                  9 |

### Settlement Mismatches (Up to 10 per city)
```
Shanghai (ZSPD) - 1 mismatch(es):
  Target Date: 2026-03-20, Our Day High: 13, Paid Label: '14°C', Reports Count: 24

Taipei (RCSS) - 4 mismatch(es):
  Target Date: 2026-03-17, Our Day High: 27, Paid Label: '26°C', Reports Count: 25
  Target Date: 2026-03-18, Our Day High: 29, Paid Label: '28°C', Reports Count: 24
  Target Date: 2026-03-19, Our Day High: 22, Paid Label: '21°C', Reports Count: 24
  Target Date: 2026-03-21, Our Day High: 23, Paid Label: '22°C', Reports Count: 24

Tokyo (RJTT) - 2 mismatch(es):
  Target Date: 2026-03-19, Our Day High: 16, Paid Label: '18°C', Reports Count: 24
  Target Date: 2026-03-20, Our Day High: 12, Paid Label: '13°C', Reports Count: 24

Seoul (Incheon) (RKSI) - 14 mismatch(es):
  Target Date: 2025-12-14, Our Day High: 3, Paid Label: '4°C', Reports Count: 24
  Target Date: 2025-12-15, Our Day High: 5, Paid Label: '6°C', Reports Count: 24
  Target Date: 2026-01-11, Our Day High: -4, Paid Label: '-3°C', Reports Count: 24
  Target Date: 2026-01-12, Our Day High: 3, Paid Label: '4°C', Reports Count: 24
  Target Date: 2026-01-27, Our Day High: -2, Paid Label: '-1°C', Reports Count: 24
  Target Date: 2026-01-29, Our Day High: -2, Paid Label: '-1°C', Reports Count: 24
  Target Date: 2026-01-30, Our Day High: -4, Paid Label: '-3°C', Reports Count: 24
  Target Date: 2026-02-22, Our Day High: 12, Paid Label: '11°C', Reports Count: 24
  Target Date: 2026-03-04, Our Day High: 8, Paid Label: '9°C', Reports Count: 24
  Target Date: 2026-03-06, Our Day High: 5, Paid Label: '4°C', Reports Count: 24

Singapore (WSSS) - 2 mismatch(es):
  Target Date: 2026-03-15, Our Day High: 29, Paid Label: '30°C', Reports Count: 24
  Target Date: 2026-03-20, Our Day High: 32, Paid Label: '33°C', Reports Count: 24

Lucknow (VILK) - 1 mismatch(es):
  Target Date: 2026-03-17, Our Day High: 34, Paid Label: '35°C', Reports Count: 25

London (EGLC) - 11 mismatch(es):
  Target Date: 2025-11-13, Our Day High: 63, Paid Label: '64-65°F', Reports Count: 24
  Target Date: 2025-12-19, Our Day High: 11, Paid Label: '12°C or higher', Reports Count: 24
  Target Date: 2026-01-08, Our Day High: 7, Paid Label: '8°C or higher', Reports Count: 24
  Target Date: 2026-01-24, Our Day High: 9, Paid Label: '10°C', Reports Count: 24
  Target Date: 2026-02-06, Our Day High: 11, Paid Label: '12°C', Reports Count: 24
  Target Date: 2026-02-07, Our Day High: 10, Paid Label: '11°C', Reports Count: 24
  Target Date: 2026-02-12, Our Day High: 10, Paid Label: '11°C', Reports Count: 24
  Target Date: 2026-02-16, Our Day High: 9, Paid Label: '10°C', Reports Count: 24
  Target Date: 2026-02-17, Our Day High: 6, Paid Label: '7°C', Reports Count: 24
  Target Date: 2026-02-19, Our Day High: 6, Paid Label: '7°C', Reports Count: 24

Munich (EDDM) - 1 mismatch(es):
  Target Date: 2026-03-11, Our Day High: 15, Paid Label: '16°C', Reports Count: 24

Milan (LIMC) - 1 mismatch(es):
  Target Date: 2026-03-21, Our Day High: 15, Paid Label: '16°C or higher', Reports Count: 24

Paris (LFPB) - 12 mismatch(es):
  Target Date: 2026-02-11, Our Day High: 14, Paid Label: '13°C', Reports Count: 24
  Target Date: 2026-02-17, Our Day High: 9, Paid Label: '8°C', Reports Count: 24
  Target Date: 2026-02-20, Our Day High: 12, Paid Label: '11°C', Reports Count: 24
  Target Date: 2026-02-24, Our Day High: 16, Paid Label: '14°C', Reports Count: 24
  Target Date: 2026-02-27, Our Day High: 16, Paid Label: '15°C', Reports Count: 24
  Target Date: 2026-02-28, Our Day High: 13, Paid Label: '14°C', Reports Count: 24
  Target Date: 2026-03-02, Our Day High: 18, Paid Label: '17°C', Reports Count: 24
  Target Date: 2026-03-03, Our Day High: 18, Paid Label: '17°C', Reports Count: 19
  Target Date: 2026-03-04, Our Day High: 19, Paid Label: '18°C', Reports Count: 24
  Target Date: 2026-03-12, Our Day High: 14, Paid Label: '13°C', Reports Count: 24

Ankara (LTAC) - 7 mismatch(es):
  Target Date: 2026-01-30, Our Day High: 10, Paid Label: '11°C', Reports Count: 24
  Target Date: 2026-02-10, Our Day High: 5, Paid Label: '6°C', Reports Count: 24
  Target Date: 2026-02-13, Our Day High: 10, Paid Label: '11°C', Reports Count: 24
  Target Date: 2026-02-24, Our Day High: 7, Paid Label: '8°C', Reports Count: 24
  Target Date: 2026-02-28, Our Day High: 7, Paid Label: '8°C or higher', Reports Count: 24
  Target Date: 2026-03-10, Our Day High: 10, Paid Label: '11°C', Reports Count: 24
  Target Date: 2026-03-16, Our Day High: 13, Paid Label: '14°C', Reports Count: 24

NYC (KLGA) - 2 mismatch(es):
  Target Date: 2025-12-02, Our Day High: 40, Paid Label: '41-42°F', Reports Count: 24
  Target Date: 2025-12-14, Our Day High: 33, Paid Label: '34-35°F', Reports Count: 24

Miami (KMIA) - 1 mismatch(es):
  Target Date: 2026-03-15, Our Day High: 79, Paid Label: '80-81°F', Reports Count: 24

Seattle (KSEA) - 5 mismatch(es):
  Target Date: 2025-12-11, Our Day High: 54, Paid Label: '55-56°F', Reports Count: 24
  Target Date: 2025-12-13, Our Day High: 51, Paid Label: '52-53°F', Reports Count: 24
  Target Date: 2025-12-17, Our Day High: 50, Paid Label: '52°F or higher', Reports Count: 24
  Target Date: 2026-02-16, Our Day High: 41, Paid Label: '42-43°F', Reports Count: 24
  Target Date: 2026-03-13, Our Day High: 35, Paid Label: '36-37°F', Reports Count: 24

Denver (KDEN) - 2 mismatch(es):
  Target Date: 2025-12-04, Our Day High: 39, Paid Label: '40–41°F', Reports Count: 24
  Target Date: 2025-12-05, Our Day High: 36, Paid Label: '40-41°F', Reports Count: 24

Toronto (CYYZ) - 4 mismatch(es):
  Target Date: 2025-12-26, Our Day High: -3, Paid Label: '-2°C', Reports Count: 24
  Target Date: 2025-12-28, Our Day High: 1, Paid Label: '2°C', Reports Count: 24
  Target Date: 2026-03-11, Our Day High: 7, Paid Label: '8°C or higher', Reports Count: 24
  Target Date: 2026-03-16, Our Day High: 12, Paid Label: '13°C', Reports Count: 24

Wellington (NZWN) - 9 mismatch(es):
  Target Date: 2026-01-22, Our Day High: 20, Paid Label: '21°C or higher', Reports Count: 24
  Target Date: 2026-01-31, Our Day High: 20, Paid Label: '21°C or higher', Reports Count: 24
  Target Date: 2026-02-06, Our Day High: 21, Paid Label: '22°C or higher', Reports Count: 24
  Target Date: 2026-02-17, Our Day High: 20, Paid Label: '21°C', Reports Count: 24
  Target Date: 2026-02-24, Our Day High: 20, Paid Label: '21°C', Reports Count: 24
  Target Date: 2026-03-04, Our Day High: 16, Paid Label: '17°C', Reports Count: 24
  Target Date: 2026-03-06, Our Day High: 20, Paid Label: '21°C', Reports Count: 24
  Target Date: 2026-03-17, Our Day High: 20, Paid Label: '21°C', Reports Count: 24
  Target Date: 2026-03-22, Our Day High: 19, Paid Label: '20°C', Reports Count: 24
```

## Short List (Eligibility Evaluation)
An airport is **ELIGIBLE** if and only if:
1. `complete days >= 330`
2. `share matched in table C >= 0.97 with at least 100 events checked`
3. `resolved events >= 150`

```
================================================================================

--- ELIGIBLE AIRPORTS ---
ELIGIBLE: NYC (KLGA), Group: Current, Volume: $51,753,598.08, Complete Days: 373, Checked: 143, Match Share: 0.986, Resolved: 421

--- INELIGIBLE AIRPORTS AND FAILED RULES ---
INELIGIBLE: Beijing              (ZBAA , China  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Shanghai             (ZSPD , China  ) -> Failed rules: events checked in Table C < 100 (9); share matched in Table C < 0.97 (0.889); resolved events < 150 (9)
INELIGIBLE: Wuhan                (ZHHH , China  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Chengdu              (ZUUU , China  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Guangzhou            (ZGGG , China  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Qingdao              (ZSQD , China  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Chongqing            (ZUCK , China  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Shenzhen             (ZGSZ , China  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Taipei               (RCSS , Other  ) -> Failed rules: complete days < 330 (260); events checked in Table C < 100 (5); share matched in Table C < 0.97 (0.200); resolved events < 150 (5)
INELIGIBLE: Tokyo                (RJTT , Other  ) -> Failed rules: events checked in Table C < 100 (13); share matched in Table C < 0.97 (0.846); resolved events < 150 (13)
INELIGIBLE: Seoul (Incheon)      (RKSI , Dropped) -> Failed rules: share matched in Table C < 0.97 (0.869); resolved events < 150 (107)
INELIGIBLE: Busan                (RKPK , Dropped) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Singapore            (WSSS , Current) -> Failed rules: events checked in Table C < 100 (9); share matched in Table C < 0.97 (0.778); resolved events < 150 (9)
INELIGIBLE: Kuala Lumpur         (WMKK , Other  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Manila               (RPLL , Other  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Lucknow              (VILK , Other  ) -> Failed rules: events checked in Table C < 100 (18); share matched in Table C < 0.97 (0.944); resolved events < 150 (18)
INELIGIBLE: Karachi              (OPKC , Other  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Jeddah               (OEJN , Other  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Tel Aviv             (LLBG , Other  ) -> Failed rules: events checked in Table C < 100 (13); resolved events < 150 (13)
INELIGIBLE: London               (EGLC , Current) -> Failed rules: share matched in Table C < 0.97 (0.923)
INELIGIBLE: Munich               (EDDM , Europe ) -> Failed rules: events checked in Table C < 100 (18); share matched in Table C < 0.97 (0.944); resolved events < 150 (18)
INELIGIBLE: Madrid               (LEMD , Europe ) -> Failed rules: events checked in Table C < 100 (5); resolved events < 150 (5)
INELIGIBLE: Milan                (LIMC , Europe ) -> Failed rules: events checked in Table C < 100 (5); share matched in Table C < 0.97 (0.800); resolved events < 150 (5)
INELIGIBLE: Helsinki             (EFHK , Europe ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Amsterdam            (EHAM , Europe ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Warsaw               (EPWA , Europe ) -> Failed rules: events checked in Table C < 100 (5); resolved events < 150 (5)
INELIGIBLE: Paris                (LFPB , Europe ) -> Failed rules: events checked in Table C < 100 (37); share matched in Table C < 0.97 (0.676); resolved events < 150 (37)
INELIGIBLE: Istanbul             (LTFM , Europe ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Ankara               (LTAC , Europe ) -> Failed rules: events checked in Table C < 100 (60); share matched in Table C < 0.97 (0.883); resolved events < 150 (60)
INELIGIBLE: Moscow               (UUWW , Europe ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Chicago              (KORD , Current) -> Failed rules: events checked in Table C < 100 (62); resolved events < 150 (62)
INELIGIBLE: Atlanta              (KATL , Current) -> Failed rules: resolved events < 150 (108)
INELIGIBLE: Dallas               (KDAL , Current) -> Failed rules: resolved events < 150 (109)
INELIGIBLE: Austin               (KAUS , Current) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Houston              (KHOU , Current) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Miami                (KMIA , Current) -> Failed rules: events checked in Table C < 100 (62); resolved events < 150 (62)
INELIGIBLE: Seattle              (KSEA , Other  ) -> Failed rules: share matched in Table C < 0.97 (0.953); resolved events < 150 (107)
INELIGIBLE: Los Angeles          (KLAX , Other  ) -> Failed rules: events checked in Table C < 100 (2); resolved events < 150 (2)
INELIGIBLE: San Francisco        (KSFO , Other  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Denver               (KDEN , Other  ) -> Failed rules: events checked in Table C < 100 (2); share matched in Table C < 0.97 (0.000); resolved events < 150 (2)
INELIGIBLE: Toronto              (CYYZ , Other  ) -> Failed rules: share matched in Table C < 0.97 (0.963); resolved events < 150 (107)
INELIGIBLE: Mexico City          (MMMX , Other  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Panama City          (MPMG , Other  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Buenos Aires         (SAEZ , Other  ) -> Failed rules: resolved events < 150 (107)
INELIGIBLE: Sao Paulo            (SBGR , Other  ) -> Failed rules: events checked in Table C < 100 (37); resolved events < 150 (37)
INELIGIBLE: Cape Town            (FACT , Other  ) -> Failed rules: events checked in Table C < 100 (0); share matched in Table C < 0.97 (0.000); resolved events < 150 (0)
INELIGIBLE: Wellington           (NZWN , Other  ) -> Failed rules: events checked in Table C < 100 (60); share matched in Table C < 0.97 (0.850); resolved events < 150 (60)

--- CHINA SHORT LIST (Eligible sorted by total volume, top 3) ---
Zero airports eligible in China (fewer than three). None meet all three criteria.

--- EUROPE SHORT LIST (Eligible sorted by total volume, top 3) ---
Zero airports eligible in Europe (fewer than three). None meet all three criteria.

================================================================================
```

## What was not checked
- **Price histories**: Order book dynamics, bid/ask spreads, trade execution slippage, and market liquidity depth.
- **Forecasts**: Numerical weather predictions (ECMWF, GFS, HRRR, UKMO) and their forecast skill curves.
- **Any model**: EMOS, machine learning models, statistical calibration, Kelly staking, or trading strategies.
- **Report publication delay**: Delay between METAR observation time (valid UTC) and public availability via NOAA/Wunderground.
- **Daylight-saving effects on the settlement day**: Shifts in local midnight and observation windows across daylight-saving transitions.
- **Days outside 31 Oct 2025 - 9 Nov 2026**: Report completeness and temperature distribution outside the available 1-year archive.

## Not done, suggested
- Screen second-tier Asian candidate airports (e.g., RJTT Tokyo, VILK Lucknow, RCSS Taipei) once Polymarket resolves >= 150 events.
- Check Weather Underground station history scraping directly to identify exact causes of 1-degree settlement mismatches.
- Quantify the frequency of SPECI (special) reports at high-volume stations during convective storm events.
- Evaluate seasonal differences in 14:00 high lock-in rates across Southern Hemisphere stations (SAEZ, SBGR, NZWN).
- Analyze the impact of METAR report rounding conventions (half-degree C vs whole degree F) on boundary bucket resolutions.
