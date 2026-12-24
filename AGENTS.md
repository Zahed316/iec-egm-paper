---
description: Project-wide rules, professor red lines, locked Phase 1 scope, API/script standards, and compact SESSION_LOG policy for iec-egm-paper.
---

# Project Rules (`iec-egm-paper`)

## 1. Locked Project Identity & Scope (Phase 1)
- **Official Title (EN):** *Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment*
- **Official Title (FA):** کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E
- **Locked Topology & Geometry:** Counter-Flow Regenerative M-Cycle Dew-Point IEC with laminar flat-plate parallel channels; design variables $(H, L, r, u_{in})$.
- **Locked Optimization & Metrics:** Analytical KKT conditions on the linearized model + nonlinear 1D BVP Pareto front; three-component EGM ($\dot{S}_{gen,\Delta T} + \dot{S}_{gen,\Delta \omega} + \dot{S}_{gen,\Delta P}$); generalized thermo-hydraulic Bejan number ($\mathrm{Be}_{th}$), diffusive ratio ($\phi_m$), and $N_s$.
- **Two-Tier 4E Architecture:** Keep core KKT/Pareto optimization purely thermo-hydraulic (no arbitrary economic weights inside governing physics); evaluate Pareto-optimal points post-optimality across Energy, Exergy, Environmental ($\mathrm{CO_2}$ mitigation), and Economic (UCC) indicators.
- **Out of Scope:** 3D heavy CFD (Fluent/OpenFOAM), experimental rig fabrication, black-box ML surrogates, indoor thermal comfort (PMV/IAQ).
- **Source of Truth & Archival Policy:** Always check `PHASE1_TOPIC_LOCK.md`, `PHASE2_MATHEMATICAL_MODEL.md`, `PHASE2_KKT_DERIVATION.md`, `DECISIONS.md`, and `GLOSSARY.md` before introducing new terminology, symbols, or assumptions. Move superseded point-in-time planning or handoff files (`HANDOFF.md`, `PHASE*_PLAN.md`) into `archive/` once a phase is completed.

## 2. Professor's Four Non-Negotiable Red Lines
1. **Evidence-based differentiation from Wang et al. (2019, *Energy*, `10.1016/j.energy.2019.01.099`):** Compare local frictional entropy, analytical KKT, $(\mathrm{Be}_{th}, \phi_m)$, and downstream 4E with verified sources. The preview reports pressure loss in an entropy indicator. Mark details that require the full paper as unresolved. [Source status](docs/submission_source_review.md)
2. **100% DOI Traceability of Equations:** In Phase 2 onward, never introduce an empirical correlation, transport coefficient, thermophysical property, or 4E parameter without citing its exact source and valid DOI link.
3. **Strict Mathematical & Physical Closure:** Explicitly verify equality of independent equations and unknowns, two-point boundary conditions ($x=0$, $x=L$ with split ratio $r$), and mass/energy conservation residuals in Python solvers.
4. **4E Categorized Indicators & Python Sensitivity Analysis:** Structure outputs so univariate and multivariate sensitivity analyses over $(T_{in}, \mathrm{RH}_{in}, H, L, r, u_{in})$ run cleanly across all four 4E pillars.

## 3. Data Collection, API & Coding Standards
- **Data, Reference & Phase 2 Spot-Check Scripts (`scripts/01_*.py`–`06_*.py`):** Use Python 3 standard library only (`os`, `sys`, `json`, `re`, `math`, `urllib.*`); no third-party dependencies.
- **OpenAlex / CrossRef Queries & Citation Integrity:**
  - Authenticate exclusively via `OPENALEX_API_KEY` env var (never print or hardcode the key; never use deprecated `mailto`).
  - Always use `filter=title_and_abstract.search:...` with explicit Boolean parentheses around `OR` groups (avoid unfiltered `search=` which pulls off-domain high-citation papers).
  - Always URL-encode DOIs with `urllib.parse.quote(doi, safe="")` in API queries and percent-encode `()<>` (`%28 %29 %3C %3E`) inside Markdown `https://doi.org/...` links, with an `OpenAlex → CrossRef API` fallback.
  - Never write author names, publication years, or titles from memory; enforce an automated `expected_author` surname assertion (diacritic-normalized, non-zero exit on mismatch) in reference scripts so HTTP-200 wrong-paper DOIs cannot pass silently. Mark verified non-DOI historical references explicitly as `[No DOI]`.
- **Language & Bilingual Outputs:** Communicate with the user in Persian unless asked otherwise; maintain bilingual (FA + EN) scientific precision for manuscript artifacts.

## 4. `SESSION_LOG.md` Compact Logging Policy
- Keep `SESSION_LOG.md` **lean and decision-centric**; never append raw transcripts, small talk (e.g., greetings), or full data tables already stored in `data/*.md`.
- Record **only**:
  1. Milestone / Phase transitions and dates.
  2. Key user instructions, overrides, and locked decisions.
  3. Pivotal fixes (what failed → what fixed it) and summary quantitative metrics.
  4. Generated artifacts/scripts and Git commit/push checkpoints (link to `data/*` instead of duplicating tables).

## Task-specific review

- **Solver, KKT, Pareto, Sobol, and 4E edits:** Read [numerical review standards](docs/numerical_review.md) and use the [Sobol guide](docs/qualified_sobol.md) for preflight, checkpoints, and archive audits.
- **Manuscript builds, citation changes, PDF and GitHub publication:** Read [manuscript and release review standards](docs/manuscript_review.md). Use repository checks for mechanical requirements and the independent scientific review for publication judgments.
- **Resume:** Read [HANDOFF.md](HANDOFF.md) for the published run and manuscript status. For an in-progress Sobol study, read its run directory and checkpoint state.
