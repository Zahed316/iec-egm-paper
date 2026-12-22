<div align="center">

# `iec-egm-paper`

**Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers**

*Analytical KKT Conditions and Multi-Objective 4E Assessment*

کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E

<p>
  <img alt="Target Journal" src="https://img.shields.io/badge/Target%20Journal-Energy%20(Elsevier%20Q1)-1B365D?style=flat-square" />
  <img alt="Verification Tests" src="https://img.shields.io/badge/pytest-11%2F11%20passed-0E6B74?style=flat-square" />
  <img alt="Consistency Audit" src="https://img.shields.io/badge/Phase%205%20Audit-11%2F11%20passed-2E7D32?style=flat-square" />
  <img alt="DOI Verified" src="https://img.shields.io/badge/References-32%20DOI%20%2B%201%20%5BNo%20DOI%5D-4A5568?style=flat-square" />
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" />
</p>

**[⬇️ Download English PDF](https://github.com/Zahed316/iec-egm-paper/raw/main/manuscript/main_en.pdf)** · **[⬇️ دانلود PDF فارسی](https://github.com/Zahed316/iec-egm-paper/raw/main/manuscript/main_fa.pdf)** · **[📄 Browse Manuscript Folder](manuscript/)** · **[📊 Verification Reports](data/)**

</div>

---

## 📥 Manuscript Deliverables

| Deliverable | Format | Quick Access |
| :--- | :---: | :--- |
| **English Reference Paper** (*Elsevier Energy*) | PDF (`elsarticle`, 2-col) | [View](manuscript/main_en.pdf) · [Download](https://github.com/Zahed316/iec-egm-paper/raw/main/manuscript/main_en.pdf) · [Source `.tex`](manuscript/main_en.tex) |
| **Persian Thesis-Aligned Paper** (*Vazirmatn*) | PDF (`XePersian`, A4) | [View](manuscript/main_fa.pdf) · [Download](https://github.com/Zahed316/iec-egm-paper/raw/main/manuscript/main_fa.pdf) · [Source `.tex`](manuscript/main_fa.tex) |
| **English Markdown Mirror** | Markdown + KaTeX | [`manuscript/manuscript_en.md`](manuscript/manuscript_en.md) |
| **Persian Markdown Mirror** | Markdown + KaTeX | [`manuscript/manuscript_fa.md`](manuscript/manuscript_fa.md) |
| **Elsevier Highlights** (5 bullets, ≤ 85 chars) | LaTeX | [`manuscript/highlights_en.tex`](manuscript/highlights_en.tex) |
| **Verified Bibliography** (CrossRef / OpenAlex) | BibTeX | [`manuscript/references.bib`](manuscript/references.bib) (`33/33` author-verified) |

---

## 🔬 Key Quantitative Highlights

| Metric | Verified Value | Source Artifact |
| :--- | :--- | :--- |
| **Literature Gap Screen** | `402` works · `Virgin Gap = 0` · max Jaccard `0.333` | [`data/novelty_report.md`](data/novelty_report.md) |
| **Thermodynamic Closure (`cc` / `buck`)** | `cc <= 5.91e-13` · `buck_adj <= 5.08e-13` · `CV-Core 6.17e-14` | [`data/phase3_benchmark_validation.md`](data/phase3_benchmark_validation.md) |
| **Grid Convergence (`N = 50..400`)** | $p_{obs,fine} = 2.000$ · $\mathrm{GCI}_{fine} \le 9.55\times 10^{-6}\%$ | [`data/phase3_benchmark_validation.md`](data/phase3_benchmark_validation.md) |
| **OA Validation (`BM5_OA`: Liu et al. 2019)** | Table 3 Test 8: `1.23 °C` (`6.89%`) $T_{sup}$ · `1.30%` $\dot{Q}_{cool}$ | [`data/benchmarks_verified.json`](data/benchmarks_verified.json) |
| **Wang et al. (2019) Ceteris-Paribus Ablation** | `2-term`: `1.50 mm` bound → `3-term`: `1.75–8.00 mm` (`-26.8%` to `-96.6%` $\Delta P$) | [`data/phase3_benchmark_validation.md`](data/phase3_benchmark_validation.md) |
| **6-Regime KKT Solver (`9×9` Map)** | `0/81` SLSQP fallbacks · `LICQ/SOSC` verified · cond. $\mathrm{Be}_{th}^*=0.50$ | [`data/phase3_kkt_vs_bvp.md`](data/phase3_kkt_vs_bvp.md) |
| **Exact $\varepsilon$-Constraint Pareto Front** | `17` pts · `100%` dominates Sobol (`+37.68%` HV) · Knee `idx=13` ($\varepsilon_{dp}=0.9804$) | [`data/phase3_pareto_front.csv`](data/phase3_pareto_front.csv) |
| **Packaged 4E vs. Reference VC Chiller** | $\mathrm{COP}_{e,\mathrm{core}}=161.3$ · $\mathrm{COP}_{e,\mathrm{sys}}=38.2$ · $\mathrm{UCC}_{pkg}=0.4333$ vs. $0.0657$ | [`data/phase3_4e_sensitivity_report.md`](data/phase3_4e_sensitivity_report.md) |
| **Converged Sobol (`N_base = 512`, `4,096` runs)** | $\mathrm{RH}_{in}\to N_s\,(0.700)$ · $H\to\mathrm{Be}_{th}\,(0.645)$ · $u_f\to\mathrm{UCC}\,(0.363)$ · $\rho_s=1.0000$ | [`data/phase3_4e_sensitivity_report.md`](data/phase3_4e_sensitivity_report.md) |

---

## 📈 Visual Highlights

| Two-Term vs. Coupled 3-Term EGM Ablation | Constrained $\varepsilon$-Constraint Pareto Front |
| :---: | :---: |
| ![Wang 2019 Ablation](figures/fig2_wang2019_vs_coupled_egm.png) | ![Pareto Front](figures/fig4_pareto_2obj_epsdp_Ns.png) |
| **Tier-2 4E Pillars Across Pareto Designs** | **Converged Global Sobol Sensitivity (`N_base = 512`)** |
| ![4E Pillars](figures/fig5_4e_pareto_pillars.png) | ![Sobol Sensitivity](figures/fig6_sobol_sensitivity_4e.png) |

---

## 🧭 Project Roadmap & Status

| Phase | Milestone | Status |
| :---: | :--- | :---: |
| **0–1** | Literature discovery (`20` seeds, `402` snowballed works), gap check & topic lock | ✅ Completed & Locked |
| **2 (`v2.1`)** | Closed governing ODEs (`27` DOIs), linearization audit, 6-regime KKT & conditional $\mathrm{Be}_{th}^*=0.50$ | ✅ Audited |
| **3** | Nonlinear FVM BVP solver (`src/iec_egm/`), Pareto, 4E, Sobol & 6 Q1 vector figures | ✅ Completed |
| **3.5–3.8** | Independent audit resolving 14 review items (`CV-Core/Sys`, Anderson, `GCI`, OA `BM5_OA`, `N_base=512`) | ✅ Verified (`11/11 pytest`) |
| **4–5** | Bilingual Q1 *Energy* manuscript (`main_en.pdf`, `main_fa.pdf`, EN/FA MD) & automated audit | ✅ Completed (`11/11 PASS`) |

---

## 🗂 Repository Structure

```text
iec-egm-paper/
├── manuscript/              # Final bilingual papers & bibliography
│   ├── main_en.{tex,pdf}    # Elsevier Energy 2-column LaTeX source & compiled PDF
│   ├── main_fa.{tex,pdf}    # Persian XePersian (Vazirmatn) LaTeX source & compiled PDF
│   ├── manuscript_{en,fa}.md# Readable English & Persian Markdown mirrors
│   ├── highlights_en.tex    # 5 Elsevier Highlights (<= 85 rendered chars each)
│   └── references.bib       # Auto-generated DOI-verified BibTeX (33 entries)
├── src/iec_egm/             # Core Python package (properties, hydrodynamics, BVP, KKT, 4E)
├── config/                  # Central parameter config (phase3_params.json)
├── scripts/                 # Reproducible pipeline (01_..06_ stdlib, 07_..09_ Phase 3, 10_..11_ Phase 4-5)
├── tests/                   # Verification suite (pytest: 11/11 PASSED)
├── data/                    # Verified JSON/CSV outputs, audit reports & BibTeX manifest
├── figures/                 # Vector PDF + 300 DPI PNG Q1 figures (fig1–fig6)
├── archive/                 # Superseded phase handoffs & planning snapshots
├── PHASE1_TOPIC_LOCK.md     # Locked bilingual title & novelty statement
├── PHASE2_MATHEMATICAL_MODEL.md  # Full 1D conservation, EGM & two-CV exergy specification
├── PHASE2_KKT_DERIVATION.md # Audited v2.1 analytical KKT & Theorem 1 derivation
├── DECISIONS.md · GLOSSARY.md · HANDOFF.md · SESSION_LOG.md · AGENTS.md
```

---

## ⚙️ Reproduction Guide

```bash
# Phases 1–2 (Python 3 stdlib only; requires OPENALEX_API_KEY for API scripts)
export OPENALEX_API_KEY="YOUR_API_KEY"
python3 scripts/05_psychrometric_linearization_audit.py
python3 scripts/06_phase2_closure_and_kkt_spotcheck.py

# Phase 3 (Nonlinear BVP, validation, KKT vs BVP, Pareto, 4E & Sobol)
pip install numpy scipy matplotlib pytest
pytest -v tests/test_phase3_verification.py
python3 scripts/07_validate_benchmarks.py
python3 scripts/08_pareto_and_kkt_comparison.py
python3 scripts/09_4e_and_sensitivity.py

# Phases 4–5 (Verified BibTeX, EN/FA PDF compilation & cross-version consistency audit)
python3 scripts/10_build_verified_bib.py
(cd manuscript && pdflatex main_en.tex && bibtex main_en && pdflatex main_en.tex && pdflatex main_en.tex)
(cd manuscript && xelatex main_fa.tex && bibtex main_fa && xelatex main_fa.tex && xelatex main_fa.tex)
python3 scripts/11_audit_manuscript_consistency.py
```

---

## 🛡️ Scientific Transparency & Scope Notes

- **Experimental Validation Scope:** Open-access experimental benchmarking uses 18 printed test points from **Liu et al. (2019)** ([`10.1016/j.enbuild.2019.05.038`](https://doi.org/10.1016/j.enbuild.2019.05.038), `BM5_OA`) with explicit corrugated-plate / falling-film mismatch disclosure. Paywalled benchmarks `BM1–BM4` remain honestly flagged as `PENDING_PDF_TABLE` (diagnostic closure only; never claimed as experimentally validated).
- **Conditional Bejan Theorem:** $\mathrm{Be}_{th}^* = 0.50$ is proven strictly as a **conditional Level-2 asymptotic theorem** under five explicit premises; nonlinear BVP optima physically shift to $\mathrm{Be}_{th}^* \in [0.501, 0.879]$.
- **Economic Baselines:** Tier-2 cost parameters are scenario-based (`ASSUMED_BASELINE_SENSITIVITY_SWEPT`, normalized to `2024 USD` via `CEPCI`) and kept strictly decoupled from the pure thermo-hydraulic optimization core.
- **Public-Repo Hygiene:** Third-party copyrighted/preview PDFs are **never** committed to this public repository.

---

<div align="center">
<sub>Maintained by <a href="https://github.com/Zahed316">Zahed316</a> · Ready for author metadata insertion and submission to <em>Energy</em> (Elsevier)</sub>
</div>
