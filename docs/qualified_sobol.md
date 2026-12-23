# Physically screened Sobol study

Run the following from the repository root with NumPy, SciPy and Matplotlib installed.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/23_qualified_sobol.py --workers 4 --qualify-only
python scripts/23_qualified_sobol.py --workers 4
python scripts/24_report_qualified_sobol.py
python -m pytest -q
python scripts/11_audit_manuscript_consistency.py
```

The first command is an optional standalone check before production. Qualification uses the 64 corners and 1024 independent interior draws from RNG seed 8149. A failed trial shrinks the radius of every interval by a factor of 0.8 about the original midpoint. The **active run** file points to the immutable source and environment signature. Each attempt stays under the same signature in a separate qualification file. The frozen box is conditional on the specified mesh and model settings. Its short cores limit applicability to the longer Pareto designs, whose capacity and pressure constraints are additional requirements.

The production run uses six independent uniform inputs and three scrambled Sobol seeds (42, 137 and 2026). Each seed evaluates eight aligned blocks, with 512 points per block and a nested 256-point prefix. This gives 12288 evaluations across seeds and both sample sizes. Same-coordinate retries change numerical settings only. Each record includes every attempt, final face and midpoint tests, the five local residuals, raw and adjusted closure, guard counts and the eight sensitivity outputs.

Checkpoints with coordinate and content verification are stored under the ignored `data/.sobol_cache/qualified_sobol_v1/` directory. Rerunning the same command validates and reuses matching batches. Completed diagnostics, the frozen domain and statistics appear under `data/qualified_sobol_v1/<signature>/`. Preserve the checkpoints to run the full audit, which regenerates all coordinates and checks the production records against them. The original arrays and recovery evidence remain in their previous locations, with their SHA-256 values recorded in `original_hashes.json`.

A solver state clamp or a physical violation invalidates that trial. An invalid production sample blocks all rankings for the frozen domain. A second numerical attempt is allowed at the same coordinate, and neither attempt is removed from the diagnostics. The report retains the signed first-order and total-order estimates, gives 95% percentile intervals from 1000 paired row-resamples, and checks between-seed ranks separately. Row bootstrap intervals are empirical uncertainty diagnostics for an individual scramble.

The [legacy Sobol study](sobol_recovery.md) documents the broader domain and its physical failures. The new screening tests apply the existing Reynolds limit, the existing dry- and wet-stream state equations, and the same Buck saturation pressure used in the solver.

The local run corrected an array-broadcasting error before generating its first production coordinates. Its new signature imported unchanged qualification records after verifying all source checkpoint checksums. The import provenance and earlier run directory remain available.

The state-clamp counters cover pressure, humidity ratio and film temperature, including transient updates. Transport-correlation input bounds and Newton step damping are internal numerical operations outside these counters. The audit requires the local original archives referenced by the hash inventory.
