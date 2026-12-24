<div align="center">

# `iec-egm-paper`

**Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers**

*Analytical KKT Conditions and Multi-Objective 4E Assessment*

کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E

**Research revision · Major Revision**
[English paper](manuscript/main_en.pdf) · [مقالهٔ فارسی](manuscript/main_fa.pdf) · [Published English PDF on GitHub](https://github.com/Zahed316/iec-egm-paper/raw/main/manuscript/main_en.pdf) · [PDF فارسی منتشرشده در گیت‌هاب](https://github.com/Zahed316/iec-egm-paper/raw/main/manuscript/main_fa.pdf) · [پاسخ به داوری](docs/response_fa.md) · [بازداوری مستقل](docs/independent_review_fa.md)

</div>

## Scope of the evidence

The English and Persian manuscript drafts use a common inlet density in both design models and add paired capacity results and a flat-plate experiment comparison. The [capacity revision and Energy decision](docs/capacity_review_revision.md) link the new results and archived evidence.

[Earlier review and run provenance](docs/final_review.md) · [Independent Energy review](docs/energy_review.md) · [Screened nonlinear selections](data/front_summary.json)

The release checks passed 47 tests and 26 manuscript checks. The earlier search returned 16 rows. After replay, saturation screening and deduplication, 14 distinct designs remain.

This revision replays historical designs and tests equal-duty economic scenarios. It does not claim a new certified Pareto front, superior hypervolume, sensitivity results transferable to long Pareto cores or priority over Wang et al. Both papers are anonymous research drafts. The consistency audit checks the documents and their numerical sources. It cannot certify experimental accuracy.

| Evidence | Finding |
|---|---|
| [Corrected designs and nonlinear load checks](data/capacity_review/capacity_designs.json) | The humid design gives 678.93 W against 800 W required. A shorter moderate-dry design gives 1,519.25 W against 1,500 W required. |
| [Archived KKT designs and trade-off candidates](data/design_replay.csv) | The four predicted capacities fall short. The hot-dry estimate also fails numerical checks. Of the 17 archived trade-off candidates, 15 pass the replay. |
| [Paired Liu data](data/capacity_review/liu_capacity.csv) and [Lin flat-plate data](data/capacity_review/lin_flat_plate.csv) | The model predicts too much cooling in 16 of 17 Liu tests. Lin provides a separate temperature and path pressure comparison at two speeds. |
| [Selection diagnostics](data/diagnostic_summary.json) | With the same minimum–maximum normalization rule applied again, both selection criteria move from design 14 to 10. |
| [Common cooling duty](data/common_service.csv) | The 486 accepted tariff, cost and lifetime scenarios exceed the cost of compression cooling. Another 162 cases are diagnostic only. |
| [Sobol recovery](docs/sobol_recovery.md) | All 132 numerical failures across 76 rows were resolved. Rankings for the historical box are withheld because 4943 of 8192 inputs exceed the laminar inlet limit. |

![Cost and break-even electricity at common duty](figures/service.png)

## Files

- [Reproduction guide (Persian)](docs/reproduction_fa.md) and [original referee report](REFEREE_REPORT_FA.md)

- [English LaTeX](manuscript/main_en.tex) and [technical summary](manuscript/manuscript_en.md)
- [متن فارسی](manuscript/main_fa.tex) و [خلاصهٔ فنی](manuscript/manuscript_fa.md)
- [Highlights](manuscript/highlights_en.tex), [BibTeX](manuscript/references.bib) and [metadata manifest](data/manuscript_refs_manifest.json)
- [Original report](REFEREE_REPORT_FA.md), [fan and economic assumptions](docs/fan.md), [design decisions](DECISIONS.md) and [document checks](data/phase5_submission_audit_report.md)
- [Frozen inputs and SHA-256 manifest](data/replay_inputs/manifest.json) from commit 3894ddc. The Phase 3 files outside that directory are working files for the optimization pipeline. Old numbered figures and pre-revision reports are historical.

## Reproduce the current drafts

Use Python with NumPy, SciPy, Matplotlib and pytest. The LaTeX build needs elsarticle, BibTeX, XePersian, Vazirmatn and Latin Modern. Run from the project root.

```sh
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg
review_dir=$(mktemp -d)
python3 scripts/26_review_cooling_capacity.py --output "$review_dir/data" --figures "$review_dir/figures"
python3 scripts/27_compare_design_methods.py --output "$review_dir/shared_design_search.jsonl"
python3 scripts/27_compare_design_methods.py --cool-dry-probe --output "$review_dir/cool_dry_feasibility.jsonl"
python3 scripts/28_diagnose_capacity_bias.py --output "$review_dir/liu_bias_diagnostics.csv" \
  --dew-point-output "$review_dir/dew_point_diagnostics.json"
python3 scripts/29_review_lin_profiles.py --output "$review_dir/lin_profiles.csv"
python3 scripts/30_verify_shared_designs.py "$review_dir/shared_design_search.jsonl" \
  --output "$review_dir/shared_design_verification.jsonl"
python3 scripts/30_verify_shared_designs.py "$review_dir/cool_dry_feasibility.jsonl" \
  --output "$review_dir/cool_dry_verification.jsonl"
python3 -m pytest -q
PDF_QA_DIR="$(mktemp -d)" sh scripts/25_finalize_manuscripts.sh
python3 scripts/check_archive_hashes.py
```

If a design search stops, rerun it with the same arguments and `--resume`. The adjacent checkpoint saves completed climates and verifies the inputs, source hashes and Python package versions. An interrupted climate starts again from its first evaluation. Use a new output path when changing the protocol.

Compare the regenerated numerical results with `data/capacity_review/`. Search times vary by device and load. Use a separate checkout if rerunning the historical replay and economic scripts, which write to tracked evidence paths. [Capacity review and reproduction details](docs/capacity_review_revision.md)

The finalizer checks the Sobol evidence, regenerates the figure and result paragraphs, and builds both PDFs in a temporary directory. It records the source, figure and PDF hashes. Use `sh scripts/25_finalize_manuscripts.sh --preflight` to check Python and TeX tools before a build. Set `PDF_QA_DIR` to an absolute directory to export page images for visual review. On Termux, the manuscript build can use a Debian proot toolchain through `TEX_RUNNER`, an executable that runs the requested command from the same build directory with access to its sibling `figures/`. `BIBTEX` selects the BibTeX executable and `PYTHON` selects the project Python.

The diagnostic figures use the archived predictions for Liu. Script 11 compares them with the [independent replay](data/liu_replay.csv). [Recalculated annual accounts](data/service_crosscheck.csv) test the economic results on the 15 retained designs. The live experimental pipeline is in script 07. The public benchmark inputs are in [benchmarks_verified.json](data/benchmarks_verified.json). The public data reproduce the reported checks. Exact laboratory flow and pressure records would support a stronger comparison.

## Physically screened sensitivity run

```sh
export OPENBLAS_NUM_THREADS=1
python3 scripts/24_report_qualified_sobol.py
python3 scripts/23_qualified_sobol.py --smoke --workers 2
```

The qualified box completed 12288 production evaluations with 0 invalid samples. See the [numerical report](data/qualified_sobol_v1/report.md).

![Sobol point estimates and confidence intervals](figures/qualified_sobol.png)

The audit runs from a checkout. A fresh simulation uses a separate working directory and leaves the published evidence intact. The [reproduction guide](docs/qualified_sobol.md) describes the checks, nested designs, bootstrap and checkpoints. The [independent Energy reassessment](docs/energy_sobol_reassessment.md) reviews the remaining publication issues.

## Historical optimization and sensitivity runs

These runs can take hours. Scripts 08 and 09 keep local checkpoints under the ignored directory `data/.sobol_cache`. Set `IEC_WORKERS` from 1 to 4. Run 09 on a front that has passed the new checks. A failed numerical gate is grounds for withholding estimates. The historical front contains rejected points and cannot be passed directly to 09.

```sh
export IEC_WORKERS=2
python3 scripts/07_validate_benchmarks.py
python3 scripts/08_pareto_and_kkt_comparison.py
python3 scripts/09_4e_and_sensitivity.py --only-seeds 42 137 2026
python3 scripts/09_4e_and_sensitivity.py
```

To audit a completed batch, supply its .npz file to script 15 with `--batch`. The audit is saved beside the batch. See [recovery instructions](docs/sobol_recovery.md) for the frozen inputs. Cold-start searches and changes to the numerical code can require new evaluations. The holdout samples test coverage. They do not establish equal computational budgets. The economic grid uses assumed prices. The authors still need independent cost data and independent matching measurements before claiming field performance.
