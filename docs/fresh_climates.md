# Climate search audit

The four climate checkpoints in [fresh_climates.json](../data/fresh_climates.json) come from Part A of the isolated script 08 run. To reconstruct that script, apply [the reverse delta](../data/fresh_climates.patch) to a temporary copy of script 08 and check SHA-256 against the JSON. This run predates per-task cost accounting. No equal-budget or hypervolume advantage can be inferred.

COBYLA minimizes total entropy generation at each prescribed load. Its retained designs are feasible candidates only. The Hot-Dry run found no accepted candidate. All four initial linear designs miss the nonlinear load, so a relative optimality gap is undefined. Physical quantities from numerically rejected states are diagnostics only.

Run `python3 scripts/17_verify_climates.py` to regenerate [the checks](../data/fresh_climate_checks.json) at 120 cells using the project acceptance tests. The three Hot-Dry fixed probes are a separate feasibility check outside the optimizer. In the JSON, x contains H and L in m, r and frontal speed in m/s. Energy is a relative residual. Entropy and exergy arrays list raw then adjusted relative residuals.

The archived Part A search predates the peak Reynolds check along both channels. The separate replay records inlet dry Reynolds number and peak dry and wet values. Only the replay determines current eligibility. Script 08 now uses the larger of the two peaks during search as well. A fresh search can therefore change the selected candidates.
