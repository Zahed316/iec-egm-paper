# Energy submission decision — 23 December 2026

**Major revision. Hold submission.** The [independent reviewer](energy_review.md) assessed the draft before the last edits. This follow-up records the authors’ checks. It is not a second independent endorsement.

The [independent Sobol reassessment](energy_sobol_reassessment.md) is the current publication review. This document records the earlier revision.

## What changed

- The conditional half-Bejan result now requires an inactive load constraint and fixed split. Active load multipliers can change the spacing derivative. The theorem alone does not establish priority.
- The [21-design replay](../data/design_replay.csv) now includes peak Reynolds values. No additional archived candidate failed this check. The hot-dry linear design misses the load and fails local, entropy and exergy tests. The [separate probe](../data/fresh_climate_checks.json) establishes feasibility only.
- The papers separate credited demand from full output and explain the algebraic dependence of the two exergy residuals. Temperature bias remains systematic across the 17 steady measurements. Direct measurements of pressure loss and spacing performance for this geometry are still missing.

## Which results can be used

[Search record](../data/search_record.json) and [raw candidates](../data/fresh_front.csv) preserve the earlier implementation described in [the climate audit](fresh_climates.md). The three holdouts accepted 25, 23 and 21 of 128 draws under the earlier criteria. They were not replayed with the new peak Reynolds and dry saturation tests. Disregard the original hypervolume gain and selections. Computational budgets differed.

[Independent replay of search outputs](../data/front_checks.json) uses the same physical solver. Rows 9 and 10 coincide. Row 16 violates dry saturation at local pressure. [Recomputed selections](../data/front_summary.json) use min–max scaling over the 14 remaining designs. These are sample-dependent choices. The two endpoints and the search itself have not been regenerated under the added constraints. The 425 spacing checks likewise describe the saved sweep only.

The [numerical recovery](sobol_recovery.md) restored all 132 failed evaluations in 76 paired rows. The [inlet audit](../data/sobol_checks.json) found 4943 Reynolds violations among 8192 inputs. Among the retries, 8 exceed the peak Reynolds limit and 11 others predict dry supersaturation. The sampling domain must change before physical sensitivity rankings can be defended. Retain the full original design as a diagnostic record.

## Reproduction

Run scripts 17, 18 and 19 in order for the saved nonlinear candidates. Script 18 checks each dry node using local pressure. Script 19 compares replayed objectives against the saved search before selecting. Run scripts/check_spacing.py for the saved sweep, then scripts 14 and 11 for figures and document checks after rebuilding both PDFs. Script 08 now removes repeated objective pairs and rejects supersaturation. A new search may differ from the frozen files.

The economic result remains negative under the assumed prices. A methods paper can report this result. Field performance, general optimality, a verified advantage over prior work and commercial viability are unsupported.
