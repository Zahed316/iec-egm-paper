# Physically screened Sobol study

The frozen domain passed 64 corner and 1024 interior tests. The 40-cell production run recorded 12288 evaluations. The original run verified all 824 archived file hashes. The checkout audit recomputes the results from the published records. The full audit also checks the original files and local checkpoints.

| Input | Lower | Upper |
|---|---:|---:|
| T_in_C | 28 | 42 |
| RH_in | 0.15 | 0.5 |
| H_mm | 5.5 | 6.5 |
| L_m | 0.2 | 0.3 |
| r | 0.45 | 0.65 |
| u_f | 0.9 | 1.2 |

[Frozen domain](95f46f0f360e9a6f3770ff0ef90888e767c56a0e608ad18c56ca86ab8e112de8/domain.json) · [Qualification](95f46f0f360e9a6f3770ff0ef90888e767c56a0e608ad18c56ca86ab8e112de8/qualification_0.json) · [Seed 42 diagnostics](95f46f0f360e9a6f3770ff0ef90888e767c56a0e608ad18c56ca86ab8e112de8/production_42.json) · [Seed 137 diagnostics](95f46f0f360e9a6f3770ff0ef90888e767c56a0e608ad18c56ca86ab8e112de8/production_137.json) · [Seed 2026 diagnostics](95f46f0f360e9a6f3770ff0ef90888e767c56a0e608ad18c56ca86ab8e112de8/production_2026.json) · [Original file hashes](original_hashes.json) · [Indices, intervals and ranks](95f46f0f360e9a6f3770ff0ef90888e767c56a0e608ad18c56ca86ab8e112de8/statistics.json)

The bounds cover short cores. The study does not establish sensitivity for longer Pareto designs or prove validity between sampled coordinates. The packaged-unit and tariff assumptions are held fixed.

Production invalid counts by seed are {'42': 0, '137': 0, '2026': 0}.

Qualification peak Reynolds number 2057.75827, peak RH 0.962142, and 0 same-coordinate retries.
Maximum absolute residuals energy 5.61e-15, entropy raw 0.0034, entropy adjusted 1.27e-12, exergy raw 0.00339, exergy adjusted 5.33e-13, local 5.55e-12.

Production peak Reynolds number 2045.29435, peak RH 0.939755, and 0 same-coordinate retries.
Maximum absolute residuals energy 4.77e-15, entropy raw 0.00314, entropy adjusted 1.93e-12, exergy raw 0.00313, exergy adjusted 6.05e-13, local 5.78e-12.

The first 256 paired rows are nested within each 512-row design. Intervals use 1000 paired row-resamples per seed and size. They describe empirical row-resampling uncertainty within a scrambled design. Between-seed variation is reported separately.

| Output | Range | Largest absolute index change, 256 to 512 | 512-row pairwise ρ for S1 | 512-row pairwise ρ for ST | Largest ST inputs (42 / 137 / 2026) |
|---|---:|---:|---|---|---|
| S_gen | 0.09253 to 0.8706 | 0.012 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | RH in / RH in / RH in |
| N_s | 0.0003078 to 0.002701 | 0.011 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | RH in / RH in / RH in |
| Be_th | 0.9558 to 0.9965 | 0.016 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | RH in / RH in / RH in |
| COP_e_core | 118.8 to 798.2 | 0.018 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | RH in / RH in / RH in |
| COP_e_sys | 4.265 to 26.32 | 0.022 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | RH in / RH in / RH in |
| eta_ex | 0.00544 to 0.05524 | 0.020 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | T in / T in / T in |
| CO2 | 22.81 to 367.6 | 0.022 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | RH in / RH in / RH in |
| UCC | 0.06792 to 0.2677 | 0.030 | 1.00, 1.00, 1.00 | 1.00, 1.00, 1.00 | RH in / RH in / RH in |

Pair order is 42–137, 42–2026 and 137–2026.
At 256 rows the minimum pairwise ρ was 0.886 for N_s, S1, seeds 42-137.
All pairwise ranks agreed at 512 rows (ρ = 1).

At 512 rows, 15, 14, 13 of 48 first-order intervals included zero for seeds 42, 137 and 2026, respectively. The JSON includes every interval and both sizes. All indices retain their original numerical signs.

![Seed 42, 512-row sensitivity with paired intervals](../../figures/qualified_sobol.png)
