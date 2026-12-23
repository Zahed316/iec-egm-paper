# Physically screened Sobol study

## Audit the published result from a checkout

Install NumPy, SciPy and pytest in the project Python environment. Matplotlib is required to regenerate figures.

```sh
export OPENBLAS_NUM_THREADS=1
python3 scripts/24_report_qualified_sobol.py
python3 scripts/check_archive_hashes.py
python3 scripts/11_audit_manuscript_consistency.py
```

The checkout audit regenerates the qualification and production coordinates, checks the physical and numerical diagnostics, and recomputes both index families, 1,000 paired bootstrap intervals and Spearman ranks from the tracked records. It checks tracked legacy hashes and the run's provenance digest. The staged hash check verifies the separate frozen replay inputs and tracked legacy artifacts against their manifests.

## Full audit with the local archive

Use the Git checkout and restore the archived files to their paths in [the legacy hash manifest](../data/qualified_sobol_v1/original_hashes.json). Restore `data/.sobol_cache/qualified_sobol_v1/<signature>/` for both the published signature and its prior qualification signature, including the eight-row JSON checkpoints. The required signatures and import checksums are in the published run's qualification import record. The [source revision map](../data/qualified_sobol_v1/source_revisions.json) pins the exact source tree used in production. Use a Git checkout with that revision in its history.

```sh
python3 scripts/24_report_qualified_sobol.py --full
```

Keep the ignored cache as a local or privately backed-up archive. Restore it from the original backup for a full historical audit. A fresh run generates its own checkpoint and provenance history.

## Start or resume an independent run

```sh
python3 scripts/23_qualified_sobol.py --preflight-only
python3 scripts/23_qualified_sobol.py --smoke --workers 2
python3 scripts/23_qualified_sobol.py --qualify-only --workers 4
python3 scripts/23_qualified_sobol.py --workers 4
python3 scripts/24_report_qualified_sobol.py --run-dir data/qualified_sobol_work
```

The preflight constructs all production coordinates and checks block shape, bounds, nested prefixes and dry inlet Reynolds number. The smoke test solves and reloads one eight-row production checkpoint in a temporary directory. Qualification checks 64 corners and 1,024 independent interior probes. A failed trial shrinks all intervals about the original midpoint. The frozen domain covers short channels. Longer Pareto designs also require capacity and pressure checks.

A repeat of the same run verifies existing checkpoints and schedules the missing chunks. `--output` sets the working directory, which defaults to the ignored `data/qualified_sobol_work/`. Use a separate directory for a distinct study. A qualification-only operation preserves an existing terminal state. Each attempt retains convergence, local balances, raw and adjusted closure errors, face and center physical checks, and transient state clamps. Numerical retries use the original coordinate. An unresolved production failure blocks rankings for the entire domain.

The prior study's 8,192 samples and their recovery records remain available as [diagnostic evidence](sobol_recovery.md). The published sensitivity run resolves validity for the declared short-core input distribution. Its bootstrap intervals describe resampling within individual scrambles. The [independent review](energy_sobol_reassessment.md) records the remaining scientific limits.
