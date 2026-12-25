# Similar Returns, Similar Holdings? A Partial Membership Approach to Comparing Mutual Funds

Sonya Lakhani and Jared N. Lakhani (2026), arXiv:2612.41277. Replication results.

Verdicts: **R** reproduced (within 10% with the same sign and the paper's qualitative result holds), **P** partially reproduced, **N** not reproduced (opposite sign, more than 50% away, or a ranking, count or direction that does not hold).

## Summary

| experiment | R | P | N |
|---|---|---|---|
| Fund sample construction, monthly return series, and holdings-overlap measurement from SEC data | 20 | 0 | 12 |
| Bayesian estimation of the scaled-Dirichlet partial membership (PM) model on development-fund returns, with K selection by membership-marginal WAIC | 6 | 9 | 27 |
| Sharpe returns-based style analysis: long-only and signed ETF weight estimation for all 326 funds | 3 | 2 | 0 |
| Estimating held-out funds' PM membership weights from the conditional posterior and computing PM test similarity scores | 7 | 7 | 0 |
| Peer-ranking accuracy in the development sample: PM vs Sharpe, return correlation and random baselines | 173 | 5 | 8 |
| Peer-ranking accuracy in the held-out sample, PM-Sharpe disagreement analysis, and the earlier-holdings benchmark | 225 | 6 | 9 |
| Selecting the least-similar peer: later holdings overlap of the lowest-ranked peer (development and held-out samples) | 60 | 17 | 3 |
| Forecasting the amount of later holdings overlap: OLS regressions on similarity scores with three evaluation groups and a carry-forward benchmark | 149 | 10 | 29 |
| Sensitivity of overlap forecasts to the regression specification: quadratic spline-ridge models | 105 | 10 | 33 |
| Holdings concentration of two-fund portfolios formed with the least-similar selected peers (Herfindahl index) | 193 | 13 | 1 |

The development-sample and held-out peer rankings by accuracy and Spearman correlation are reproduced: PM ranks first in every quarter under both overlap measures. The selected number of profiles, the Appendix B shape and scale estimates, and the gain from adding PM to the OLS forecasts in 2025 are not.

## Fund sample construction, monthly return series, and holdings-overlap measurement from SEC data

Cohort, return windows, benchmark returns and later holdings overlap (s. 3.1, s. 3.5, Tables 2 and 19).

| sample | quantity | replicated / paper |
|---|---|---|
| development | families | 16 / 16 R |
| development | portfolios | 148 / 148 R |
| development | complete_funds_eval_2024 | 145 / 145 R |
| development | complete_funds_eval_2025 | 144 / 144 R |
| held_out | families | 18 / 18 R |
| held_out | portfolios | 178 / 178 R |
| held_out | complete_funds_eval_2024 | 173 / 173 R |
| held_out | complete_funds_eval_2025 | 155 / 155 R |

Rerunning the first-quarter 2022 screen, 147 of 148 development and 177 of 178 held-out portfolios pass it, and for all of those the share-class rule picks the class listed in Table 19. The screen as implemented passes 1,529 portfolios in total (1,473 with the required history).

Funds and cross-family pairs with usable later holdings (Tables 4-7 and 13):

| sample | measure | quarter | funds | pairs | mean overlap (%) |
|---|---|---|---|---|---|
| development | size-industry | 2025Q1 | 137 / 138 N | 3249 / 3299 N | 26.35 |
| development | size-industry | 2025Q2 | 137 / 138 N | 3214 / 3265 N | 26.11 |
| development | size-industry | 2026Q1 | 135 / 136 N | 3146 / 3157 N | 26.43 |
| development | exact stock | 2025Q1 | 144 / 144 R | 3394 / 3394 R | 7.85 |
| development | exact stock | 2025Q2 | 142 / 142 R | 3293 / 3293 R | 7.87 |
| development | exact stock | 2026Q1 | 140 / 140 R | 3221 / 3221 R | 8.46 |
| held_out | size-industry | 2025Q1 | 152 / 155 N | 3518 / 3681 N | 26.24 |
| held_out | size-industry | 2025Q2 | 148 / 154 N | 3000 / 3290 N | 26.08 |
| held_out | size-industry | 2026Q1 | 143 / 141 N | 2997 / 2917 N | 25.14 |
| held_out | exact stock | 2025Q1 | 164 / 164 R | 4128 / 4128 R | 7.22 |
| held_out | exact stock | 2025Q2 | 161 / 161 R | 3623 / 3623 R | 7.69 |
| held_out | exact stock | 2026Q1 | 147 / 147 R | 3163 / 3163 R | 7.75 |

Exact-stock counts equal the paper's in every cell. Size-and-industry counts do not, so they are marked N (an exact count), although none differs by more than 10%.

## Bayesian estimation of the scaled-Dirichlet partial membership (PM) model on development-fund returns, with K selection by membership-marginal WAIC

Four chains of 20,000 iterations (10,000 discarded, every 50th kept) for every K from 2 to 15 in the four return windows (s. 2.2, s. 4.1.1, s. 5, Appendix B). Profile estimates use the label alignment of s. 2.2.

| window | months | funds | selected K / paper | WAIC_m at selected K | WAIC_m at paper K | chain log-likelihood range, selected K | same, paper K |
|---|---|---|---|---|---|---|---|
| eval_2024 | 2022-03 to 2024-08 | 145 | 7 / 11 N | 13450 | 15021 | 17 | 40 |
| eval_2025 | 2023-03 to 2025-08 | 144 | 13 / 8 N | 12689 | 13732 | 73 | 78 |
| fit_2024 | 2020-03 to 2022-02 | 148 | 9 / 6 N | 11410 | 11744 | 17 | 14 |
| fit_2025 | 2020-03 to 2023-02 | 148 | 12 / 11 N | 16850 | 24129 | 44 | 123 |

`exp2_waic.csv` and `exp2_waic.png` give the whole grid. The range between the chains' mean log likelihoods is large in many fits: chains settle in different posterior modes. WAIC_m then varies irregularly with K, so the selected K is not a stable quantity here.

Posterior means of a and rho at the paper's K (Appendix B), compared after sorting because profile labels are arbitrary:

| window | K | rank | a: replicated / paper | rho: replicated / paper |
|---|---|---|---|---|
| eval_2024 | 11 | 1 | 0.02 / 0.21 N | 0.58 / 0.77 P |
| eval_2024 | 11 | 2 | 0.03 / 0.23 N | 1.00 / 0.92 R |
| eval_2024 | 11 | 3 | 0.05 / 0.24 N | 1.10 / 0.93 P |
| eval_2024 | 11 | 4 | 0.06 / 0.26 N | 1.44 / 0.95 N |
| eval_2024 | 11 | 5 | 0.18 / 0.30 P | 3.92 / 1.00 N |
| eval_2024 | 11 | 6 | 0.31 / 0.42 P | 4.20 / 1.06 N |
| eval_2024 | 11 | 7 | 0.34 / 0.52 P | 4.62 / 1.10 N |
| eval_2024 | 11 | 8 | 0.46 / 0.56 P | 7.20 / 1.35 N |
| eval_2024 | 11 | 9 | 0.74 / 0.68 R | 9.03 / 1.37 N |
| eval_2024 | 11 | 10 | 0.83 / 0.83 R | 13.93 / 1.39 N |
| eval_2024 | 11 | 11 | 1.53 / 0.87 N | 26.42 / 1.46 N |
| eval_2025 | 8 | 1 | 0.05 / 0.24 N | 0.25 / 1.00 N |
| eval_2025 | 8 | 2 | 0.06 / 0.28 N | 0.48 / 1.35 N |
| eval_2025 | 8 | 3 | 0.12 / 0.28 N | 0.54 / 1.40 N |
| eval_2025 | 8 | 4 | 0.27 / 0.41 P | 0.65 / 1.94 N |
| eval_2025 | 8 | 5 | 0.45 / 0.43 R | 0.76 / 2.05 N |
| eval_2025 | 8 | 6 | 0.49 / 0.47 R | 1.00 / 2.98 N |
| eval_2025 | 8 | 7 | 0.90 / 0.78 P | 1.07 / 3.14 N |
| eval_2025 | 8 | 8 | 0.92 / 0.78 P | 3.49 / 3.71 R |

## Sharpe returns-based style analysis: long-only and signed ETF weight estimation for all 326 funds

Constrained least squares of centred fund returns on the 20 centred ETF returns (s. 1.3, s. 3.3).

| decision window | sample | variant | funds | max abs(sum - 1) | min weight | mean number of positive weights | median R2 |
|---|---|---|---|---|---|---|---|
| eval_2024 | development | long_only | 145 | 3.3e-16 | 0.00 | 6.99 | 0.980 |
| eval_2024 | development | signed | 145 | 8.7e-14 | -7.06 | 10.26 | 0.993 |
| eval_2024 | held_out | long_only | 173 | 2.2e-16 | 0.00 | 6.68 | 0.976 |
| eval_2024 | held_out | signed | 173 | 1.5e-13 | -6.93 | 10.15 | 0.991 |
| eval_2025 | development | long_only | 144 | 2.2e-16 | 0.00 | 6.97 | 0.974 |
| eval_2025 | development | signed | 144 | 3.2e-14 | -5.12 | 10.08 | 0.991 |
| eval_2025 | held_out | long_only | 155 | 3.3e-16 | 0.00 | 6.45 | 0.954 |
| eval_2025 | held_out | signed | 155 | 4.2e-14 | -4.77 | 9.90 | 0.985 |

The free-intercept fit on raw returns gives the same weights as the centred fit (s. 1.3); largest difference 4.5e-13. Weights quoted in the paper (2026 Q1 case funds, %):

| fund | ETF | replicated / paper |
|---|---|---|
| CSMIX | IWN | 84.2 / 82.0 R |
| CSMIX | IWO | 4.3 / 6.0 P |
| CSMIX | XLY | 8.7 / 10.0 P |
| BPTRX | XLY | 100.0 / 100.0 R |
| GREIX | VNQ | 85.6 / 85.0 R |

## Estimating held-out funds' PM membership weights from the conditional posterior and computing PM test similarity scores

S = 300 development draws and M = 8 membership draws per fund and draw (s. 3.4).

| decision window | K | funds | draws per fund | mean largest weight | mean pair score | min | max | mean gap between half-sample scores |
|---|---|---|---|---|---|---|---|---|
| eval_2024 | 7 | 173 | 2400 | 0.503 | 0.445 | 0.091 | 0.931 | 0.0026 |
| eval_2025 | 13 | 155 | 2400 | 0.464 | 0.401 | 0.096 | 0.903 | 0.0028 |

Values quoted in the paper for 2026 Q1 (weights in %), with the selected K = 13 and with the paper's K = 8:

| fund | quantity | selected K | paper's K |
|---|---|---|---|
| SAGAX/BPTRX | pm_similarity | 0.517 / 0.489 R | 0.532 / 0.489 R |
| GREIX/STSEX | pm_similarity | 0.196 / 0.169 P | 0.146 / 0.169 P |
| GREIX/STSEX | sharpe_similarity | 0.089 / 0.097 R | 0.089 / 0.097 R |
| SAGAX | largest_membership_pct | 72.129 / 70.000 R | 74.033 / 70.000 R |
| BPTRX | largest_membership_pct | 35.792 / 31.700 P | 39.709 / 31.700 P |
| GREIX | largest_membership_pct | 69.443 / 64.000 R | 77.128 / 64.000 P |
| STSEX | largest_membership_pct | 28.086 / 54.000 P | 41.408 / 54.000 P |

## Peer-ranking accuracy in the development sample: PM vs Sharpe, return correlation and random baselines

Tables 4 and 5. Cells are replicated / paper and verdict. PM uses the selected K.

**Pairwise ordering accuracy (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 72.86 / 73.06 R | 72.88 / 72.74 R | 77.69 / 76.90 R |
| size-industry | long-only Sharpe | 69.07 / 68.99 R | 69.06 / 68.72 R | 71.48 / 71.35 R |
| size-industry | signed Sharpe | 58.18 / 57.63 R | 58.00 / 57.36 R | 59.23 / 58.48 R |
| size-industry | return correlation | 68.50 / 68.53 R | 68.14 / 67.89 R | 69.81 / 69.63 R |
| size-industry | random | 50.00 / 50.00 R | 50.00 / 50.00 R | 50.00 / 50.00 R |
| exact stock | PM | 70.91 / 71.49 R | 70.80 / 71.33 R | 75.16 / 74.46 R |
| exact stock | long-only Sharpe | 68.58 / 68.30 R | 68.27 / 68.01 R | 71.45 / 71.48 R |
| exact stock | signed Sharpe | 58.78 / 58.54 R | 58.32 / 58.09 R | 60.81 / 60.27 R |
| exact stock | return correlation | 67.32 / 67.35 R | 67.16 / 67.17 R | 68.30 / 68.32 R |
| exact stock | random | 50.00 / 50.00 R | 50.00 / 50.00 R | 50.00 / 50.00 R |

**Spearman rank correlation**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 0.609 / 0.615 R | 0.609 / 0.607 R | 0.713 / 0.698 R |
| size-industry | long-only Sharpe | 0.527 / 0.523 R | 0.527 / 0.518 R | 0.584 / 0.582 R |
| size-industry | signed Sharpe | 0.231 / 0.219 R | 0.226 / 0.213 R | 0.264 / 0.241 R |
| size-industry | return correlation | 0.495 / 0.495 R | 0.487 / 0.481 R | 0.524 / 0.519 R |
| size-industry | random | 0.000 / 0.000 R | 0.000 / 0.000 R | 0.000 / 0.000 R |
| exact stock | PM | 0.521 / 0.540 R | 0.520 / 0.537 R | 0.621 / 0.610 R |
| exact stock | long-only Sharpe | 0.478 / 0.470 R | 0.473 / 0.465 R | 0.551 / 0.552 R |
| exact stock | signed Sharpe | 0.227 / 0.222 R | 0.217 / 0.213 R | 0.288 / 0.275 R |
| exact stock | return correlation | 0.428 / 0.429 R | 0.425 / 0.426 R | 0.451 / 0.451 R |
| exact stock | random | 0.000 / 0.000 R | 0.000 / 0.000 R | 0.000 / 0.000 R |

**Mean later overlap of the top 3 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 53.01 / 53.47 R | 52.80 / 53.06 R | 54.39 / 53.28 R |
| size-industry | long-only Sharpe | 51.81 / 52.04 R | 51.77 / 51.85 R | 52.74 / 53.23 R |
| size-industry | signed Sharpe | 42.24 / 42.31 R | 42.34 / 41.99 R | 43.46 / 44.03 R |
| size-industry | return correlation | 53.76 / 53.78 R | 53.40 / 53.27 R | 54.42 / 54.48 R |
| size-industry | random | 26.03 / 25.91 R | 25.77 / 25.82 R | 25.98 / 25.92 R |
| exact stock | PM | 22.25 / 22.48 R | 22.41 / 22.54 R | 24.13 / 23.77 R |
| exact stock | long-only Sharpe | 21.66 / 21.83 R | 21.79 / 21.96 R | 23.22 / 23.39 R |
| exact stock | signed Sharpe | 16.11 / 16.57 R | 16.24 / 16.76 R | 18.62 / 19.27 R |
| exact stock | return correlation | 22.74 / 22.81 R | 22.88 / 22.98 R | 24.41 / 24.46 R |
| exact stock | random | 7.49 / 7.52 R | 7.51 / 7.55 R | 8.04 / 8.06 R |

**Mean later overlap of the top 5 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 49.44 / 50.08 N | 49.25 / 49.84 N | 51.19 / 50.73 R |
| size-industry | long-only Sharpe | 49.07 / 48.91 R | 48.79 / 48.64 R | 49.79 / 50.10 R |
| size-industry | signed Sharpe | 40.23 / 39.60 R | 40.07 / 39.39 R | 40.27 / 39.95 R |
| size-industry | return correlation | 49.91 / 49.93 R | 49.57 / 49.44 R | 50.46 / 50.36 R |
| size-industry | random | 26.03 / 25.91 R | 25.77 / 25.82 R | 25.98 / 25.92 R |
| exact stock | PM | 19.81 / 20.40 N | 19.92 / 20.56 N | 21.99 / 21.89 R |
| exact stock | long-only Sharpe | 19.74 / 19.68 R | 19.85 / 19.81 R | 21.24 / 21.36 R |
| exact stock | signed Sharpe | 14.60 / 14.54 R | 14.63 / 14.64 R | 16.66 / 16.62 R |
| exact stock | return correlation | 20.28 / 20.34 R | 20.37 / 20.46 R | 21.91 / 21.96 N |
| exact stock | random | 7.49 / 7.52 R | 7.51 / 7.55 R | 8.04 / 8.06 R |

**Mean later overlap of the top 10 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 44.17 / 44.84 R | 43.96 / 44.61 R | 46.16 / 45.89 R |
| size-industry | long-only Sharpe | 43.76 / 43.74 R | 43.56 / 43.55 R | 45.38 / 45.18 R |
| size-industry | signed Sharpe | 35.24 / 34.64 R | 35.01 / 34.53 R | 36.08 / 35.85 R |
| size-industry | return correlation | 43.96 / 43.94 R | 43.60 / 43.58 R | 44.58 / 44.42 R |
| size-industry | random | 26.03 / 25.91 R | 25.77 / 25.82 R | 25.98 / 25.92 R |
| exact stock | PM | 16.63 / 17.05 R | 16.57 / 17.04 N | 18.67 / 18.78 N |
| exact stock | long-only Sharpe | 16.60 / 16.60 R | 16.60 / 16.60 R | 18.72 / 18.67 R |
| exact stock | signed Sharpe | 12.11 / 12.00 R | 12.17 / 12.09 R | 14.34 / 14.42 R |
| exact stock | return correlation | 16.61 / 16.67 R | 16.56 / 16.64 R | 17.97 / 18.01 R |
| exact stock | random | 7.49 / 7.52 R | 7.51 / 7.55 R | 8.04 / 8.06 R |

Best method by metric (count of measure x quarter cells):

| metric | cells with the paper's best method | cells that differ |
|---|---|---|
| accuracy | 6 of 6 | none |
| spearman | 6 of 6 | none |
| top3 | 6 of 6 | none |
| top5 | 1 of 6 | size-industry 2025Q1: correlation instead of pm; size-industry 2025Q2: correlation instead of pm; exact stock 2025Q1: correlation instead of pm; exact stock 2025Q2: correlation instead of pm; exact stock 2026Q1: pm instead of correlation |
| top10 | 4 of 6 | exact stock 2025Q2: sharpe instead of pm; exact stock 2026Q1: sharpe instead of pm |

Accuracy after dropping comparisons that PM or long-only Sharpe ties (s. 4.1.3, s. 4.1.4):

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 73.29 | 73.30 | 78.12 |
| size-industry | long-only Sharpe | 69.80 | 69.79 | 72.19 |
| exact stock | PM | 71.30 | 71.21 | 75.46 |
| exact stock | long-only Sharpe | 69.28 | 68.97 | 72.00 |

**PM results with the paper's K (11 and 8) instead of the selected K**

| measure | metric | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | accuracy | 74.27 / 73.06 R | 74.24 / 72.74 R | 77.24 / 76.90 R |
| size-industry | spearman | 0.638 / 0.615 R | 0.637 / 0.607 R | 0.708 / 0.698 R |
| size-industry | top3 | 53.01 / 53.47 R | 52.83 / 53.06 R | 54.18 / 53.28 R |
| size-industry | top5 | 49.95 / 50.08 R | 49.72 / 49.84 R | 51.38 / 50.73 R |
| size-industry | top10 | 44.75 / 44.84 R | 44.49 / 44.61 R | 45.72 / 45.89 R |
| size-industry | least_similar_overlap | 14.36 / 9.61 P | 14.07 / 9.71 P | 7.31 / 10.20 P |
| exact stock | accuracy | 72.05 / 71.49 R | 72.00 / 71.33 R | 75.17 / 74.46 R |
| exact stock | spearman | 0.546 / 0.540 R | 0.544 / 0.537 R | 0.625 / 0.610 R |
| exact stock | top3 | 22.11 / 22.48 R | 22.21 / 22.54 R | 24.12 / 23.77 R |
| exact stock | top5 | 20.04 / 20.40 R | 20.15 / 20.56 R | 22.01 / 21.89 R |
| exact stock | top10 | 16.70 / 17.05 R | 16.60 / 17.04 R | 18.49 / 18.78 R |
| exact stock | least_similar_overlap | 2.72 / 1.79 N | 2.60 / 1.86 P | 1.00 / 1.61 P |

## Peer-ranking accuracy in the held-out sample, PM-Sharpe disagreement analysis, and the earlier-holdings benchmark

Tables 6-8, Figures 1 and 2.

**Pairwise ordering accuracy (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 70.60 / 69.00 R | 69.56 / 68.43 R | 70.77 / 71.42 R |
| size-industry | long-only Sharpe | 64.77 / 64.38 R | 63.97 / 63.73 R | 65.58 / 65.95 R |
| size-industry | signed Sharpe | 56.52 / 56.02 R | 56.40 / 55.99 R | 54.59 / 54.39 R |
| size-industry | return correlation | 65.01 / 64.96 R | 64.52 / 64.61 R | 61.74 / 62.32 R |
| size-industry | random | 50.00 / 50.00 R | 50.00 / 50.00 R | 50.00 / 50.00 R |
| exact stock | PM | 67.27 / 67.22 R | 66.97 / 66.66 R | 69.19 / 69.96 R |
| exact stock | long-only Sharpe | 63.01 / 62.69 R | 62.70 / 62.37 R | 65.12 / 65.10 R |
| exact stock | signed Sharpe | 55.80 / 55.39 R | 56.14 / 55.96 R | 55.30 / 55.23 R |
| exact stock | return correlation | 63.22 / 63.22 R | 62.83 / 62.85 R | 62.49 / 62.50 R |
| exact stock | random | 50.00 / 50.00 R | 50.00 / 50.00 R | 50.00 / 50.00 R |

**Spearman rank correlation**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 0.551 / 0.506 R | 0.522 / 0.489 R | 0.543 / 0.562 R |
| size-industry | long-only Sharpe | 0.409 / 0.399 R | 0.385 / 0.378 R | 0.424 / 0.430 R |
| size-industry | signed Sharpe | 0.187 / 0.177 R | 0.177 / 0.170 R | 0.129 / 0.126 R |
| size-industry | return correlation | 0.393 / 0.391 R | 0.375 / 0.379 R | 0.307 / 0.320 R |
| size-industry | random | 0.000 / 0.000 R | 0.000 / 0.000 R | 0.000 / 0.000 R |
| exact stock | PM | 0.454 / 0.453 R | 0.444 / 0.435 R | 0.485 / 0.504 R |
| exact stock | long-only Sharpe | 0.352 / 0.343 R | 0.342 / 0.332 R | 0.398 / 0.397 R |
| exact stock | signed Sharpe | 0.159 / 0.150 R | 0.166 / 0.162 R | 0.144 / 0.142 R |
| exact stock | return correlation | 0.342 / 0.342 R | 0.327 / 0.328 R | 0.315 / 0.315 R |
| exact stock | random | 0.000 / 0.000 R | 0.000 / 0.000 R | 0.000 / 0.000 R |

**Mean later overlap of the top 3 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 52.05 / 52.24 R | 49.49 / 49.96 R | 49.15 / 48.40 R |
| size-industry | long-only Sharpe | 50.60 / 51.11 R | 47.48 / 48.12 R | 46.08 / 46.44 R |
| size-industry | signed Sharpe | 41.44 / 40.89 R | 39.28 / 38.06 R | 35.84 / 36.05 R |
| size-industry | return correlation | 53.16 / 53.05 R | 50.53 / 50.41 R | 48.65 / 49.22 N |
| size-industry | random | 26.46 / 26.37 R | 26.29 / 26.10 R | 25.81 / 25.65 R |
| exact stock | PM | 20.28 / 20.60 R | 19.93 / 20.30 N | 20.58 / 21.31 R |
| exact stock | long-only Sharpe | 19.11 / 19.82 R | 18.47 / 19.11 R | 19.77 / 19.94 R |
| exact stock | signed Sharpe | 15.38 / 14.77 R | 14.99 / 14.45 R | 13.76 / 14.18 R |
| exact stock | return correlation | 20.55 / 20.84 R | 19.96 / 20.25 R | 20.37 / 20.67 R |
| exact stock | random | 7.24 / 7.34 R | 7.68 / 7.79 R | 7.84 / 7.96 R |

**Mean later overlap of the top 5 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 49.21 / 49.83 N | 46.19 / 47.19 N | 46.23 / 45.96 R |
| size-industry | long-only Sharpe | 47.67 / 47.55 R | 44.90 / 44.91 R | 43.32 / 43.64 R |
| size-industry | signed Sharpe | 38.69 / 37.85 R | 36.96 / 35.97 R | 34.42 / 34.55 R |
| size-industry | return correlation | 49.45 / 49.39 R | 46.23 / 46.37 R | 45.14 / 45.46 R |
| size-industry | random | 26.46 / 26.37 R | 26.29 / 26.10 R | 25.81 / 25.65 R |
| exact stock | PM | 18.35 / 19.15 N | 17.84 / 18.80 R | 18.89 / 19.53 R |
| exact stock | long-only Sharpe | 17.43 / 17.61 R | 17.09 / 17.23 R | 18.46 / 18.58 R |
| exact stock | signed Sharpe | 13.73 / 13.48 R | 13.59 / 13.36 R | 12.79 / 13.44 R |
| exact stock | return correlation | 18.51 / 18.77 R | 17.81 / 18.07 R | 18.43 / 18.71 R |
| exact stock | random | 7.24 / 7.34 R | 7.68 / 7.79 R | 7.84 / 7.96 R |

**Mean later overlap of the top 10 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 43.78 / 43.92 R | 41.19 / 41.28 R | 40.49 / 40.39 R |
| size-industry | long-only Sharpe | 41.87 / 41.63 R | 38.86 / 38.92 R | 38.12 / 38.25 R |
| size-industry | signed Sharpe | 34.32 / 34.00 R | 32.82 / 32.72 R | 31.61 / 31.51 R |
| size-industry | return correlation | 42.89 / 42.91 R | 39.77 / 40.11 R | 37.79 / 37.67 R |
| size-industry | random | 26.46 / 26.37 R | 26.29 / 26.10 R | 25.81 / 25.65 R |
| exact stock | PM | 15.37 / 16.09 R | 15.07 / 15.58 R | 15.80 / 16.32 R |
| exact stock | long-only Sharpe | 14.65 / 14.65 R | 14.23 / 14.32 R | 14.70 / 14.96 R |
| exact stock | signed Sharpe | 11.43 / 11.48 R | 11.38 / 11.45 R | 11.40 / 11.64 R |
| exact stock | return correlation | 15.27 / 15.49 R | 14.71 / 14.92 R | 14.69 / 14.91 R |
| exact stock | random | 7.24 / 7.34 R | 7.68 / 7.79 R | 7.84 / 7.96 R |

Best method by metric (the rows cover the returns-based comparison and the earlier-holdings benchmark):

| metric | cells with the paper's best method | cells that differ |
|---|---|---|
| accuracy | 12 of 12 | none |
| spearman | 12 of 12 | none |
| top3 | 10 of 12 | size-industry 2026Q1: pm instead of correlation; exact stock 2025Q2: correlation instead of pm |
| top5 | 3 of 6 | size-industry 2025Q1: correlation instead of pm; size-industry 2025Q2: correlation instead of pm; exact stock 2025Q1: correlation instead of pm |
| top10 | 6 of 6 | none |

Accuracy after dropping comparisons that PM or long-only Sharpe ties (s. 4.1.3, s. 4.1.4):

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 70.94 | 69.86 | 71.08 |
| size-industry | long-only Sharpe | 65.19 | 64.47 | 66.16 |
| exact stock | PM | 67.63 | 67.24 | 69.37 |
| exact stock | long-only Sharpe | 63.42 | 63.13 | 65.60 |

**PM results with the paper's K (11 and 8) instead of the selected K**

| measure | metric | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | accuracy | 70.76 / 69.00 R | 70.01 / 68.43 R | 71.28 / 71.42 R |
| size-industry | spearman | 0.547 / 0.506 R | 0.525 / 0.489 R | 0.558 / 0.562 R |
| size-industry | top3 | 51.19 / 52.24 R | 48.67 / 49.96 R | 48.63 / 48.40 R |
| size-industry | top5 | 48.53 / 49.83 R | 45.75 / 47.19 R | 45.79 / 45.96 R |
| size-industry | top10 | 44.00 / 43.92 R | 41.27 / 41.28 R | 40.17 / 40.39 R |
| size-industry | least_similar_overlap | 12.93 / 13.67 R | 12.87 / 13.88 R | 8.25 / 9.76 P |
| exact stock | accuracy | 67.03 / 67.22 R | 66.75 / 66.66 R | 69.44 / 69.96 R |
| exact stock | spearman | 0.446 / 0.453 R | 0.437 / 0.435 R | 0.491 / 0.504 R |
| exact stock | top3 | 19.37 / 20.60 R | 19.05 / 20.30 R | 20.90 / 21.31 R |
| exact stock | top5 | 17.81 / 19.15 R | 17.47 / 18.80 R | 19.25 / 19.53 R |
| exact stock | top10 | 15.51 / 16.09 R | 15.08 / 15.58 R | 15.79 / 16.32 R |
| exact stock | least_similar_overlap | 2.65 / 2.95 P | 2.71 / 3.25 P | 1.25 / 1.61 P |

**Cases A-D of Figure 1** (percentiles, later size-and-industry overlap in %):

| case | focal | peer | quantity | selected K | paper's K |
|---|---|---|---|---|---|
| A | SAGAX | BPTRX | sharpe_percentile | 10.185 / 9.400 R | 10.185 / 9.400 R |
| A | SAGAX | BPTRX | pm_percentile | 97.222 / 97.200 R | 97.222 / 97.200 R |
| A | SAGAX | BPTRX | later_overlap_pct | 17.128 / 18.200 R | 17.128 / 18.200 R |
| B | MFEGX | FSELX | sharpe_percentile | 3.226 / 5.000 P | 3.226 / 5.000 P |
| B | MFEGX | FSELX | pm_percentile | 91.936 / 84.000 R | 91.936 / 84.000 R |
| B | MFEGX | FSELX | later_overlap_pct | 22.218 / 22.000 R | 22.218 / 22.000 R |
| C | GREIX | STSEX | sharpe_percentile | 84.375 / 84.900 R | 84.375 / 84.900 R |
| C | GREIX | STSEX | pm_percentile | 25.781 / 2.400 N | 7.031 / 2.400 N |
| C | GREIX | STSEX | later_overlap_pct | 0.000 / 0.000 R | 0.000 / 0.000 R |
| D | CREAX | STSEX | sharpe_percentile | 86.154 / 87.000 R | 86.154 / 87.000 R |
| D | CREAX | STSEX | pm_percentile | 19.231 / 2.000 N | 6.923 / 2.000 N |
| D | CREAX | STSEX | later_overlap_pct | 0.000 / 0.000 R | 0.000 / 0.000 R |

Mean later overlap of ordered pairs by the gap between the two percentiles (`exp6_percentiles.png`):

| gap above | placed higher by | ordered pairs | mean later overlap (%) |
|---|---|---|---|
| 0 | PM higher | 2712 | 26.22 |
| 0 | Sharpe higher | 2919 | 22.62 |
| 25 | PM higher | 833 | 25.05 |
| 25 | Sharpe higher | 763 | 18.95 |
| 50 | PM higher | 156 | 27.58 |
| 50 | Sharpe higher | 144 | 17.43 |
| 75 | PM higher | 11 | 38.06 |
| 75 | Sharpe higher | 13 | 11.09 |

**Earlier-holdings benchmark** (Table 8; all methods on pairs with usable earlier reports):

**Pairwise ordering accuracy (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | earlier holdings | 94.83 / 93.61 R | 93.02 / 92.07 R | 93.79 / 92.67 R |
| size-industry | PM | 70.57 | 69.29 | 70.73 |
| size-industry | long-only Sharpe | 64.74 | 63.69 | 65.62 |
| size-industry | signed Sharpe | 56.48 | 56.15 | 54.92 |
| size-industry | return correlation | 64.97 | 64.28 | 61.84 |
| size-industry | random | 50.00 | 50.00 | 50.00 |
| exact stock | earlier holdings | 92.37 / 88.60 R | 90.48 / 87.55 R | 91.19 / 88.49 R |
| exact stock | PM | 67.27 | 66.97 | 69.19 |
| exact stock | long-only Sharpe | 63.01 | 62.70 | 65.12 |
| exact stock | signed Sharpe | 55.80 | 56.14 | 55.30 |
| exact stock | return correlation | 63.22 | 62.83 | 62.49 |
| exact stock | random | 50.00 | 50.00 | 50.00 |

**Spearman rank correlation**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | earlier holdings | 0.976 / 0.967 R | 0.958 / 0.947 R | 0.963 / 0.950 R |
| size-industry | PM | 0.550 | 0.516 | 0.543 |
| size-industry | long-only Sharpe | 0.408 | 0.378 | 0.425 |
| size-industry | signed Sharpe | 0.186 | 0.171 | 0.139 |
| size-industry | return correlation | 0.392 | 0.369 | 0.309 |
| size-industry | random | 0.000 | 0.000 | 0.000 |
| exact stock | earlier holdings | 0.939 / 0.869 R | 0.913 / 0.858 R | 0.910 / 0.863 R |
| exact stock | PM | 0.454 | 0.444 | 0.485 |
| exact stock | long-only Sharpe | 0.352 | 0.342 | 0.398 |
| exact stock | signed Sharpe | 0.159 | 0.166 | 0.144 |
| exact stock | return correlation | 0.342 | 0.327 | 0.315 |
| exact stock | random | 0.000 | 0.000 | 0.000 |

**Mean later overlap of the top 3 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | earlier holdings | 62.11 / 61.76 R | 59.60 / 59.29 R | 59.22 / 58.91 R |
| size-industry | PM | 52.11 | 49.81 | 49.26 |
| size-industry | long-only Sharpe | 50.51 | 47.62 | 46.25 |
| size-industry | signed Sharpe | 41.46 | 39.49 | 36.23 |
| size-industry | return correlation | 53.18 | 50.78 | 48.76 |
| size-industry | random | 26.45 | 26.57 | 25.99 |
| exact stock | earlier holdings | 27.00 / 27.12 R | 26.27 / 26.40 R | 26.24 / 26.33 R |
| exact stock | PM | 20.28 | 19.93 | 20.58 |
| exact stock | long-only Sharpe | 19.11 | 18.47 | 19.77 |
| exact stock | signed Sharpe | 15.38 | 14.99 | 13.76 |
| exact stock | return correlation | 20.55 | 19.96 | 20.37 |
| exact stock | random | 7.24 | 7.68 | 7.84 |

**Mean later overlap of the top 5 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | earlier holdings | 59.57 / 59.26 R | 56.78 / 56.38 R | 56.34 / 55.99 R |
| size-industry | PM | 49.07 | 46.57 | 46.37 |
| size-industry | long-only Sharpe | 47.62 | 45.11 | 43.48 |
| size-industry | signed Sharpe | 38.65 | 37.16 | 34.78 |
| size-industry | return correlation | 49.34 | 46.44 | 45.21 |
| size-industry | random | 26.45 | 26.57 | 25.99 |
| exact stock | earlier holdings | 24.95 / 25.07 R | 24.22 / 24.28 R | 24.35 / 24.37 R |
| exact stock | PM | 18.35 | 17.84 | 18.89 |
| exact stock | long-only Sharpe | 17.43 | 17.09 | 18.46 |
| exact stock | signed Sharpe | 13.73 | 13.59 | 12.79 |
| exact stock | return correlation | 18.51 | 17.81 | 18.43 |
| exact stock | random | 7.24 | 7.68 | 7.84 |

**Mean later overlap of the top 10 peers (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | earlier holdings | 53.16 / 52.99 R | 50.22 / 50.11 R | 49.45 / 49.04 R |
| size-industry | PM | 43.78 | 41.44 | 40.51 |
| size-industry | long-only Sharpe | 41.80 | 39.04 | 38.18 |
| size-industry | signed Sharpe | 34.27 | 33.00 | 31.90 |
| size-industry | return correlation | 42.79 | 39.95 | 37.93 |
| size-industry | random | 26.45 | 26.57 | 25.99 |
| exact stock | earlier holdings | 20.86 / 20.94 R | 20.32 / 20.42 R | 20.25 / 20.26 R |
| exact stock | PM | 15.37 | 15.07 | 15.80 |
| exact stock | long-only Sharpe | 14.65 | 14.23 | 14.70 |
| exact stock | signed Sharpe | 11.43 | 11.38 | 11.40 |
| exact stock | return correlation | 15.27 | 14.71 | 14.69 |
| exact stock | random | 7.24 | 7.68 | 7.84 |

## Selecting the least-similar peer: later holdings overlap of the lowest-ranked peer (development and held-out samples)

Tables 9-11, Figures 3 and 4. Lower is better.

*development sample*

**Mean later overlap of the least-similar peer (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 9.27 / 9.61 R | 9.31 / 9.71 R | 13.79 / 10.20 N |
| size-industry | long-only Sharpe | 14.88 / 14.97 R | 14.57 / 14.85 R | 13.32 / 13.22 R |
| size-industry | signed Sharpe | 26.47 / 26.19 R | 26.54 / 27.02 R | 26.51 / 26.67 R |
| size-industry | return correlation | 21.05 / 20.89 R | 20.96 / 21.70 R | 21.72 / 21.77 R |
| size-industry | random | 26.03 / 25.91 R | 25.77 / 25.82 R | 25.98 / 25.92 R |
| exact stock | PM | 1.92 / 1.79 R | 1.95 / 1.86 R | 3.22 / 1.61 N |
| exact stock | long-only Sharpe | 2.69 / 2.90 R | 2.80 / 3.05 R | 2.17 / 2.09 R |
| exact stock | signed Sharpe | 10.22 / 10.16 R | 10.22 / 10.15 R | 10.24 / 10.09 R |
| exact stock | return correlation | 5.27 / 5.28 R | 5.15 / 5.17 R | 7.33 / 7.34 R |
| exact stock | random | 7.49 / 7.52 R | 7.51 / 7.55 R | 8.04 / 8.06 R |

*held_out sample*

**Mean later overlap of the least-similar peer (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | PM | 10.26 / 13.67 P | 10.06 / 13.88 P | 10.18 / 9.76 R |
| size-industry | long-only Sharpe | 17.81 / 18.40 R | 16.77 / 17.03 R | 14.96 / 14.13 R |
| size-industry | signed Sharpe | 21.80 / 21.99 R | 20.61 / 20.90 R | 20.57 / 19.26 R |
| size-industry | return correlation | 22.14 / 21.85 R | 21.22 / 21.12 R | 25.30 / 25.36 R |
| size-industry | random | 26.46 / 26.37 R | 26.29 / 26.10 R | 25.81 / 25.65 R |
| exact stock | PM | 2.23 / 2.95 P | 2.29 / 3.25 P | 1.60 / 1.61 R |
| exact stock | long-only Sharpe | 3.82 / 4.00 R | 4.32 / 4.41 R | 3.58 / 3.26 R |
| exact stock | signed Sharpe | 3.38 / 4.20 P | 3.18 / 4.09 P | 3.86 / 3.28 P |
| exact stock | return correlation | 4.40 / 4.41 R | 4.68 / 4.68 R | 6.45 / 6.45 R |
| exact stock | random | 7.24 / 7.25 R | 7.68 / 7.69 R | 7.84 / 7.85 R |

PM (or, for the benchmark, earlier holdings) selects the lowest later overlap:

| sample | cells holding |
|---|---|
| development | 4 of 6 |
| held_out | 6 of 6 |
| held_out, earlier reports | 6 of 6 |

**Earlier-holdings selection** (Table 11; all methods on the same pairs):

**Mean later overlap of the least-similar peer (%)**

| measure | method | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| size-industry | earlier holdings | 1.84 / 2.28 P | 2.46 / 2.86 P | 2.31 / 2.69 P |
| size-industry | PM | 10.24 / 13.68 P | 10.33 / 14.07 P | 10.29 / 9.88 R |
| size-industry | long-only Sharpe | 17.72 | 18.35 | 14.96 |
| size-industry | signed Sharpe | 21.83 | 20.73 | 20.43 |
| size-industry | return correlation | 22.19 | 21.52 | 25.49 |
| size-industry | random | 26.45 | 26.57 | 25.99 |
| exact stock | earlier holdings | 0.13 / 0.17 P | 0.17 / 0.21 P | 0.14 / 0.17 P |
| exact stock | PM | 2.23 / 2.95 P | 2.29 / 3.25 P | 1.60 / 1.61 R |
| exact stock | long-only Sharpe | 3.82 | 4.32 | 3.58 |
| exact stock | signed Sharpe | 3.38 | 3.18 | 3.86 |
| exact stock | return correlation | 4.40 | 4.68 | 6.45 |
| exact stock | random | 7.24 | 7.68 | 7.84 |

**Cases of Figures 3 and 4**:

| case | focal fund | method | selected peer | later overlap (%) replicated / paper |
|---|---|---|---|---|
| A | VDIGX | long-only Sharpe | FBCGX | 47.3 / 48.1 R |
| A | VDIGX | PM | GCSIX | 0.0 / 1.2 N |
| B | SPWIX | long-only Sharpe | 11 tied peers | 24.7 / 22.8 R |
| B | SPWIX | PM | PSGIX | 68.2 / 68.4 R |
| C | BRSDX | signed Sharpe | SECAX | 67.0 / 68.7 R |
| C | BRSDX | PM | FSELX | 3.3 / 3.3 R |
| D | SPWIX | signed Sharpe | PARNX | 15.0 / 14.4 R |
| D | SPWIX | PM | PSGIX | 68.2 / 68.4 R |

The PM rows with the paper's K are in the two sensitivity tables above (`exp5_pm_k_sensitivity.csv`, `exp6_pm_k_sensitivity.csv`).

Focal funds where PM's selected peer has lower, equal or higher later overlap (2026 Q1, held-out, Figure 3):

| comparison | focal funds | PM lower | equal | PM higher | mean PM (%) | mean other (%) |
|---|---|---|---|---|---|---|
| pm vs sharpe | 143 | 112 | 6 | 25 | 10.18 | 14.96 |
| pm vs signed_sharpe | 143 | 105 | 3 | 35 | 10.18 | 20.57 |

## Forecasting the amount of later holdings overlap: OLS regressions on similarity scores with three evaluation groups and a carry-forward benchmark

Section 5, Tables 12-18, Figure 6. Cells are replicated / paper RMSE (percentage points) and verdict; a conventional-plus-PM row is N when PM moves the RMSE against the paper's direction.

Historical fitting sets (Table 12):

| fit window | holdings date | measure | K | funds / paper | pairs / paper |
|---|---|---|---|---|---|
| fit_2024 | 2022-03-31 | size-industry | 9 | 60 / 60 R | 1592 / 1592 R |
| fit_2024 | 2022-03-31 | exact stock | 9 | 60 / 60 R | 1592 / 1592 R |
| fit_2025 | 2023-03-31 | size-industry | 12 | 62 / 50 N | 1698 / 1097 N |
| fit_2025 | 2023-03-31 | exact stock | 12 | 62 / 50 N | 1698 / 1097 N |

**OLS RMSE** (MAE is in `exp8_forecasts.csv`):

| group | measure | model | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|---|
| same_pairs | size-industry | mean | 19.89 / 19.93 R | 20.03 / 20.10 R | 19.69 / 19.22 R |
| same_pairs | size-industry | sharpe_only | 16.19 / 16.10 R | 16.32 / 16.34 R | 15.10 / 15.39 R |
| same_pairs | size-industry | correlation_only | 19.54 / 19.54 R | 19.76 / 19.90 R | 18.93 / 18.65 R |
| same_pairs | size-industry | pm_only | 17.37 / 17.02 R | 17.58 / 17.32 R | 15.50 / 15.08 R |
| same_pairs | size-industry | conventional | 15.92 / 15.86 R | 16.06 / 16.12 R | 15.48 / 15.78 R |
| same_pairs | size-industry | conventional_pm | 16.51 / 15.59 N | 16.67 / 15.86 N | 14.33 / 14.62 R |
| other_funds | size-industry | mean | 20.96 / 21.03 R | 21.06 / 20.94 R | 21.71 / 21.76 R |
| other_funds | size-industry | sharpe_only | 16.63 / 16.81 R | 16.73 / 16.78 R | 15.56 / 15.99 R |
| other_funds | size-industry | correlation_only | 20.46 / 20.55 R | 20.54 / 20.48 R | 20.87 / 21.07 R |
| other_funds | size-industry | pm_only | 17.96 / 17.71 R | 18.05 / 17.67 R | 16.76 / 15.49 R |
| other_funds | size-industry | conventional | 16.53 / 16.69 R | 16.63 / 16.68 R | 15.63 / 15.91 R |
| other_funds | size-industry | conventional_pm | 17.15 / 16.33 N | 17.28 / 16.31 N | 14.59 / 13.85 R |
| held_out | size-industry | mean | 20.12 / 20.03 R | 20.58 / 20.34 R | 20.50 / 20.58 R |
| held_out | size-industry | sharpe_only | 18.06 / 18.08 R | 18.85 / 18.67 R | 17.67 / 17.72 R |
| held_out | size-industry | correlation_only | 22.74 / 22.68 R | 23.59 / 23.30 R | 20.25 / 20.37 R |
| held_out | size-industry | pm_only | 17.78 / 17.79 R | 18.34 / 18.23 R | 17.55 / 17.37 R |
| held_out | size-industry | conventional | 19.87 / 19.90 R | 20.90 / 20.71 R | 17.73 / 17.75 R |
| held_out | size-industry | conventional_pm | 20.89 / 18.90 N | 21.93 / 19.93 N | 16.70 / 16.39 R |
| same_pairs | exact stock | mean | 10.77 / 10.78 R | 11.18 / 11.20 R | 11.19 / 10.55 R |
| same_pairs | exact stock | sharpe_only | 9.67 / 9.66 R | 10.11 / 10.11 R | 9.67 / 9.28 R |
| same_pairs | exact stock | correlation_only | 10.73 / 10.74 R | 11.16 / 11.18 R | 11.09 / 10.48 R |
| same_pairs | exact stock | pm_only | 10.15 / 10.05 R | 10.59 / 10.50 R | 10.14 / 9.41 R |
| same_pairs | exact stock | conventional | 9.85 / 9.84 R | 10.30 / 10.29 R | 9.64 / 9.25 R |
| same_pairs | exact stock | conventional_pm | 10.27 / 9.74 N | 10.69 / 10.22 N | 9.30 / 8.92 R |
| other_funds | exact stock | mean | 14.20 / 14.26 R | 14.09 / 14.18 R | 15.19 / 15.40 R |
| other_funds | exact stock | sharpe_only | 12.94 / 13.03 R | 12.82 / 12.94 R | 12.96 / 13.41 R |
| other_funds | exact stock | correlation_only | 14.14 / 14.21 R | 14.02 / 14.12 R | 15.01 / 15.25 R |
| other_funds | exact stock | pm_only | 13.46 / 13.22 R | 13.33 / 13.12 R | 13.77 / 13.58 R |
| other_funds | exact stock | conventional | 13.01 / 13.08 R | 12.88 / 12.99 R | 12.81 / 13.22 R |
| other_funds | exact stock | conventional_pm | 13.25 / 12.95 N | 13.13 / 12.86 N | 12.67 / 12.83 R |
| held_out | exact stock | mean | 11.39 / 11.40 R | 12.11 / 12.12 R | 12.24 / 12.34 R |
| held_out | exact stock | sharpe_only | 10.78 / 10.78 R | 11.54 / 11.54 R | 11.11 / 11.30 R |
| held_out | exact stock | correlation_only | 11.73 / 11.74 R | 12.53 / 12.54 R | 12.14 / 12.27 R |
| held_out | exact stock | pm_only | 10.76 / 10.63 R | 11.47 / 11.32 R | 11.21 / 11.10 R |
| held_out | exact stock | conventional | 10.83 / 10.84 R | 11.58 / 11.60 R | 11.16 / 11.22 R |
| held_out | exact stock | conventional_pm | 11.41 / 10.48 N | 12.19 / 11.18 N | 10.91 / 10.81 R |

**Change in RMSE from adding PM to the five conventional scores** (Table 17; negative is an improvement):

| group | measure | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| same_pairs | size-industry | 0.59 / -0.27 N | 0.61 / -0.26 N | -1.15 / -1.16 R |
| other_funds | size-industry | 0.62 / -0.36 N | 0.65 / -0.37 N | -1.04 / -2.06 P |
| held_out | size-industry | 1.03 / -1.00 N | 1.03 / -0.78 N | -1.04 / -1.36 P |
| same_pairs | exact stock | 0.42 / -0.10 N | 0.39 / -0.07 N | -0.34 / -0.33 R |
| other_funds | exact stock | 0.25 / -0.13 N | 0.25 / -0.13 N | -0.14 / -0.39 N |
| held_out | exact stock | 0.58 / -0.36 N | 0.60 / -0.42 N | -0.26 / -0.41 P |

Cells in which PM lowers the error: size-industry RMSE 3 of 9; size-industry MAE 3 of 9; exact stock RMSE 3 of 9; exact stock MAE 3 of 9. The paper reports that RMSE falls in all 18 cells.

With the paper's K, the RMSE change is between +0.06 and +0.28 in 2025 (`exp8_paper_k_forecasts.csv`); the full paper-K forecasts have 96 of 108 RMSE cells reproduced.

**Carry-forward benchmark** (Table 18):

| measure | quarter | pairs | carry-forward RMSE | best returns-only model | its RMSE | carry-forward lower |
|---|---|---|---|---|---|---|
| size-industry | 2025Q1 | 3480 | 2.75 / 3.26 P | pm_only | 17.84 | yes R |
| size-industry | 2025Q2 | 2965 | 3.90 / 4.34 P | pm_only | 18.37 | yes R |
| size-industry | 2026Q1 | 2918 | 3.30 / 3.63 R | conventional_pm | 16.77 | yes R |
| exact stock | 2025Q1 | 4128 | 1.53 / 2.39 P | pm_only | 10.76 | yes R |
| exact stock | 2025Q2 | 3623 | 2.19 / 2.80 P | pm_only | 11.47 | yes R |
| exact stock | 2026Q1 | 3163 | 1.91 / 2.69 P | conventional_pm | 10.91 | yes R |

**Worked example** (SLMCX and BRWAX, size-and-industry, %):

| quantity | replicated / paper |
|---|---|
| ols_forecast | 35.35 / 39.34 P |
| earlier_overlap | 60.71 / 61.35 R |
| later_overlap | 54.87 / 54.64 R |

**Which pairs improve** (held-out, 2026 Q1, `exp8_pair_errors.png`):

| quantity | pair | replicated / paper |
|---|---|---|
| share_improved_pct | - | 63.6 / 61.9 R |
| largest_reduction | CMUAX/SEHAX | 13.2 / 14.2 R |
| largest_increase | GSPIX/SLPAX | 11.7 / 22.9 P |

**Fitting set of the December 2025 regression** (2026 Q1). Leaving out the funds named in `src/config.py` gives the paper's 1,097 pairs:

| measure | group | model | all reports | reduced |
|---|---|---|---|---|
| size-industry | same_pairs | mean | 19.69 / 19.22 R (1540 pairs) | 19.17 / 19.22 R (1050 pairs) |
| size-industry | same_pairs | conventional | 15.48 / 15.78 R (1540 pairs) | 15.76 / 15.78 R (1050 pairs) |
| size-industry | same_pairs | conventional_pm | 14.33 / 14.62 R (1540 pairs) | 14.91 / 14.62 R (1050 pairs) |
| size-industry | other_funds | mean | 21.71 / 21.76 R (1606 pairs) | 21.74 / 21.76 R (1606 pairs) |
| size-industry | other_funds | conventional | 15.63 / 15.91 R (1606 pairs) | 15.94 / 15.91 R (1606 pairs) |
| size-industry | other_funds | conventional_pm | 14.59 / 13.85 R (1606 pairs) | 15.08 / 13.85 R (1606 pairs) |
| size-industry | held_out | mean | 20.50 / 20.58 R (2997 pairs) | 20.47 / 20.58 R (2997 pairs) |
| size-industry | held_out | conventional | 17.73 / 17.75 R (2997 pairs) | 17.80 / 17.75 R (2997 pairs) |
| size-industry | held_out | conventional_pm | 16.70 / 16.39 R (2997 pairs) | 16.81 / 16.39 R (2997 pairs) |
| exact stock | same_pairs | mean | 11.19 / 10.55 R (1540 pairs) | 10.55 / 10.55 R (1050 pairs) |
| exact stock | same_pairs | conventional | 9.64 / 9.25 R (1540 pairs) | 9.24 / 9.25 R (1050 pairs) |
| exact stock | same_pairs | conventional_pm | 9.30 / 8.92 R (1540 pairs) | 8.98 / 8.92 R (1050 pairs) |
| exact stock | other_funds | mean | 15.19 / 15.40 R (1681 pairs) | 15.36 / 15.40 R (1681 pairs) |
| exact stock | other_funds | conventional | 12.81 / 13.22 R (1681 pairs) | 13.18 / 13.22 R (1681 pairs) |
| exact stock | other_funds | conventional_pm | 12.67 / 12.83 R (1681 pairs) | 13.06 / 12.83 R (1681 pairs) |
| exact stock | held_out | mean | 12.24 / 12.34 R (3163 pairs) | 12.33 / 12.34 R (3163 pairs) |
| exact stock | held_out | conventional | 11.16 / 11.22 R (3163 pairs) | 11.20 / 11.22 R (3163 pairs) |
| exact stock | held_out | conventional_pm | 10.91 / 10.81 R (3163 pairs) | 10.98 / 10.81 R (3163 pairs) |

## Sensitivity of overlap forecasts to the regression specification: quadratic spline-ridge models

Appendix E, Tables 23-28. Cells are replicated / paper RMSE (percentage points) and verdict.

| group | measure | model | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|---|
| same_pairs | size-industry | mean | 19.89 / 19.93 R | 20.03 / 20.10 R | 19.69 / 19.22 R |
| same_pairs | size-industry | sharpe_only | 16.17 / 16.14 R | 16.29 / 16.35 R | 14.78 / 14.93 R |
| same_pairs | size-industry | correlation_only | 17.75 / 17.72 R | 18.01 / 18.13 R | 17.14 / 17.00 R |
| same_pairs | size-industry | pm_only | 16.36 / 15.79 R | 16.52 / 16.15 R | 14.31 / 14.81 R |
| same_pairs | size-industry | conventional | 15.80 / 15.79 R | 15.99 / 16.15 R | 15.77 / 16.15 R |
| same_pairs | size-industry | conventional_pm | 15.73 / 16.10 N | 15.92 / 16.50 N | 14.94 / 16.49 N |
| other_funds | size-industry | mean | 20.96 / 21.03 R | 21.06 / 20.94 R | 21.71 / 21.76 R |
| other_funds | size-industry | sharpe_only | 16.49 / 16.82 R | 16.58 / 16.79 R | 15.61 / 15.94 R |
| other_funds | size-industry | correlation_only | 18.93 / 19.02 R | 19.03 / 19.00 R | 18.91 / 19.23 R |
| other_funds | size-industry | pm_only | 17.44 / 16.62 R | 17.53 / 16.57 R | 15.83 / 15.38 R |
| other_funds | size-industry | conventional | 17.10 / 17.33 R | 17.23 / 17.34 R | 16.41 / 16.47 R |
| other_funds | size-industry | conventional_pm | 16.94 / 17.10 R | 17.07 / 17.10 R | 15.79 / 15.96 R |
| held_out | size-industry | mean | 20.12 / 20.03 R | 20.58 / 20.34 R | 20.50 / 20.58 R |
| held_out | size-industry | sharpe_only | 17.86 / 17.66 R | 18.62 / 18.19 R | 17.98 / 18.06 R |
| held_out | size-industry | correlation_only | 18.09 / 18.12 R | 18.71 / 18.56 R | 20.39 / 20.34 R |
| held_out | size-industry | pm_only | 16.74 / 16.73 R | 17.50 / 17.29 R | 16.97 / 16.82 R |
| held_out | size-industry | conventional | 18.09 / 17.90 R | 18.90 / 18.50 R | 22.46 / 22.64 R |
| held_out | size-industry | conventional_pm | 18.37 / 17.25 N | 19.23 / 17.90 N | 22.24 / 23.30 N |
| same_pairs | exact stock | mean | 10.77 / 10.78 R | 11.18 / 11.20 R | 11.19 / 10.55 R |
| same_pairs | exact stock | sharpe_only | 9.61 / 9.65 R | 10.06 / 10.09 R | 9.57 / 9.09 R |
| same_pairs | exact stock | correlation_only | 10.13 / 10.14 R | 10.57 / 10.59 R | 10.78 / 10.23 R |
| same_pairs | exact stock | pm_only | 9.55 / 9.64 R | 10.02 / 10.12 R | 9.62 / 9.12 R |
| same_pairs | exact stock | conventional | 10.01 / 9.87 R | 10.45 / 10.32 R | 9.82 / 8.92 P |
| same_pairs | exact stock | conventional_pm | 10.25 / 9.71 N | 10.69 / 10.18 N | 9.59 / 8.82 R |
| other_funds | exact stock | mean | 14.20 / 14.26 R | 14.09 / 14.18 R | 15.19 / 15.40 R |
| other_funds | exact stock | sharpe_only | 12.83 / 13.05 R | 12.71 / 12.96 R | 12.95 / 13.34 R |
| other_funds | exact stock | correlation_only | 13.81 / 13.89 R | 13.68 / 13.79 R | 14.54 / 14.87 R |
| other_funds | exact stock | pm_only | 13.29 / 13.19 R | 13.18 / 13.09 R | 13.09 / 13.16 R |
| other_funds | exact stock | conventional | 12.96 / 13.17 R | 12.84 / 13.06 R | 12.57 / 12.85 R |
| other_funds | exact stock | conventional_pm | 12.94 / 13.02 R | 12.82 / 12.91 R | 12.75 / 12.69 N |
| held_out | exact stock | mean | 11.39 / 11.40 R | 12.11 / 12.12 R | 12.24 / 12.34 R |
| held_out | exact stock | sharpe_only | 10.91 / 10.72 R | 11.70 / 11.48 R | 11.19 / 11.36 R |
| held_out | exact stock | correlation_only | 10.48 / 10.50 R | 11.21 / 11.23 R | 12.46 / 12.52 R |
| held_out | exact stock | pm_only | 10.33 / 10.32 R | 11.11 / 11.10 R | 10.91 / 10.76 R |
| held_out | exact stock | conventional | 11.04 / 10.70 R | 11.75 / 11.42 R | 11.71 / 11.53 R |
| held_out | exact stock | conventional_pm | 11.54 / 10.28 N | 12.26 / 10.98 N | 12.12 / 11.38 N |

**Change in RMSE from adding PM** (Tables 26 and 27), OLS beside spline-ridge:

*ols*

| group | measure | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| same_pairs | size-industry | +0.59 | +0.61 | -1.15 |
| other_funds | size-industry | +0.62 | +0.65 | -1.04 |
| held_out | size-industry | +1.03 | +1.03 | -1.04 |
| same_pairs | exact stock | +0.42 | +0.39 | -0.34 |
| other_funds | exact stock | +0.25 | +0.25 | -0.14 |
| held_out | exact stock | +0.58 | +0.60 | -0.26 |

*spline_ridge*

| group | measure | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| same_pairs | size-industry | -0.07 / 0.31 N | -0.08 / 0.35 N | -0.82 / 0.34 N |
| other_funds | size-industry | -0.17 / -0.23 P | -0.15 / -0.24 P | -0.63 / -0.51 P |
| held_out | size-industry | 0.28 / -0.65 N | 0.33 / -0.60 N | -0.22 / 0.66 N |
| same_pairs | exact stock | 0.24 / -0.16 N | 0.23 / -0.14 N | -0.23 / -0.10 N |
| other_funds | exact stock | -0.02 / -0.15 N | -0.02 / -0.15 N | 0.18 / -0.16 N |
| held_out | exact stock | 0.50 / -0.42 N | 0.52 / -0.44 N | 0.41 / -0.15 N |

Values quoted in Appendix E for the held-out 2026 Q1 evaluation:

| measure | model | metric | replicated / paper |
|---|---|---|---|
| size-industry | conventional | rmse | 22.46 / 22.64 R |
| size-industry | conventional_pm | rmse | 22.24 / 23.30 N |
| exact stock | conventional | rmse | 11.71 / 11.53 R |
| exact stock | conventional_pm | rmse | 12.12 / 11.38 N |
| exact stock | conventional | mae | 8.97 / 8.21 R |
| exact stock | conventional_pm | mae | 9.55 / 8.30 P |

**Carry-forward benchmark** (Table 28):

| measure | quarter | pairs | carry-forward RMSE | best returns-only model | its RMSE | carry-forward lower |
|---|---|---|---|---|---|---|
| size-industry | 2025Q1 | 3480 | 2.75 / 3.26 P | pm_only | 16.79 | yes R |
| size-industry | 2025Q2 | 2965 | 3.90 / 4.34 P | pm_only | 17.54 | yes R |
| size-industry | 2026Q1 | 2918 | 3.30 / 3.63 R | pm_only | 17.06 | yes R |
| exact stock | 2025Q1 | 4128 | 1.53 / 2.39 P | pm_only | 10.33 | yes R |
| exact stock | 2025Q2 | 3623 | 2.19 / 2.80 P | pm_only | 11.11 | yes R |
| exact stock | 2026Q1 | 3163 | 1.91 / 2.69 P | pm_only | 10.91 | yes R |

**Historical PM scores from one chain at a time.** The paper reports that PM lowers RMSE with each of the four chains.

| method | group | measure | quarter | refits | smallest RMSE change | largest RMSE change | refits lowering RMSE | refits lowering MAE |
|---|---|---|---|---|---|---|---|---|
| ols | same_pairs | size-industry | 2025Q1 | 4 | +0.42 | +0.82 | 0 | 0 |
| ols | other_funds | size-industry | 2025Q1 | 4 | +0.44 | +0.85 | 0 | 0 |
| ols | held_out | size-industry | 2025Q1 | 4 | +0.74 | +1.38 | 0 | 0 |
| ols | same_pairs | size-industry | 2025Q2 | 4 | +0.43 | +0.84 | 0 | 0 |
| ols | other_funds | size-industry | 2025Q2 | 4 | +0.46 | +0.88 | 0 | 0 |
| ols | held_out | size-industry | 2025Q2 | 4 | +0.74 | +1.39 | 0 | 0 |
| ols | same_pairs | size-industry | 2026Q1 | 4 | -1.31 | -0.70 | 4 | 4 |
| ols | other_funds | size-industry | 2026Q1 | 4 | -1.22 | -0.60 | 4 | 4 |
| ols | held_out | size-industry | 2026Q1 | 4 | -1.07 | -0.77 | 4 | 4 |
| ols | same_pairs | exact stock | 2025Q1 | 4 | +0.31 | +0.49 | 0 | 0 |
| ols | other_funds | exact stock | 2025Q1 | 4 | +0.18 | +0.30 | 0 | 0 |
| ols | held_out | exact stock | 2025Q1 | 4 | +0.44 | +0.67 | 0 | 0 |
| ols | same_pairs | exact stock | 2025Q2 | 4 | +0.29 | +0.46 | 0 | 0 |
| ols | other_funds | exact stock | 2025Q2 | 4 | +0.19 | +0.30 | 0 | 0 |
| ols | held_out | exact stock | 2025Q2 | 4 | +0.46 | +0.69 | 0 | 0 |
| ols | same_pairs | exact stock | 2026Q1 | 4 | -0.36 | -0.23 | 4 | 4 |
| ols | other_funds | exact stock | 2026Q1 | 4 | -0.20 | -0.04 | 4 | 4 |
| ols | held_out | exact stock | 2026Q1 | 4 | -0.25 | -0.20 | 4 | 4 |
| spline_ridge | same_pairs | size-industry | 2025Q1 | 4 | -0.08 | -0.04 | 4 | 4 |
| spline_ridge | other_funds | size-industry | 2025Q1 | 4 | -0.18 | -0.15 | 4 | 3 |
| spline_ridge | held_out | size-industry | 2025Q1 | 4 | +0.19 | +0.41 | 0 | 1 |
| spline_ridge | same_pairs | size-industry | 2025Q2 | 4 | -0.10 | -0.04 | 4 | 4 |
| spline_ridge | other_funds | size-industry | 2025Q2 | 4 | -0.17 | -0.13 | 4 | 2 |
| spline_ridge | held_out | size-industry | 2025Q2 | 4 | +0.24 | +0.46 | 0 | 0 |
| spline_ridge | same_pairs | size-industry | 2026Q1 | 4 | -1.52 | -0.59 | 4 | 4 |
| spline_ridge | other_funds | size-industry | 2026Q1 | 4 | -1.30 | -0.40 | 4 | 4 |
| spline_ridge | held_out | size-industry | 2026Q1 | 4 | -1.01 | +0.03 | 3 | 4 |
| spline_ridge | same_pairs | exact stock | 2025Q1 | 4 | +0.21 | +0.31 | 0 | 0 |
| spline_ridge | other_funds | exact stock | 2025Q1 | 4 | -0.05 | +0.00 | 3 | 0 |
| spline_ridge | held_out | exact stock | 2025Q1 | 4 | +0.38 | +0.56 | 0 | 0 |
| spline_ridge | same_pairs | exact stock | 2025Q2 | 4 | +0.20 | +0.29 | 0 | 0 |
| spline_ridge | other_funds | exact stock | 2025Q2 | 4 | -0.04 | +0.00 | 3 | 0 |
| spline_ridge | held_out | exact stock | 2025Q2 | 4 | +0.39 | +0.58 | 0 | 0 |
| spline_ridge | same_pairs | exact stock | 2026Q1 | 4 | -0.38 | -0.16 | 4 | 4 |
| spline_ridge | other_funds | exact stock | 2026Q1 | 4 | -0.10 | +0.22 | 1 | 1 |
| spline_ridge | held_out | exact stock | 2026Q1 | 4 | -0.11 | +0.52 | 1 | 1 |

**Leaving out one fitting family at a time (held-out pairs).** The paper reports that the spline-ridge conclusions hold in every refit and that the OLS exact-stock gains survive.

| method | measure | quarter | refits | smallest RMSE change | largest RMSE change | refits lowering RMSE | refits lowering MAE |
|---|---|---|---|---|---|---|---|
| ols | size-industry | 2025Q1 | 14 | +0.01 | +1.88 | 0 | 0 |
| ols | size-industry | 2025Q2 | 14 | +0.01 | +1.89 | 0 | 0 |
| ols | size-industry | 2026Q1 | 14 | -2.12 | +3.47 | 13 | 13 |
| ols | exact stock | 2025Q1 | 14 | +0.11 | +0.74 | 0 | 0 |
| ols | exact stock | 2025Q2 | 14 | +0.11 | +0.76 | 0 | 0 |
| ols | exact stock | 2026Q1 | 14 | -1.25 | +0.64 | 13 | 13 |
| spline_ridge | size-industry | 2025Q1 | 14 | -1.60 | +0.77 | 1 | 4 |
| spline_ridge | size-industry | 2025Q2 | 14 | -1.66 | +0.81 | 1 | 4 |
| spline_ridge | size-industry | 2026Q1 | 14 | -1.10 | +1.95 | 9 | 12 |
| spline_ridge | exact stock | 2025Q1 | 14 | -0.01 | +1.02 | 1 | 0 |
| spline_ridge | exact stock | 2025Q2 | 14 | -0.02 | +1.07 | 1 | 0 |
| spline_ridge | exact stock | 2026Q1 | 14 | -0.36 | +0.86 | 2 | 2 |

**The paper's sensitivity statements:**

| claim | cells holding | verdict |
|---|---|---|
| OLS: adding PM lowers RMSE with the historical scores of each chain | 6 of 18 | N |
| Spline-ridge: the 2025 held-out reductions hold in every family refit | 0 of 4 | N |
| Spline-ridge: the 2026 held-out directions (size-and-industry up, exact stock down) hold in every refit | 0 of 2 | N |
| OLS: the held-out exact-stock gains hold in every family refit | 0 of 3 | N |

## Holdings concentration of two-fund portfolios formed with the least-similar selected peers (Herfindahl index)

Appendix D, Tables 20-22. Lower is less concentrated; the column gives the focal fund's share.

*development sample, size-industry* (replicated / paper)

| method | focal share | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| PM | 0.25 | 0.1680 / 0.1282 P | 0.1697 / 0.1328 P | 0.1161 / 0.1132 R |
| PM | 0.50 | 0.1007 / 0.0813 P | 0.1018 / 0.0838 P | 0.0768 / 0.0743 R |
| PM | 0.75 | 0.0754 / 0.0690 R | 0.0763 / 0.0701 R | 0.0690 / 0.0674 R |
| PM | alone | 0.2774 | 0.2798 | 0.1868 |
| long-only Sharpe | 0.25 | 0.0919 / 0.0903 R | 0.0933 / 0.0932 R | 0.1020 / 0.0974 R |
| long-only Sharpe | 0.50 | 0.0661 / 0.0652 R | 0.0670 / 0.0667 R | 0.0706 / 0.0680 R |
| long-only Sharpe | 0.75 | 0.0662 / 0.0655 R | 0.0670 / 0.0662 R | 0.0675 / 0.0663 N |
| long-only Sharpe | alone | 0.1434 | 0.1458 | 0.1617 |
| signed Sharpe | 0.25 | 0.0705 / 0.0707 R | 0.0659 / 0.0657 R | 0.0654 / 0.0651 R |
| signed Sharpe | 0.50 | 0.0613 / 0.0611 R | 0.0588 / 0.0584 R | 0.0593 / 0.0590 R |
| signed Sharpe | 0.75 | 0.0684 / 0.0679 R | 0.0679 / 0.0671 R | 0.0684 / 0.0681 R |
| signed Sharpe | alone | 0.0961 | 0.0891 | 0.0869 |
| return correlation | 0.25 | 0.0584 / 0.0581 R | 0.0556 / 0.0549 R | 0.0820 / 0.0815 R |
| return correlation | 0.50 | 0.0519 / 0.0514 R | 0.0505 / 0.0500 R | 0.0641 / 0.0639 R |
| return correlation | 0.75 | 0.0631 / 0.0625 R | 0.0631 / 0.0622 R | 0.0677 / 0.0675 R |
| return correlation | alone | 0.0827 | 0.0782 | 0.1213 |
| random | 0.25 | 0.0671 / 0.0663 R | 0.0677 / 0.0666 R | 0.0675 / 0.0672 R |
| random | 0.50 | 0.0584 / 0.0578 R | 0.0589 / 0.0580 R | 0.0587 / 0.0585 R |
| random | 0.75 | 0.0667 / 0.0661 R | 0.0674 / 0.0663 R | 0.0672 / 0.0669 R |
| random | alone | 0.0927 | 0.0937 | 0.0934 |

*development sample, exact stock* (replicated / paper)

| method | focal share | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| PM | 0.25 | 0.0269 / 0.0254 R | 0.0285 / 0.0263 R | 0.0221 / 0.0246 P |
| PM | 0.50 | 0.0180 / 0.0173 R | 0.0188 / 0.0178 R | 0.0162 / 0.0172 R |
| PM | 0.75 | 0.0177 / 0.0175 R | 0.0180 / 0.0177 R | 0.0179 / 0.0180 R |
| PM | alone | 0.0443 | 0.0470 | 0.0356 |
| long-only Sharpe | 0.25 | 0.0206 / 0.0209 R | 0.0218 / 0.0221 R | 0.0211 / 0.0208 R |
| long-only Sharpe | 0.50 | 0.0153 / 0.0155 R | 0.0160 / 0.0161 R | 0.0157 / 0.0156 R |
| long-only Sharpe | 0.75 | 0.0171 / 0.0172 R | 0.0174 / 0.0174 R | 0.0178 / 0.0177 R |
| long-only Sharpe | alone | 0.0329 | 0.0350 | 0.0338 |
| signed Sharpe | 0.25 | 0.0210 / 0.0210 R | 0.0200 / 0.0201 R | 0.0225 / 0.0220 R |
| signed Sharpe | 0.50 | 0.0171 / 0.0171 R | 0.0166 / 0.0166 R | 0.0182 / 0.0179 R |
| signed Sharpe | 0.75 | 0.0188 / 0.0187 R | 0.0187 / 0.0186 R | 0.0198 / 0.0196 R |
| signed Sharpe | alone | 0.0305 | 0.0288 | 0.0327 |
| return correlation | 0.25 | 0.0164 / 0.0164 R | 0.0159 / 0.0159 R | 0.0223 / 0.0223 R |
| return correlation | 0.50 | 0.0136 / 0.0136 R | 0.0134 / 0.0134 R | 0.0173 / 0.0173 R |
| return correlation | 0.75 | 0.0168 / 0.0167 R | 0.0168 / 0.0168 R | 0.0189 / 0.0189 R |
| return correlation | alone | 0.0252 | 0.0243 | 0.0339 |
| random | 0.25 | 0.0176 / 0.0175 R | 0.0177 / 0.0176 R | 0.0185 / 0.0184 R |
| random | 0.50 | 0.0147 / 0.0147 R | 0.0148 / 0.0148 R | 0.0155 / 0.0155 R |
| random | 0.75 | 0.0175 / 0.0174 R | 0.0176 / 0.0175 R | 0.0184 / 0.0184 R |
| random | alone | 0.0261 | 0.0263 | 0.0272 |

*held_out sample, size-industry* (replicated / paper)

| method | focal share | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| PM | 0.25 | 0.1647 / 0.1238 P | 0.1759 / 0.1280 P | 0.0879 / 0.0944 R |
| PM | 0.50 | 0.1004 / 0.0817 P | 0.1066 / 0.0845 P | 0.0620 / 0.0650 R |
| PM | 0.75 | 0.0761 / 0.0708 R | 0.0798 / 0.0731 R | 0.0631 / 0.0637 R |
| PM | alone | 0.2690 | 0.2876 | 0.1408 |
| long-only Sharpe | 0.25 | 0.0908 / 0.0928 R | 0.1118 / 0.1071 R | 0.0948 / 0.1018 R |
| long-only Sharpe | 0.50 | 0.0673 / 0.0684 R | 0.0783 / 0.0756 R | 0.0679 / 0.0709 R |
| long-only Sharpe | 0.75 | 0.0676 / 0.0679 R | 0.0728 / 0.0711 R | 0.0666 / 0.0672 R |
| long-only Sharpe | alone | 0.1381 | 0.1734 | 0.1475 |
| signed Sharpe | 0.25 | 0.0579 / 0.0562 R | 0.0568 / 0.0543 R | 0.0500 / 0.0519 R |
| signed Sharpe | 0.50 | 0.0514 / 0.0505 R | 0.0513 / 0.0498 R | 0.0475 / 0.0478 R |
| signed Sharpe | 0.75 | 0.0627 / 0.0622 R | 0.0643 / 0.0629 R | 0.0612 / 0.0607 R |
| signed Sharpe | alone | 0.0822 | 0.0806 | 0.0687 |
| return correlation | 0.25 | 0.0527 / 0.0517 R | 0.0588 / 0.0549 R | 0.0497 / 0.0495 R |
| return correlation | 0.50 | 0.0491 / 0.0484 R | 0.0528 / 0.0505 R | 0.0486 / 0.0484 R |
| return correlation | 0.75 | 0.0621 / 0.0615 R | 0.0650 / 0.0634 R | 0.0623 / 0.0621 R |
| return correlation | alone | 0.0730 | 0.0832 | 0.0657 |
| random | 0.25 | 0.0669 / 0.0665 R | 0.0695 / 0.0680 R | 0.0662 / 0.0658 R |
| random | 0.50 | 0.0584 / 0.0581 R | 0.0608 / 0.0596 R | 0.0578 / 0.0574 R |
| random | 0.75 | 0.0667 / 0.0663 R | 0.0695 / 0.0681 R | 0.0661 / 0.0657 R |
| random | alone | 0.0922 | 0.0956 | 0.0913 |

*held_out sample, exact stock* (replicated / paper)

| method | focal share | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| PM | 0.25 | 0.0261 / 0.0250 R | 0.0277 / 0.0260 R | 0.0292 / 0.0352 P |
| PM | 0.50 | 0.0186 / 0.0182 R | 0.0197 / 0.0191 R | 0.0206 / 0.0233 P |
| PM | 0.75 | 0.0198 / 0.0198 R | 0.0210 / 0.0210 R | 0.0221 / 0.0228 R |
| PM | alone | 0.0424 | 0.0450 | 0.0478 |
| long-only Sharpe | 0.25 | 0.0285 / 0.0280 R | 0.0313 / 0.0293 R | 0.0405 / 0.0404 R |
| long-only Sharpe | 0.50 | 0.0201 / 0.0199 R | 0.0219 / 0.0211 R | 0.0264 / 0.0263 R |
| long-only Sharpe | 0.75 | 0.0206 / 0.0206 R | 0.0220 / 0.0218 R | 0.0240 / 0.0240 R |
| long-only Sharpe | alone | 0.0457 | 0.0500 | 0.0665 |
| signed Sharpe | 0.25 | 0.0160 / 0.0170 R | 0.0167 / 0.0180 R | 0.0129 / 0.0140 R |
| signed Sharpe | 0.50 | 0.0141 / 0.0148 R | 0.0148 / 0.0157 R | 0.0137 / 0.0141 R |
| signed Sharpe | 0.75 | 0.0187 / 0.0191 R | 0.0197 / 0.0201 R | 0.0206 / 0.0206 R |
| signed Sharpe | alone | 0.0245 | 0.0255 | 0.0182 |
| return correlation | 0.25 | 0.0122 / 0.0122 R | 0.0132 / 0.0132 R | 0.0216 / 0.0216 R |
| return correlation | 0.50 | 0.0125 / 0.0125 R | 0.0134 / 0.0134 R | 0.0178 / 0.0178 R |
| return correlation | 0.75 | 0.0183 / 0.0183 R | 0.0195 / 0.0195 R | 0.0218 / 0.0218 R |
| return correlation | alone | 0.0176 | 0.0189 | 0.0332 |
| random | 0.25 | 0.0199 / 0.0199 R | 0.0212 / 0.0212 R | 0.0224 / 0.0224 R |
| random | 0.50 | 0.0166 / 0.0166 R | 0.0177 / 0.0177 R | 0.0188 / 0.0188 R |
| random | 0.75 | 0.0199 / 0.0199 R | 0.0211 / 0.0211 R | 0.0225 / 0.0225 R |
| random | alone | 0.0299 | 0.0317 | 0.0335 |

**The paper's statements about which selection is least concentrated:**

| claim | cells holding | cells in the paper | verdict |
|---|---|---|---|
| development 2025: return correlation least concentrated | 12 of 12 | 12 | R |
| held-out: return correlation least concentrated | 10 of 18 | 10 | R |
| held-out: signed Sharpe least concentrated | 8 of 18 | 8 | R |
| earlier-holdings selection more concentrated than the best return method | 18 of 18 | 18 | R |
| held-out PM portfolios more concentrated than return-correlation portfolios | 18 of 18 | stated without a count | R |

In the development sample, for which the paper makes no such statement, PM portfolios are more concentrated than return-correlation portfolios in 15 of 18 cells.

Held-out 2025 Q1 values quoted in Appendix D.2 (size-and-industry):

| method | quantity | replicated / paper |
|---|---|---|
| PM | selected_peer_alone | 0.2690 / 0.1972 P |
| signed Sharpe | selected_peer_alone | 0.0822 / 0.0793 R |
| PM | focal_share_0.50 | 0.1004 / 0.0817 P |
| signed Sharpe | focal_share_0.50 | 0.0514 / 0.0505 R |

**Earlier-holdings selection** (Table 22; all methods on the same pairs):

*size-industry*

| method | focal share | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| earlier holdings | 0.25 | 0.1207 / 0.1301 R | 0.1389 / 0.1380 R | 0.1342 / 0.1285 R |
| earlier holdings | 0.50 | 0.0752 / 0.0797 R | 0.0842 / 0.0837 R | 0.0813 / 0.0789 R |
| earlier holdings | 0.75 | 0.0657 / 0.0669 R | 0.0690 / 0.0683 R | 0.0670 / 0.0663 R |
| earlier holdings | alone | 0.2020 | 0.2329 | 0.2256 |
| PM | 0.25 | 0.1653 | 0.1730 | 0.0883 |
| PM | 0.50 | 0.1008 | 0.1048 | 0.0623 |
| PM | 0.75 | 0.0763 | 0.0782 | 0.0633 |
| PM | alone | 0.2699 | 0.2827 | 0.1414 |
| long-only Sharpe | 0.25 | 0.0909 | 0.0914 | 0.0951 |
| long-only Sharpe | 0.50 | 0.0674 | 0.0683 | 0.0681 |
| long-only Sharpe | 0.75 | 0.0678 | 0.0689 | 0.0668 |
| long-only Sharpe | alone | 0.1382 | 0.1383 | 0.1479 |
| signed Sharpe | 0.25 | 0.0579 | 0.0568 | 0.0500 |
| signed Sharpe | 0.50 | 0.0514 | 0.0509 | 0.0475 |
| signed Sharpe | 0.75 | 0.0628 | 0.0630 | 0.0612 |
| signed Sharpe | alone | 0.0821 | 0.0809 | 0.0687 |
| return correlation | 0.25 | 0.0526 | 0.0581 | 0.0498 |
| return correlation | 0.50 | 0.0491 | 0.0520 | 0.0487 |
| return correlation | 0.75 | 0.0622 | 0.0637 | 0.0625 |
| return correlation | alone | 0.0727 | 0.0819 | 0.0658 |
| random | 0.25 | 0.0671 | 0.0681 | 0.0664 |
| random | 0.50 | 0.0586 | 0.0596 | 0.0580 |
| random | 0.75 | 0.0669 | 0.0680 | 0.0663 |
| random | alone | 0.0925 | 0.0933 | 0.0915 |

*exact stock*

| method | focal share | 2025Q1 | 2025Q2 | 2026Q1 |
|---|---|---|---|---|
| earlier holdings | 0.25 | 0.0291 / 0.0305 R | 0.0324 / 0.0328 R | 0.0306 / 0.0323 R |
| earlier holdings | 0.50 | 0.0196 / 0.0202 R | 0.0214 / 0.0216 R | 0.0211 / 0.0219 R |
| earlier holdings | 0.75 | 0.0198 / 0.0200 R | 0.0211 / 0.0212 R | 0.0221 / 0.0223 R |
| earlier holdings | alone | 0.0484 | 0.0540 | 0.0507 |
| PM | 0.25 | 0.0261 | 0.0277 | 0.0292 |
| PM | 0.50 | 0.0186 | 0.0197 | 0.0206 |
| PM | 0.75 | 0.0198 | 0.0210 | 0.0221 |
| PM | alone | 0.0424 | 0.0450 | 0.0478 |
| long-only Sharpe | 0.25 | 0.0285 | 0.0313 | 0.0405 |
| long-only Sharpe | 0.50 | 0.0201 | 0.0219 | 0.0264 |
| long-only Sharpe | 0.75 | 0.0206 | 0.0220 | 0.0240 |
| long-only Sharpe | alone | 0.0457 | 0.0500 | 0.0665 |
| signed Sharpe | 0.25 | 0.0160 | 0.0167 | 0.0129 |
| signed Sharpe | 0.50 | 0.0141 | 0.0148 | 0.0137 |
| signed Sharpe | 0.75 | 0.0187 | 0.0197 | 0.0206 |
| signed Sharpe | alone | 0.0245 | 0.0255 | 0.0182 |
| return correlation | 0.25 | 0.0122 | 0.0132 | 0.0216 |
| return correlation | 0.50 | 0.0125 | 0.0134 | 0.0178 |
| return correlation | 0.75 | 0.0183 | 0.0195 | 0.0218 |
| return correlation | alone | 0.0176 | 0.0189 | 0.0332 |
| random | 0.25 | 0.0199 | 0.0212 | 0.0224 |
| random | 0.50 | 0.0166 | 0.0177 | 0.0188 |
| random | 0.75 | 0.0199 | 0.0211 | 0.0225 |
| random | alone | 0.0299 | 0.0317 | 0.0335 |


## Deviations from the paper

**Data**

- *Benchmark ETF returns* (s. 3.1). The paper uses month-end adjusted closes from Yahoo Finance, plus Form N-PORT returns for SOXX in 2025. All 20 series here are monthly total returns from Form N-PORT (`exp1_benchmarks.csv`). The adjusted-close source provided for in `src/config.py` (QuantX Dataloader) could not be used because its server certificate had expired when the data were collected. QQQ is a unit investment trust and files no N-PORT, so a Nasdaq-100 fund stands in: QQQM for the decision-date windows and USNQX for the two historical fitting windows. The effect of the source on the style weights was not isolated.
- *Cohort* (s. 3.1, Table 19). The study funds are the 326 portfolios and share classes listed in Table 19. The paper's hash for splitting families and ordering portfolios is not specified. The screen is rerun as a check (`exp1_screen.csv`): 147 of 148 development and 177 of 178 held-out portfolios pass it. The name patterns, the share-class ticker rule and the months of the 30-month screening history are choices of this implementation (`src/config.py`).
- *Company size and industry* (s. 3.5). The paper does not name the Russell ETFs; IWB (excluding IWR members, large), IWR (mid) and IWM (small) holdings from N-PORT are used. SIC codes come from Massive ticker details and then SEC EDGAR, and codes outside all 49 ranges are "Other". Size-and-industry fund and pair counts differ from Tables 4-7 while exact-stock counts match; the cause of the difference was not identified.

**Estimation choices the paper leaves open**

- The model is coded in Python instead of R/NIMBLE. The conjugate updates of the profile coefficients and precisions follow footnote 2; the latent memberships, shapes and scales use adaptive random-walk Metropolis. Each chain starts from a least-squares factorisation of its own random starts.
- WAIC_m averages each fund's likelihood over memberships by importance sampling (400 samples per fund and draw) and subtracts the estimated sampling-noise part of the penalty.
- The held-out sampler uses 1,000 burn-in sweeps and 100 sweeps between the 8 retained draws.
- Scores and overlaps equal to 10 decimals are ties; Sharpe weights below 1e-6 are set to zero.
- The spline basis of Appendix E.1 uses four equally spaced knots from the minimum to the maximum of each fitting score, boundary knots included.

**Material differences from the reported results**

- *Selected K* (s. 4.1.1, s. 5). WAIC_m selects K = 7, 13, 9 and 12 where the paper has 11, 8, 6 and 11. Chains settle in different posterior modes (`exp2_waic.csv`), and WAIC_m then varies irregularly with K. The main PM results keep the K selected by the paper's rule; results at the paper's K are reported beside them.
- *a and rho* (Appendix B). The estimates are more dispersed than the paper's. In `exp2_appendix_b.csv`, the largest rho is about 46 times the smallest for the 2025 evaluations (paper: about 2) and about 14 times for 2026 (paper: about 4). rho is defined relative to the profile labelled K, whose identity cannot be matched to the paper's, but the ratios do not depend on that choice. The cause was not identified.
- *Held-out least-similar peer, 2025* (Table 10). PM's overlap is well below the paper's at the selected K = 7. At K = 11 the held-out size-and-industry values are within 10% (`exp6_pm_k_sensitivity.csv`), but the development 2025 values then move away from Table 9 (14.4% against 9.6%, `exp5_pm_k_sensitivity.csv`). K moves this quantity strongly, and neither choice reconciles both tables.
- *Development least-similar peer, 2026 Q1* (Table 9). PM's overlap is above the paper's at K = 13 and below it at K = 8 (`exp5_pm_k_sensitivity.csv`). The result depends strongly on K, and neither value matches.
- *Cases C and D* (Figure 1). The PM percentiles move most of the way to the paper's values when K = 8 replaces K = 13, but remain above them (`exp6_paper_k_disagreement_cases.csv`). The remaining gap was not identified.
- *Top-k leaders* (Tables 5 and 7). At the selected K, return correlation leads PM in the 2025 top-5 cells where the paper has PM first, except held-out exact stocks in 2025 Q2. It also leads the held-out exact-stock top-3 in 2025 Q2, while PM leads the held-out size-and-industry top-3 in 2026 Q1 and the development exact-stock top-5 in 2026 Q1, in each case against the paper's order. At K = 11, PM regains the development size-and-industry top-5 lead, but not the exact-stock or held-out ones. The development top-10 cells led by long-only Sharpe differ from PM by 0.05 points or less.
- *Adding PM to the five conventional scores, 2025* (Tables 14-17). The paper reports lower OLS RMSE in every cell; here it is higher in both 2025 quarters for all three groups. At the paper's K the increase is much smaller but has the same sign (`exp8_paper_k_forecasts.csv`). The December 2024 regression gives the PM score a negative coefficient, unlike the December 2025 regression (`exp8_coefficients.csv`). The cause was not identified, and the paper's main forecasting claim is not reproduced for 2025. No chain or family refit of Appendix E gives a 2025 reduction under OLS (`exp9_chain_sensitivity.csv`, `exp9_family_sensitivity.csv`).
- *Spline-ridge with PM* (Appendix E). Several conventional-plus-PM cells move in the opposite direction to the paper, including the held-out 2026 Q1 size-and-industry and exact-stock comparisons. The paper's statements that its spline-ridge conclusions survive every family refit also do not hold here. The cause was not identified.
- *December 2025 fitting set* (Table 12). There are 62 funds and 1,698 pairs against the paper's 50 and 1,097, and 148 funds with complete 36-month returns against 147. Leaving out T. Rowe Price and JPFAX gives exactly 1,097 fitting pairs and the paper's 1,050 same-pairs count (`exp8_fitting_set_sensitivity.csv`). The paper does not say which reports are absent, so the main results keep all eligible reports.
- *Smaller gaps with no identified cause*: the carry-forward RMSE is lower than in Table 18; earlier-holdings selection gives lower later overlap than in Table 11; the signed-Sharpe held-out least-similar values differ by more than 10% in some cells; the worked example's OLS forecast is 35.35% against 39.34%; the largest per-pair error increase is 11.7 points against 22.9; the PM-selected peer of case A (Figure 4) is a different fund.

## Not reproduced

- Figure 5 (a diagram of which fund pairs enter the three forecast evaluations) is not drawn.
- Figures 7 and 8 (latent return patterns) are not drawn. The paper publishes no numerical profile values, and profile labels are arbitrary.
- Figure 9 (fund-by-fund PM and Sharpe weights for the 155 held-out funds) is not drawn; `exp4_largest_weights.png` covers the comparison of Figure 10.
- The MAE cells of the forecast tables are computed (`exp8_forecasts.csv`, `exp9_forecasts.csv`) but not compared with the paper value by value.
