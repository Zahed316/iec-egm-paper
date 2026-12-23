# Numerical recovery of the original Sobol samples

For the qualified short-core study and its checkout or full archive audits, see the [reproduction guide](qualified_sobol.md). This page describes the historical design.

All 132 original rejections were reproduced. Every retry passed the same numerical tests at the same six input values and the same 40-cell resolution. The [complete numeric table](../data/sobol_numeric.csv) contains 8192 unique seed, block and row combinations. It retains the original 8060 successful outputs and uses the new solves only for missing outputs. No rows were removed, substituted or imputed.

| Seed | Original failures | Affected paired rows | Failed after retry | Inlet Re above 2300 |
|---|---:|---:|---:|---:|
| 42 | 66 | 40 | 0 | 2470 |
| 137 | 32 | 19 | 0 | 1239 |
| 2026 | 34 | 17 | 0 | 1234 |

## Diagnosis

[Original replay](../data/sobol_initial.json) shows 107 failures in the adjusted entropy and exergy balances alone, 11 in local balances alone and 14 in both. The two adjusted balances share thermodynamic terms. These counts describe failed checks, not independent causes.

The [retries](../data/sobol_recovery.json) increased Gauss–Legendre quadrature from 4 to 16 points to integrate nonlinear terms such as log vapor pressure. A fixed-field regression test compares orders 4, 16 and 32. The relative film stopping threshold went from 1e-13 to 4e-15 and the Anderson history from 10 to 36 to reduce residuals after the conservative projection. The combined retry does not identify a unique cause for each case.

| Maximum over retries | Observed, rounded | Strict limit |
|---|---:|---:|
| Five local equations | 3.00e-9 | 1e-8 |
| Energy | 1.67e-15 | 1e-12 |
| Adjusted entropy | 1.15e-12 | 1e-11 |
| Adjusted exergy | 6.49e-13 | 1e-11 |

Raw Buck residuals are in the retry ledger. Each final sweep used safeguarded bisection in at least one cell. No final sweep reported a pressure, humidity or film clamp. The solver records final-sweep counters only.

## Physical interpretation

Eight retries exceeded the peak Reynolds limit and eleven others predicted dry-side supersaturation. Keep these 19 numerical outputs for diagnostics only. Across all inputs, the inlet Reynolds screen alone rejected 4943 samples. The other 8060 stored solutions lack complete local domain diagnostics. Passing the inlet test cannot establish validity throughout a channel. Reporting indices after removing individual members would break the paired design. A separate physically justified sampling domain is required for response rankings.

## Local reproduction

Run from the project root with the scientific dependencies installed.

```sh
python3 scripts/22_replay_initial_failures.py
python3 scripts/20_recover_sobol.py
python3 scripts/21_check_recovery.py data/.sobol_cache/850e6017059e59ac05ca
```

The third step reads the original local batches. Their hashes appear in [the batch checks](../data/sobol_checks.json). They remain untouched. Script 21 regenerates the coordinates from the scrambles, verifies exact identity and checks the merged outputs for finiteness. New script 09 runs have a separate cache and withhold rankings on missing or failed physical checks. See [the decision record](adr/0004-sobol-recovery.md).

The archived recovery used the guard accounting available at the time. A regression replay of seed 42, block 0, row 157 (zero-based) uses the original coordinate and the refined 40-cell settings. The cumulative guard test is defined in `tests/test_sobol_recovery.py`. The improved accounting can expose transient humidity clamps even when the final residuals pass. The archived results and historical conclusions remain linked to their original criteria.
