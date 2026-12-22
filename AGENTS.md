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
1. **Explicit Differentiation from Wang et al. (2019, *Energy*, `10.1016/j.energy.2019.01.099`):** Every modeling and discussion section must highlight the substantive Q1-level leap (frictional entropy term $\dot{S}_{gen,\Delta P}$, closed-form KKT optimality, $(\mathrm{Be}_{th}, \phi_m)$, and 4E assessment).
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

## 5. Mathematical, Thermodynamic & Verification Guardrails (Phase 2–3)
- **Well-Posed KKT Packaging, Fanning Scaling & 6 Regimes (`v2.1`):** Formulate KKT on fixed frontal area $A_f = W H_{stack}$ and core volume $V_{core} = A_f L \le V_{max}$ with adaptive $N_{ch}(H) = H_{stack}/[2(H+t_w)]$ and $u_{in} = 2u_f(H+t_w)/H$. Use exact Fanning laminar scaling ($\Delta P_d = 12\mu L u_{in}/H^2$, never mixing Darcy $1/2$ with $f_F\mathrm{Re}=24$), separate branch pressure drop $\Delta P_{branch,w} \propto (1+r)$ from hydraulic power $\dot{W}_{hyd,fric} \propto (1+r^2)$ (never turbulent $1+r^3$), verify asymptotic $H^* = (\mathcal{B}/\mathcal{A})^{1/4}$ and $\mathrm{Be}_{th}^* = 0.50$, and solve all 6 active-set KKT regimes directly with `LICQ`/`SOSC` checks and $O(1)$ variable/constraint scaling.
- **Conservative BVP Stability & Paired `cc`/`buck` Closure:** Write all 1D conservation/entropy ODEs on constant $\dot{m}_{da}$ with constant $(c_{p,a}, c_{p,v}, c_{p,l}, h_{fg,0})$ in $(h, s)$ and Tsilingiris (2008) strictly for $(\mu, k, D_{va}, \rho)$. In iterative FVM solvers, update wet-channel $T_w$ via unconditionally stable Crank–Nicolson `Eq. (16)` during iteration (never explicit enthalpy subtraction, which amplifies residuals by $h_{fg,0}/c_{p,a}\approx 2500$) and apply a single exact conservative wet-enthalpy projection upon convergence (`< 1e-13`). Always guard `0/0` in Kloppers–Kröger $\mathrm{Le}_f$ (`log1p` + 3rd-order Taylor at $|x|<10^{-6}$), enforce $P\ge 5000\,\mathrm{Pa}, \omega\ge 10^{-7}$ during optimizer probes, and verify paired `sat_mode="cc"` (`< 1e-12`) vs. `sat_mode="buck"` (offset-adjusted `< 1e-11`) closure.
- **Analytical KKT, 2-Obj Pareto & Tier-2 4E Rigor:** Handle $C^*=1$ with overflow-safe `math.expm1` ($C^*\gtrless 1$) + 3rd-order Taylor at $|1-C^*|<5\times 10^{-4}$ (`< 1e-10`), map single-pair BVP to full stack via `solve_stack_bvp` ($N_{sides}=2$), and keep the nonlinear Pareto front strictly 2-objective ($\max\varepsilon_{dp}$ vs. $\min N_s$ under fixed $\dot{Q}_{req}, \Delta P_{max}, \mathrm{Re}_{D_h}\le 2300$). In Tier-2 4E, set the exergy dead state to ambient inlet air $(T_{in}, P_{in}, \mathrm{RH}_{in})$ (Çalışkan 2011; Farmahini Farahani 2012), normalize costs via `CEPCI`, and enforce strict `PENDING_PDF_TABLE` / `baseline_fd` gates (never guess experimental benchmark points or PDF-only constants).
