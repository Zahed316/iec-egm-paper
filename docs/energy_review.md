# Independent review for Energy

**Major revision. Hold submission.** Review of the local English research draft and implementation on 23 December 2026, before the next round of fixes. This assessment applies to the archived-design replay. It cannot certify computations still in progress.

The defensible contribution is a test of where a linear stationary design fails when transferred to a nonlinear model. Four capacity misses, of which three pass the numerical criteria, justify investigating that problem. They cannot establish a universal correction. The paper needs to explain why an engineer should use the reduction and where a second nonlinear check is indispensable.

## Independent checks

I recomputed the following quantities from the supplied CSV records using ordinary arithmetic, without calling the authors' aggregation routines. These are checks on processing. No new experimental observations or independent full solver runs underlie this report.

- [Temperature errors](../data/liu_replay.csv). Arithmetic mean and root mean square of the 17 steady signed errors give −3.22338 and 3.49535 K. Exclude the transient before aggregation. All steady errors have the same sign. Leaving one observation out does not remove systematic model discrepancy. The reference differs in geometry and water circulation. Limit conclusions to comparison under mismatch. Pressure loss and optimal spacing still lack direct validation.
- [Service accounts](../data/common_service.csv). Filtering on empty exclusion reason leaves 486 records. The minimum and maximum row-wise IEC to compression cost ratios are 1.589 and 16.431. These are combinations of assumptions on three accepted designs. No probability of economic success follows from their count. A cost disadvantage is publishable if the assumed investment and water use are transparent and the conclusion stays local to the scenarios.
- [Candidate replay](../data/design_replay.csv). For the 15 eligible rows, multiplying full-output COP by required watts divided by delivered watts gives 36.34–41.36. Explicitly distinguish this useful-duty value from the reported 36.45–41.48 at full output. Identify fan arrangement and product basis for each metric.

## Major issues requiring disposition

1. **Constrained optimum.** In [the theorem](../manuscript/main_en.tex), premise 5 omits the cooling requirement. At fixed flow, split and length the load still depends on spacing through N. With positive coefficients the strictly convex scalar objective has the stated interior minimum only if the stationary spacing is feasible. A binding load can truncate the interval even if all other coordinates are fixed. Require feasible interior spacing and zero load multiplier for the unrestricted differentiation. Present 0.50 as the equal-power limit. The calculation does not establish priority.
2. **Physical feasibility.** In the reviewed [solver](../src/iec_egm/bvp_solver.py), Re_d_in used only the inlet and Re_w_max used the two ends. The [screen](../src/iec_egm/screening.py) therefore did not guarantee the stated local laminar condition. Test maxima across the final dry and wet profiles, including endpoints, with a regression case for an interior violation. Recheck accepted candidates. Rows 16 and 17 exceed unity effectiveness relative to inlet dew point and fail local residual tests. Compare vapor pressure with saturation at actual local temperature and pressure before inferring condensation from inlet-referenced effectiveness.
3. **Numerical evidence.** The hot-dry KKT row also fails adjusted entropy and exergy at 7.704 and 7.717 times 10⁻¹¹. Report all exclusions. A converged iteration supplies no discretization uncertainty. Establish mesh sensitivity for representative accepted and near-boundary designs. Show common-domain independent comparisons before claiming a new front. Do not rank sensitivities computed from blocks with missing evaluations.
4. **Exergy accounting.** In [four_e.py](../src/iec_egm/four_e.py), the same electrical input minus core hydraulic work is added to both sides of the system ledger. Subtraction reduces to the core discrepancy before normalization. Label this a bookkeeping check. An independent fan validation would need independently determined outlet states or dissipation. Explain that product exergy uses modeled supply pressure and full output.
5. **Scope and sources.** The draft introduction establishes only a narrow comparison against [Wang et al.](https://doi.org/10.1016/j.energy.2019.01.099). Full equations were unavailable to this reviewer. Retain the uncertainty about friction. Explicitly identify assumed prices, index ratio and operating parameters as illustrative wherever results are summarized. Quantitative procurement advice would require traceable quotations. Do not infer a general economic ranking across climates from a single geometry per climate.

## Editorial issues

Distinguish specific enthalpy from convective coefficients in the conservation and flux equations. Identify the analytic design coordinates or link a permanent table. Add a conclusion separating the three verified deficits, negative cost comparison and unsupported generalizations. Check that the abstract, highlights and both languages give the same qualifications.

## Decision rule

A methods paper could proceed to another review after correcting feasibility checks, documenting their effects and providing reproducible, bounded numerical evidence. A claim of experimentally established design superiority remains unsupported. This report does not verify external bibliographic records, manuscript translation or rendered page quality.
