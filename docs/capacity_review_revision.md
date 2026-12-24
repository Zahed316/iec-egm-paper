# Cooling capacity review and Energy reassessment

This revision follows the five-issue review of commit `01d418d`. The new outputs are in [data/capacity_review](../data/capacity_review/). Historical replay inputs, benchmark measurements, and the published Sobol records retain their original bytes. Both manuscript drafts use the official bilingual title and the locked Phase 1 research scope.

## 1. Capacity and inlet density

The reduced model now uses the actual inlet dry-air density for mass flow, heat capacity rate, cooling, transfer entropy and the entropy generation number. It uses inlet moist-air density and viscosity for the inlet Reynolds constraint. The reduced transport model continues to use midpoint conductivity and pressure-loss viscosity. The nonlinear model remains unchanged. This aligns airflow at a fixed frontal velocity without changing the existing solver equations or attributing all earlier deficits to saturation linearization.

At the frozen coordinates and temperature drops, the mass-basis contribution to the nonlinear-minus-reduced capacity was −45.06 W in moderate-dry air, −12.83 W in humid air and −27.84 W in cool-dry air. Their respective remaining temperature-drop contributions were −6.19 W, −118.81 W and −10.12 W. The historical hot-dry candidate failed the numerical and physical checks. Its decomposition is provisional.

The [design record](../data/capacity_review/capacity_designs.json) distinguishes the mass correction at the original coordinates from a full solve of the corrected reduced equations. Evaluating the corrected reduced model at the original coordinates changes both inlet mass flow and the predicted temperature drop. All four corrected reduced solutions satisfy the reduced stationary-point and second-order checks. Physical acceptance comes from the nonlinear replay.

| Climate | Target (W) | Archived nonlinear (W) | Corrected reduced at archived design (W) | Nonlinear at corrected stationary design (W) | Disposition of corrected stationary design |
|---|---:|---:|---:|---:|---|
| Hot-dry | 1800 | 1641.38 | 1705.43 | 1734.51 | Rejected by guards, local closure, adjusted entropy and exergy, load and saturation |
| Moderate-dry | 1500 | 1448.75 | 1456.74 | 1492.85 | Missed load and exceeded wet-channel saturation |
| Humid | 800 | 668.36 | 787.88 | 678.93 | Missed load and exceeded wet-channel saturation |
| Cool-dry | 1100 | 1062.05 | 1073.67 | 1088.50 | Missed load and exceeded wet-channel saturation |

The corrected moderate-dry stationary point at about 2.42 mm gap, 1.20 m length and 0.406 m/s also had a critical core branch pressure drop of 45.99 Pa. For a different geometry selected in a coarse numerical screen (4 mm gap, 0.30 m length, 0.45 split), the reduced model selects 0.95315 m/s for 1,500 W. At that speed the nonlinear model predicts 1,488.87 W, 11.21 Pa and 100.09% peak wet-channel relative humidity. At the same geometry the nonlinear crossing is 0.97001 m/s on 120 cells, about 1.8% higher. Using this speed across 60, 120 and 240 cells gives 1500.00231, 1500.00000 and 1499.99942 W. This crossing lies within the grid variation.

At 1.00 m/s the three grids give 1519.25262, 1519.25040 and 1519.24984 W and a critical core pressure drop of 11.77 Pa. All three pass the numerical, pressure, Reynolds and saturation checks. The head estimate helps select the operating point for the fan. The 19.25 W margin is specific to the model. A separate run on 180 cells bracketed the crossing at 0.96901–0.97101 m/s (1499.35–1500.65 W) and gave 1519.24998 W at 1.00 m/s, with peak wet-channel relative humidity of 99.8173%. Independently calculating flow with the ideal-gas law and sensible capacity with the dry-air heat capacity basis reproduced the corrected climate replays and all 17 paired Liu capacities in both scenarios. Separately calculating the packaged power, annual emissions and cost on the 180-cell run reproduced the reported rounded values. This example holds the geometry and split fixed for the two speed estimates. A complete common-domain search and a measured sizing margin remain open.

At 1,500 W credited cooling, with 80 Pa additional fan head and 15 W in auxiliaries under the archived packaged split-fan assumptions, the model draws 55.55 W and avoids 400.00 kg of CO₂ per year versus the assumed compression system. Cooling costs 0.0788 versus 0.0657 USD/kWh. At full modeled output, the coefficient of performance is 27.35 and the functional exergy efficiency is 9.47%.

## 2. External experiments

The primary [Liu full text](https://doi.org/10.5281/zenodo.3588290), Table 2, supplies all 17 steady cases. The [paired CSV](../data/capacity_review/liu_capacity.csv) reports observed and predicted temperatures and capacities, the reported-volume and illustrative mass splits, and a capacity calculated at the observed temperature drop. The pump-off event is transient. Product and exhaust nozzles use local density corrections. The 1.2 kg/m³ in Liu's Eq. (1) is the calibration reference for that conversion. A measured dry-air split would require flow and air-state data at the relevant stations. Liu reports a maximum propagated capacity uncertainty of 6.4% without individual intervals.

| Mapping | Overpredictions | Absolute relative errors above 6.4% | Mean bias (W) | MAE (W) | RMSE (W) |
|---|---:|---:|---:|---:|---:|
| Printed primary as inlet volume and working-volume fraction as mass-split proxy | 16/17 | 13/17 | +939.83 | 946.48 | 1077.28 |
| Illustrative distinct outlet stations | 17/17 | 15/17 | +1271.87 | 1271.87 | 1381.29 |

For the second mapping, the printed primary flow is treated as the sum of local product and exhaust volumes. The product state uses observed temperature and conserved dry-side humidity. The exhaust state comes from the model. We iterate exhaust density, total dry-air flow and mass split to consistency at 101,325 Pa. This scenario uses no fitted constants and does not establish how the original table was normalized. The mean bias grew. In test 11, the baseline overpredicted by 2,092 W. Substituting the observed temperature drop at the baseline mass flow yields 3,087.35 W against the reported 3,173 W. Of the original discrepancy, 2,177.55 W comes from the temperature drop at fixed baseline mass flow, partially offset by an 85.65 W capacity difference on the observed-drop basis. The alternative flow mapping still predicts 5,358.58 W. A cross-prototype empirical correction would lack support. Liu tests 2 and 3 share the printed air inputs. Reducing the reported water flow from 960 to 360 L/h coincides with a 0.5 K lower product temperature and 281 W higher capacity. The current model gives the same prediction for both tests because the inlet water flow and temperature are not operating inputs. These two observations do not calibrate a water-flow effect.

The [Lin author manuscript](https://pure.qub.ac.uk/files/528317782/ATE_2018_878_Revision_1_V0.pdf), §§2.3, 5.1 and 5.2, supplies printed velocity-trial endpoints for a closer prototype with ten flat pairs, 0.600 × 0.150 × 0.003 m, about 0.4 mm plate-plus-wick thickness, and wick-fed water. We used the reported geometry, modeled the nominal 0.33 split as a dry-air mass fraction, and kept the existing polymer-wall and film properties as assumptions. The figures below span six sampled inlet states per velocity, from 34.9–35.2 °C and 10.5–11 g/kg. The model's working path includes both dry and wet ducts. Lin measures from supply to each outlet. The test pressure sensor is rated ±1% of full scale, while the actual path includes baffles, a turn and a side exit. The pressure differences cannot be assigned uniquely to those features or calibrated against them. Values below are measured / modeled. [Paper DOI](https://doi.org/10.1016/j.applthermaleng.2018.07.092)

| Velocity (m/s) | Product temperature (°C) | Supply-to-product loss (Pa) | Supply-to-working loss (Pa) |
|---:|---:|---:|---:|
| 1.11 | 18.4 / 17.58–18.06 | 16.0 / 15.36–15.38 | 19.9 / 20.40–20.42 |
| 1.96 | 20.3 / 19.48–19.91 | 27.1 / 27.36–27.38 | 39.1 / 36.28–36.32 |

A separate 180-cell solve at 35.0 °C and 11 g/kg for each endpoint reproduced the corresponding temperatures and pressure losses within 0.001 K and 0.001 Pa. Temperature remains colder in these comparisons. Pressure errors change sign by path and speed. Lin's plotted and text summary capacity data do not establish independently paired capacity results at both selected points. The [raw workbook listing](https://doi.org/10.17632/w4js8hscms.1) identifies the file. The download returned HTTP 403. The [sensitivity CSV](../data/capacity_review/lin_flat_plate.csv) contains predicted capacity for reproducibility. No measurements were estimated from plots.

## 3. Wang and contribution

The [exact publisher preview](https://www.sciencedirect.com/science/article/pii/S0360544219301197) includes pressure loss in a combined entropy indicator and reports parametric design guidance. [OpenAlex](https://openalex.org/W2911593512) lists no open repository copy. Its access designation is only a lead. The same service did not list the open Lin author manuscript. The [British Library catalogue](https://eld.bl.uk/catalog/100078782893_0x000001) identifies reading-room access for the exact paper. The author-sharing page offers a request. No full text for the exact DOI was accessible through the publisher, the author repository search, or the bibliographic records. No author or library request was sent.

| Question | Exact *Energy* paper | Related full texts and this revision |
|---|---|---|
| Balances and pressure loss | Coupled mass, energy and entropy balances and a combined pressure-loss indicator are described. Local terms and boundary conditions remain unverified. | A separate paper from the same authors uses coupled transport balances (Eqs. 1–3, 10–11), capacity (13), and pressure losses for fan power (14). Its assumptions exclude local resistance from fan power. [Full text](https://thermalscience.rs/pdfs/papers-2018/TSCI180602304W.pdf) |
| Entropy partition and normalization | The combined measure is evident. Exact viscous, thermal and diffusive terms and the entropy-number denominator remain unverified. | The authors' other article distinguishes mechanical and other exergy in Fig. 3. This manuscript shows the three local entropy terms and the ratios used in its own design screen. [Other full text](https://doi.org/10.2298/TSCI171221153W) |
| Optimization and assessment | Parametric recommendations are reported. Full stationarity equations, active constraints and comparison at equal service remain unknown. | The revised contribution is the constrained reduced-model design and the same-coordinate nonlinear load check, with an explicit airflow correction example and a post-design comparison at equal useful cooling. Priority for these methods awaits a full-text comparison. |

The locked scope documents now reflect what the preview supports. The article applies the half-share result only in its stated interior limit and calls the cost and emissions comparison a post-design assessment. The introduction cites the related full paper separately.

## 4–5. Manuscript and decision

The revised English and Persian manuscript drafts lead with the design load check, explain the density decision, pair temperature with capacity, and add the flat-plate pressure comparison. Historical search inventories, uncertainty settings and economic inputs sit in a numerical appendix. The body retains one matched-duty example and introduces the two-objective search separately from the four post-design metrics.

**Major revision before submission to Energy.** The paper now has a numerical sizing result at a specified load and a limited equipment comparison. The journal's system-level focus makes the matched-duty scenario relevant, but the present study has a single airflow redesign illustration and no stronger evidence of packaged performance or cost. Remaining evidence includes the exact Wang equations, Liu nozzle mass flows or local states, and Lin paired inlet and outlet records. Separate core-versus-turn pressure measurements and a measured temperature or humidity profile would further test the transport model. The follow-up below now compares both design methods at common bounds and cooling targets. The capacity bias and scenario costs limit claims about field sizing and economic advantage. [Energy aims and scope](https://www.sciencedirect.com/journal/energy/about/aims-and-scope)

## Reproduction

The verification ran 43 tests, 21 manuscript checks, the Phase 2 closure and gradient spot-check, and the Sobol production smoke test with checkpoint reuse. The complete archive audit verified 824 inherited file hashes and 12,288 production evaluations with zero invalid cases. The staged archive audit verified 12 hashes. A full rerun reproduced the original three capacity-review data files byte for byte. A byte comparison against the committed versions verified the frozen benchmark data, historical replays and Sobol evidence.

```sh
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
python scripts/26_review_cooling_capacity.py --output /path/to/new/review --figures /path/to/figures
python -m pytest -q
python scripts/check_archive_hashes.py
python scripts/23_qualified_sobol.py --smoke --workers 2
python scripts/24_report_qualified_sobol.py
python scripts/24_report_qualified_sobol.py --full
python scripts/11_audit_manuscript_consistency.py
```

The full archive audit requires the local historical checkpoint files. New review output is separate from those records. The baseline comparisons use the existing fully developed channel setup and the 120-cell grid. The demonstration uses the stated design-domain limits and standard local, energy, entropy and exergy checks, followed by pressure, flow regime and saturation screening.


## Follow-up submission evidence

The [source review](submission_source_review.md) documents the exact Wang article and the experimental records checked. The Wang preview already puts pressure loss in the entropy indicator. Full text is still needed to compare the entropy partition, stationarity conditions and claimed novelty. The Lin workbook is listed publicly, but its file endpoints returned a browser challenge. The Liu archive contains the paper only.

A separate Lin full paper reports two pairs of inlet and product temperatures, four interior readings and an approximate exhaust temperature. Across sampled velocity and split settings, the product predictions are 0.40–1.09 K and 0.47–1.65 K too warm. The interior predictions are 0.18–1.36 K too warm and the second exhaust prediction is 0.61–1.84 K too cold. Matching probe coordinates between the 120- and 180-cell grids gives a maximum prediction change of 0.00174 K. Wet-channel relative humidity peaks at 100.43–100.93% in these runs, which fails the physical screen. These tests do not report paired cooling duties. [Profile results](../data/capacity_review/lin_profiles.csv)

The Liu residual breaks into a mean +1594.54 W from excessive predicted temperature drop and −654.71 W from the remaining mass-flow and reported-duty reconstruction. Every baseline dry-channel peak Reynolds number is below 1380. Changing the saturation law shifts individual duty predictions by −6.65 to −1.25 W from baseline. The constant-flux Nusselt limit shifts them by +138.37 to +385.56 W. These changes leave wet-channel supersaturation and the model's duty bias unresolved. They cannot identify a particular experimental cause. At the humid analytical design, anchoring the saturation line at the Buck dew point gives 803.56 W against the nonlinear 678.93 W. The line's intercept alone cannot account for the discrepancy. [Liu decomposition](../data/capacity_review/liu_bias_diagnostics.csv) · [Dew-point sensitivity](../data/capacity_review/dew_point_diagnostics.json)

### Same inputs and design limits

Both methods aim to minimize total core entropy generation at the original inlet states and minimum duties. They use the same fixed stack, fully developed transfer baseline, bounds and maximum pressure drop of 300 Pa. The reduced model checks inlet Reynolds number. On nonlinear replay both routes use Reynolds number ≤2300 on both channels and check the pressure drop, capacity, numerical residuals and saturation on faces and cell centers. The direct search uses 64 Sobol samples and three COBYLA restarts of up to 110 evaluations each on a 60-cell grid. Search constraints have a 1 W capacity reserve and a 0.0001 normalized reserve on the combined humidity and Reynolds limit. The final gate has zero slack and rechecks the selected point at 120 and 240 cells. A separate script reconstructs duty from dry-air mass flow and sensible temperature drop, sums entropy terms, reconstructs pressure from endpoint states, and calculates both streams' humidity and Reynolds number on 180 and 360 cells for the direct designs. The analytical candidates were independently replayed at 180 cells.

| Climate | Target (W) | Analytical replay (W) | Direct search (W) | Direct entropy (W/K) | Direct coarse solves | Direct elapsed (min) |
|---|---:|---:|---:|---:|---:|---:|
| Hot-Dry | 1800 | 1734.51 | 1800.08 | 0.4525 | 273 | 11.25 |
| Moderate-Dry | 1500 | 1492.85 | 1676.39 | 0.5128 | 298 | 14.90 |
| Humid | 800 | 678.93 | 800.99 | 0.0688 | 313 | 8.42 |
| Cool-Dry | 1100 | 1088.50 | — | — | 239 | 15.56 |

Every reduced candidate failed both capacity and saturation on replay. The direct search found three feasible designs, and the separate replay retained all three. A separate targeted scan located a feasible cool-dry point at a 5 mm gap, 0.55 m length, 0.40 working-air split and 1.30 m/s frontal velocity. It delivered 1408.79 W against 1100 W and passed the independent replay. This resolves feasibility under the shared constraints. The finite search remains insufficient for ranking the methods by entropy at equal delivered duty or making global optimality claims. In particular, the moderate-dry result delivers 176.39 W above the common minimum target.

Reduced solves took 0.21–0.39 s. The subsequent 240-cell replays took about 14–124 s. The direct timings include the coarse search and final replay. The first three direct records were recovered from completed per-climate console results after the original run stopped during cool-dry. Their analytical timings came from a new replay. Cool-dry was repeated under the same fixed protocol. Timings are illustrative wall-clock results on a single device with simultaneous verification jobs.

The final drafts passed 24 manuscript checks and 43 tests. The saved-spacing audit checked 425 records and the legacy Sobol recovery audit reproduced its outputs. The historical psychrometric audit also ran in a scratch directory. Its computed wet-bulb energy residuals were 2.26×10⁻¹⁰ to 1.06×10⁻⁹ J/kg dry air. Its generated prose overstates that closure as below 10⁻¹². The frozen report was left intact.

**Decision remains major revision.** The shared numerical comparison is complete. Priorities before submission are to verify the exact Wang formulation, resolve the remaining capacity and saturation discrepancies with compatible measured airflow and air states, and substantiate the 4E assumptions with documented system evidence or keep the claims explicitly at scenario level. The data do not yet support equipment sizing or packaged performance claims.

[Shared search](../data/capacity_review/shared_design_search.jsonl) · [Independent replay](../data/capacity_review/shared_design_verification.jsonl) · [Cool-dry scan](../data/capacity_review/cool_dry_feasibility.jsonl) · [Cool-dry replay](../data/capacity_review/cool_dry_verification.jsonl)

### Verification limits and recovery

The design replay independently reconstructs performance metrics and repeats the calculation on finer grids with the same nonlinear governing solver. This tests the reported arithmetic, numerical convergence and constraint checks. Validation of the governing model still depends on adequately paired physical measurements or an independent formulation. The manuscript audit now checks the units and climate rows of the comparison table. It compares the saved design coordinates and input parameters with those used by the verification replay.

The design search saves completed climates in an adjacent checkpoint. Use the original command with `--resume` to recover them. The checkpoint verifies the source files, inputs and package versions. A climate interrupted before its checkpoint is rerun from the beginning.
