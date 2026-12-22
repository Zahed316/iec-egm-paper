# Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: Analytical KKT Conditions and Multi-Objective 4E Assessment

**Target Journal:** *Energy* (Elsevier) — Markdown Mirror of [`manuscript/main_en.tex`](main_en.tex) (`main_en.pdf`)  
**Author / Affiliation:** Author Name — Department of Mechanical Engineering *(placeholder prior to submission)*

---

## Highlights

- Coupled thermal, diffusive, and frictional EGM for counter-flow M-cycle IECs.
- Closed-form KKT and 6 active-set regimes solved directly with 0/81 fallbacks.
- Conditional asymptotic $\mathrm{Be}_{th}^*=0.50$ proven under 5 explicit premises.
- Exact $\varepsilon$-constraint Pareto yields +37.68% hypervolume over Sobol.
- Two-tier 4E and $N_{base}=512$ Sobol compare packaged IEC vs. VC chiller.

---

## Abstract

Counter-flow regenerative Maisotsenko-cycle (M-cycle) dew-point indirect evaporative coolers (IECs) achieve sub-wet-bulb sensible cooling without vapor-compression refrigerants, yet second-law designs that omit frictional irreversibility or rely on unconstrained packaging can collapse toward unrealistically narrow channels with excessive fan power. This study formulates a fully closed, coupled three-component entropy generation minimization (EGM) framework combining thermal ($\dot{S}_{gen,\Delta T}$), diffusive ($\dot{S}_{gen,\Delta \omega}$), and local frictional ($\dot{S}_{gen,\Delta P}$) irreversibilities for flat-plate parallel-channel M-cycle IECs packaged at fixed frontal area ($A_f$) and bounded core volume ($V_{core}\le V_{max}$). On the linearized block-triangular model ($\mathrm{Le}_f=1$), Karush–Kuhn–Tucker (KKT) optimality conditions are derived across six mutually exclusive active-set regimes (`0/81` fallbacks) together with a conditional asymptotic theorem yielding $\mathrm{Be}_{th}^*=0.50$ under five explicit premises. A coupled Crank–Nicolson finite-volume boundary-value solver with safeguarded Anderson acceleration achieves machine-level closure (`< 1e-12` in Clausius–Clapeyron mode; $p_{obs,fine}=2.000$, $\mathrm{GCI}_{fine}\le 9.55\times 10^{-6}\%$) and is benchmarked against 18 open-access experimental points from [Liu et al. (2019)](https://doi.org/10.1016/j.enbuild.2019.05.038). Ceteris-paribus ablation against the two-term framework of [Wang et al. (2019)](https://doi.org/10.1016/j.energy.2019.01.099) shows frictional coupling shifts optimal channel gaps from the `1.50 mm` lower bound to interior optima (`1.75–8.00 mm`). Exact $\varepsilon$-constraint Pareto optimization ($\max \varepsilon_{dp}$ vs. $\min N_s$) dominates 100% of a Sobol baseline (`+37.68%` hypervolume), locating a co-located knee/compromise at $\varepsilon_{dp}=0.9804$, $N_s=0.000459$, and $\mathrm{Be}_{th}=0.676$. Tier-2 scenario-based 4E evaluation contrasts bare-core ($\mathrm{COP}_{e,\mathrm{core}}=161.3$) with realistic packaged-unit performance ($\mathrm{COP}_{e,\mathrm{sys}}=38.2$, $\mathrm{UCC}=0.4333\,\mathrm{USD/kWh}$ vs. $\mathrm{UCC}_{vc,\mathrm{tot}}=0.0657\,\mathrm{USD/kWh}$), while converged Sobol indices ($N_{base}=512$, $\rho_s=1.0000$) identify $\mathrm{RH}_{in}$, $H$, and $u_f$ as dominant drivers of $N_s$, $\mathrm{Be}_{th}$, and $\mathrm{UCC}$.

**Keywords:** Dew-point evaporative cooling; Maisotsenko cycle; Entropy generation minimization; Karush–Kuhn–Tucker optimality; Generalized Bejan number; 4E assessment

---

## 1. Introduction

Space cooling accounts for a growing share of building electricity demand worldwide, creating strong pressure to replace refrigerant-intensive vapor-compression (VC) systems with low-carbon sensible cooling alternatives in hot and arid regions ([Sajjad et al., 2021](https://doi.org/10.1016/j.icheatmasstransfer.2021.105140); [Caliskan et al., 2011](https://doi.org/10.1016/j.ijrefrig.2011.02.001)). Regenerative dew-point IECs based on the Maisotsenko cycle (M-cycle) overcome the wet-bulb barrier by diverting a fraction $r$ of the pre-cooled dry-channel stream into an adjacent wet channel in counter-flow, driving supply air temperature toward $T_{dp}$ ([Riangvilaikul & Kumar, 2010](https://doi.org/10.1016/j.enbuild.2009.10.034); [Anisimov et al., 2014](https://doi.org/10.1016/j.energy.2014.08.055)).

A structured OpenAlex/CrossRef literature screen across 402 snowballed works confirms an empty intersection (*Virgin Gap = 0*; max Jaccard title similarity `0.333` against [Yang et al., 2024a](https://doi.org/10.1115/1.4065740)) simultaneously uniting coupled three-component EGM, closed-form KKT optimality, $(\mathrm{Be}_{th}, \phi_m, N_s)$ metrics, and two-tier 4E evaluation. Because full-text PDFs of [Wang et al. (2019)](https://doi.org/10.1016/j.energy.2019.01.099) and paywalled benchmarks were unavailable, comparisons strictly reflect verified metadata, abstracts, and documented two-term parametric structure.

### Table 1. Methodological Differentiation vs. Wang et al. (2019) and Recent Studies

| Criterion | Wang et al. (2019) | Recent 2024–2025 Works | Present Study |
| :--- | :--- | :--- | :--- |
| Entropy components | Thermal + diffusive parametric evaluation | Local/unsteady entropy ([Yang 2024a](https://doi.org/10.1115/1.4065740), [2024b](https://doi.org/10.1016/j.applthermaleng.2024.124443)); NSGA-II ([Li 2025](https://doi.org/10.1016/j.applthermaleng.2024.125292)) | Coupled 3-component: $\dot{S}_{gen,\Delta T}+\dot{S}_{gen,\Delta \omega}+\dot{S}_{gen,\Delta P}$ with local $(T(x),P(x))$ |
| Stack packaging | Fixed dimensional box ($1.2\times 1.2\times 0.32\,\mathrm{m}^3$) | Geometry-specific / metaheuristic | Fixed $A_f$, bounded $V_{core}\le V_{max}$, adaptive $N_{ch}(H)$, $\sigma(H)$ |
| Analytical optimality | Parametric sweep recommendations | Numerical / evolutionary (no closed-form KKT) | Exact 6-regime KKT (`LICQ/SOSC`) + conditional Theorem 1 ($\mathrm{Be}_{th}^*=0.50$) |
| 2nd-law triad | Entropy production number | Local entropy / Pareto trade-offs | $(N_s, \mathrm{Be}_{th}, \phi_m)$ separating friction and diffusion |
| Pareto method | Single-pass parametric curves | NSGA-II | Exact $\varepsilon$-constraint vs. Sobol cloud (`+37.68%` HV) |
| 4E architecture | First/second-law only | Selected thermo-economic/water ([Zare 2025](https://doi.org/10.1016/j.ijft.2025.101292)) | Two-tier: pure physics core + scenario 4E (packaged $\mathrm{COP}_{e,\mathrm{sys}}$, VC chiller) |

---

## 2. Physical Configuration and Mathematical Model

All governing equations (`Eq. 1–30`) follow the locked Phase 2 specification in [`PHASE2_MATHEMATICAL_MODEL.md`](../PHASE2_MATHEMATICAL_MODEL.md) and [`GLOSSARY.md`](../GLOSSARY.md):

- **Compact packaging (`Eq. 1–3`):** Fixed $A_f=W H_{stack}=0.25\,\mathrm{m^2}$, bounded $V_{core}=A_f L \le V_{max}$, $N_{ch}(H)=H_{stack}/[2(H+t_w)]$, $\sigma(H)=H/(H+t_w)$, $D_h=2H$, $u_f=\frac{1}{2}\sigma(H)u_{in}$, $A_s=A_f L/(H+t_w)$.
- **Constant dry-air basis (`Eq. 4–16`):** Constant $\dot{m}_{da}$, constant reference $(c_{p,a},c_{p,v},c_{p,l},h_{fg,0})$ in $(h,s)$, Tsilingiris (2008, [DOI](https://doi.org/10.1016/j.enconman.2007.09.015)) strictly for $(\mu, k, D_{va}, \rho)$, Buck (1981, [DOI](https://doi.org/10.1175/1520-0450%281981%29020%3C1527:NEFCVP%3E2.0.CO;2)) plus exact Clausius–Clapeyron (`cc`) verification mode, Kloppers–Kröger $\mathrm{Le}_f$ ([DOI](https://doi.org/10.1016/j.ijheatmasstransfer.2004.09.004)), Maranzana criterion $M<0.01$ ([DOI](https://doi.org/10.1016/j.ijheatmasstransfer.2004.04.016)), and Crank–Nicolson wet-channel marching (`Eq. 16`) with single post-convergence enthalpy projection. Closure check: $\mathrm{DOF}=0$.
- **Exact Fanning laminar hydrodynamics (`Eq. 17–22`):** Baseline fully developed constants $(f_F\mathrm{Re})_{fd}=24$, $\mathrm{Nu}_{fd}=7.54$ (`baseline_fd`, $K_c=K_{turn}=K_e=0$ pending primary PDF verification of developing/minor constants). Branch pressure drop $\Delta P_{branch,w}\propto (1+r)$ is explicitly separated from frictional hydraulic power $\dot{W}_{hyd,fric}\propto (1+r^2)$.
- **Three-component EGM & Two-CV Exergy (`Eq. 23–30`):** $\dot{S}_{gen,tot}=\dot{S}_{gen,\Delta T}+\dot{S}_{gen,\Delta\omega}+\dot{S}_{gen,\Delta P}$ with $(N_s,\mathrm{Be}_{th},\phi_m)$. Dead state $(T_{in},P_{in},\mathrm{RH}_{in})$ ([Caliskan 2011](https://doi.org/10.1016/j.ijrefrig.2011.02.001); [Farahani 2012](https://doi.org/10.1016/j.energy.2012.01.075); Wepfer et al. 1979 `[No DOI]`) and exact solver $T_{makeup}$. `CV-Core` omits duplicate $+\dot{W}_{hyd}$ (since `ex(T,ω,P)` already embeds pressure exergy); `CV-System` adds fan/motor electrical work $\dot{W}_{elec}$ and optional $(\Delta P_{ext}, \dot{W}_{aux})$.

---

## 3. Analytical KKT Optimality and Conditional Asymptotic Scaling

- **Linearized block-triangular reduction (`Eq. K7, K11b`):** Wet-bulb linearization residual $\le 1.06\times 10^{-9}$ across 4 climates. Overflow-safe `math.expm1` + 3rd-order Taylor at $|1-C^*|<5\times 10^{-4}$ (`< 1e-10`). Closed-form Onsager–Bejan integral (`Eq. K17`) verified against $16\times 64$ Gauss–Legendre quadrature to `1.56e-13`.
- **Six mutually exclusive KKT active-set regimes (Table 2):** Regime I (`{g_Q=0}`, fixed $L$), Regime II (`{g_Q, g_P}`), Regime III (`{g_Q, g_Re}`), Regime IV (`{g_Q, g_P, g_Re}`), Regime V (`{g_Q, g_L}`), Regime VI (`{g_Q, g_L, H=H_min}`). All verified independently with LICQ, SOSC, and explicit `is_slsqp_fallback` telemetry (`0/81` fallbacks).
- **Theorem 1 (Conditional Level-2 Optimal Bejan Number):** Under five explicit premises — (1) fully developed laminar flow ($f_F\mathrm{Re}=24, \mathrm{Nu}_{fd}=7.54$), (2) $t_w\ll H, R''_{cond}\ll h_d^{-1}$, (3) $C^*=1, N\gg 1$, (4) linearized saturation, and (5) inactive $\Delta P_{max}, \mathrm{Re}_{max}, H$ bounds — $\dot{S}_{gen,trans}^*=\mathcal{A}H^2$ and $\dot{S}_{gen,\Delta P}^*=\mathcal{B}H^{-2}$, giving $H^*=(\mathcal{B}/\mathcal{A})^{1/4}$ and $\mathrm{Be}_{th}^*=0.50$. This is *not* a universal law; nonlinear effects lift $\mathrm{Be}_{th}^*$ to `0.501–0.879`.

---

## 4. Numerical Method, Verification, and Open-Access Validation

- **Coupled FVM solver:** `n_cells=120`, `tol=1e-13`, safeguarded Anderson acceleration (`14–15` iterations even at $r=0.15$). All 5 post-projection local residuals `< 1e-10`; `guards_active = False` across every optimum, Pareto point, and Sobol run.
- **Dual closure (`cc` vs. `buck`):** `cc` entropy residuals `<= 5.91e-13` (exergy `<= 1.20e-13`). Raw Buck entropy residuals (`1.31e-3–2.07e-3`, empirical saturation curvature) drop to `<= 5.08e-13` after exact thermodynamic offset adjustment. Two-CV exergy closure: `6.17e-14` (`CV-Core`) and `6.05e-14` (`CV-System`) in `cc` mode.
- **Richardson GCI (Table 3, $N=50, 100, 200, 400$):** Exact second-order $p_{obs,fine}=2.000$ on $T_{sup}, \varepsilon_{dp}, \Delta P_{branch,w}, \dot{S}_{gen,tot}$; $\mathrm{GCI}_{fine}\le 9.55\times 10^{-6}\%$.
- **Open-Access Experimental Validation (`BM5_OA`, [Liu et al., 2019](https://doi.org/10.1016/j.enbuild.2019.05.038), Table 4):**
  - *Table 2 (17 recirculating falling-film tests, $T_{water}=20\text{--}27^\circ\mathrm{C}$):* $T_{sup}$ `MAE = 3.22 °C`, `RMSE = 3.50 °C`, `Mean Bias = -3.22 °C`; $\varepsilon_{wb}$ `MAE = 0.202`; $\dot{Q}_{cool}$ `MAE = 946 W` (`Bias = +940 W`).
  - *Table 3 Test 8 (pump-off thin stagnant film — closest physical match):* $T_{sup}$ `17.8 °C` exp. vs. `16.57 °C` pred. (`1.23 °C` / `6.89%` error); $\varepsilon_{wb}$ `1.14` vs. `1.197` (`4.98%`); $\dot{Q}_{cool}$ `10,829 W` vs. `10,688 W` (`1.30%`); $t_w\in[0.2,1.0]\,\mathrm{mm}$ sensitivity `< 0.0005 °C`.
  - *Paywalled diagnostic benchmarks `BM1–BM4`:* Strictly retained as `PENDING_PDF_TABLE` (not claimed as experimentally validated).

---

## 5. Results and Discussion

- **Axial profiles (Fig. 1):** ![Axial profiles](../figures/fig1_bvp_axial_profiles.png)
- **Table 5. Ceteris-Paribus Ablation vs. Two-Term EGM (Wang et al., 2019):**

| Scenario | $H^*_{\text{2-term}}$ [mm] | $\Delta P_{\text{2-term}}$ [Pa] | $H^*_{\text{3-term}}$ [mm] | $\Delta P_{\text{3-term}}$ [Pa] | $\mathrm{Be}_{th}^*$ | $\phi_m^*$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Fixed $u_f=1.2$ m/s — Hot-Dry | `1.50` | `247.6` | `1.75` | `181.3` | `0.792` | `0.134` |
| Fixed $u_f=1.2$ m/s — Moderate-Dry | `1.50` | `256.0` | `2.50` | `91.1` | `0.744` | `0.147` |
| Fixed $u_f=1.2$ m/s — Humid | `1.50` | `261.5` | `8.00` | `9.0` | `0.929` | `0.275` |
| Fixed $u_f=1.2$ m/s — Cool-Dry | `1.50` | `259.9` | `2.75` | `75.7` | `0.681` | `0.213` |
| Fixed $\dot{Q}_{cool}=1500$ W — Moderate-Dry | `1.50` | `91.9` | `2.25` | `40.9` | `0.828` | `0.135` |

![Wang 2019 ablation](../figures/fig2_wang2019_vs_coupled_egm.png)

- **Table 6. Linearized KKT (`v2.1`) vs. Nonlinear BVP Optima (Exact Constraints, `n_cells=120`):**

| Climate | $\dot{Q}_{req}$ [W] | KKT Regime | $H^*_{KKT}$ [mm] | $H^*_{BVP}$ [mm] | $r^*_{KKT}$ | $r^*_{BVP}$ | $\mathrm{Be}_{th,BVP}^*$ | $\Delta T_{lin}$ [K] | $\dot{S}_{tot}$ Gap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Hot-Dry | `1800` | V | `1.78` | `2.49` | `0.283` | `0.198` | `0.879` | `1.23` | `21.14%` |
| Moderate-Dry | `1500` | V | `2.38` | `2.60` | `0.278` | `0.241` | `0.614` | `0.08` | `5.04%` |
| Humid | `800` | V | `3.31` | `3.31` | `0.184` | `0.216` | `0.501` | `1.41` | `15.04%` |
| Cool-Dry | `1100` | V | `2.56` | `2.67` | `0.344` | `0.335` | `0.579` | `0.13` | `6.34%` |

![KKT regime map](../figures/fig3_kkt_regime_map.png)

- **Constrained $\varepsilon$-Constraint Pareto Front (Fig. 4):** `17` non-dominated points (`guards_active=False`, $\dot{Q}_{cool}\ge 1500\,\mathrm{W}$, $\Delta P_{branch,w}\le 300\,\mathrm{Pa}$, $\mathrm{Re}_{D_h}\le 2300$), dominating `100%` (`6/6`) of the Sobol cloud (`+37.68%` hypervolume: `1.9431e-4` vs. `1.4113e-4`). Co-located Utopia-Distance Compromise & Max-Curvature Knee at `idx=13` ($\varepsilon_{dp}=0.9804$, $\varepsilon_{wb}=1.4485$, $N_s=0.000459$, $\mathrm{Be}_{th}=0.676$, $\phi_m=0.130$, $H=2.14\,\mathrm{mm}$, $L=1.20\,\mathrm{m}$, $r=0.336$, $u_f=0.416\,\mathrm{m/s}$, $\Delta P_{branch,w}=62.3\,\mathrm{Pa}$, $A_s=134.1\,\mathrm{m^2}$). At `idx=16` ($\Delta P=299.1\,\mathrm{Pa}$), $\varepsilon_{dp}=1.0017$ due to local wet-channel pressure depression shifting local $T_{dp}$ by $\sim -0.032\,\mathrm{K}$.

![Pareto front](../figures/fig4_pareto_2obj_epsdp_Ns.png)

---

## 6. Tier-2 Scenario-Based 4E Assessment and Global Sobol Sensitivity

![4E pillars](../figures/fig5_4e_pareto_pillars.png)

- **Table 7. Knee-Point (`idx=13`, $\dot{Q}_{cool}=1504.4\,\mathrm{W}$) 4E Metrics vs. Reference VC Chiller:**

| Scenario | $\dot{W}_{elec}$ [W] | $\mathrm{COP}_e$ [-] | $\eta_{ex}$ [%] | $\Delta\dot{m}_{\mathrm{CO_2}}$ [kg/yr] | $\mathrm{UCC}$ [2024 USD/kWh] |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Bare Core (`0 Pa, 0 W`) | `9.32` | `161.3` | `37.04%` | `442.9` | `0.4293` |
| Packaged Unit (`80 Pa, 15 W`) | `39.39` | `38.2` | `29.66%` | `415.9` | `0.4333` |
| High-Static Ducted (`150 Pa, 25 W`) | `62.58` | `24.0` | `25.71%` | `395.0` | `0.4364` |
| Ref. VC Chiller (`COP_vc=3.0`) | `501.47` | `3.0` | `—` | `0.0 (base)` | `0.0400` (op) / `0.0657` (tot) |

- **Table 8. Water-Stressed Tariff Matrix vs. VC Chiller (`UCC_pkg / UCC_vc,tot`):** `4.01×` (`$1.50/m³`, `$0.25/kWh`) to `8.52×` (`$10.00/m³`, `$0.08/kWh`). Full `3×3` matrix in [`data/phase3_4e_sensitivity_report.md`](../data/phase3_4e_sensitivity_report.md). One-at-a-time $\pm 50\%$ CEPCI/CAPEX sweep shifts `UCC_pkg` across `0.2195 / 0.6472 USD/kWh`.
- **Table 9. Converged Unclamped Sobol $S_{Ti}$ [95% CI] ($N_{base}=512$, `4,096` BVP runs, Spearman $\rho_s=1.0000$):**

| Input | $S_{Ti}(N_s)$ | $S_{Ti}(\mathrm{Be}_{th})$ | $S_{Ti}(\mathrm{UCC})$ |
| :--- | :---: | :---: | :---: |
| `T_in_C` | `0.107 [0.091, 0.126]` | `0.032 [0.025, 0.039]` | `0.047 [0.038, 0.058]` |
| `RH_in` | **`0.700 [0.609, 0.806]`** | `0.175 [0.143, 0.211]` | `0.279 [0.218, 0.352]` |
| `H_mm` | `0.039 [0.030, 0.050]` | **`0.645 [0.545, 0.762]`** | `0.127 [0.095, 0.162]` |
| `L_m` | `0.008 [0.006, 0.009]` | `0.129 [0.104, 0.157]` | `0.194 [0.149, 0.251]` |
| `r` | `0.173 [0.145, 0.206]` | `0.042 [0.033, 0.053]` | `0.075 [0.060, 0.094]` |
| `u_f` | `0.060 [0.047, 0.075]` | `0.057 [0.046, 0.070]` | **`0.363 [0.289, 0.453]`** |

![Sobol sensitivity](../figures/fig6_sobol_sensitivity_4e.png)

---

## 7. Limitations and Conclusions

1. **Limitations:** Single open-access prototype validation (`BM5_OA`, 18 points); `BM1–BM4` and full-text equations of Wang et al. (2019) remain `PENDING_PDF_TABLE` (not claimed as validated); `baseline_fd` hydrodynamics ($K_c=K_{turn}=K_e=0$); 1D flat-plate assumptions; scenario-based Tier-2 costs (`ASSUMED_BASELINE_SENSITIVITY_SWEPT`).
2. **Conclusions:** Frictional EGM prevents boundary collapse (`1.50 mm` → `1.75–8.00 mm`, `-26.8%` to `-96.6%` $\Delta P$ at fixed $u_f$, `-55.5%` at fixed `1500 W`); 6-regime KKT solves with `0/81` fallbacks and conditional $\mathrm{Be}_{th}^*=0.50$; exact $\varepsilon$-constraint Pareto dominates 100% of Sobol (`+37.68%` HV, knee at `idx=13`: $\varepsilon_{dp}=0.9804, N_s=0.000459, \mathrm{Be}_{th}=0.676$); packaged $\mathrm{COP}_{e,\mathrm{sys}}=38.2$ matches Liu et al. (2019) (`20.0–42.8`), while `UCC_pkg = 0.4333` vs. `UCC_vc,tot = 0.0657 USD/kWh` highlights the pure-EGM CAPEX trade-off; converged Sobol identifies `RH_in` (`0.700`), `H` (`0.645`), and `u_f` (`0.363`) as dominant drivers.

**References:** Full verified BibTeX in [`manuscript/references.bib`](references.bib) (`32` DOI-verified + `1` `[No DOI]` historical `Wepfer1979`).
