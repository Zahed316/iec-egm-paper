# Psychrometric Linearization Audit Report (Buck 1981)
**Project:** Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers (`iec-egm-paper`)
**References:**
- Buck, A. L. (1981). New equations for computing vapor pressure and enhancement factor. *Journal of Applied Meteorology*, 20(12), 1527-1532. DOI: [10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2](https://doi.org/10.1175/1520-0450%281981%29020%3C1527:NEFCVP%3E2.0.CO;2)
- Riangvilaikul, B., & Kumar, S. (2010). An experimental study of a novel dew point evaporative cooler. *Energy and Buildings*, 42(5), 637–644 (online 2009). DOI: [10.1016/j.enbuild.2009.10.034](https://doi.org/10.1016/j.enbuild.2009.10.034)

---

## 1. Executive Summary & Methodology
To enable closed-form analytical KKT derivation and stable 1D BVP numerical integration without non-linear thermodynamic property lookups inside the differential equations, the saturation humidity ratio curve omega_sat(T) is linearized via Ordinary Least-Squares (OLS) regression over defined temperature intervals:
omega_sat(T_C) ≈ alpha_C + beta_C * T_C  (and alpha_K + beta_K * T_K in Kelvin).
Total atmospheric pressure is fixed at P = 101325 Pa. Gibbs-Duhem closure uses constant reference properties (c_p_a = 1006, c_p_v = 1860, c_p_l = 4186 J/(kg·K), h_fg_0 = 2501000 J/kg).

---

## 2. Part A — Fixed Temperature Windows Audit
The table below summarizes OLS regression metrics across standard fixed temperature windows.

| Temperature Window | alpha_C (kg_v/kg_da) | beta_C (kg_v/(kg_da·°C)) | R² | RMSE (g/kg) | Max Abs Err (g/kg) | Max Rel Err (%) | Mean Abs Err (%) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| [5.0C, 25.0C] | 0.000553 | 0.000719 | 0.977755 | 0.6279 | 1.5438 | 23.19% | 5.46% |
| [10.0C, 30.0C] | -0.003597 | 0.000960 | 0.978878 | 0.8159 | 2.0044 | 21.37% | 5.11% |
| [15.0C, 35.0C] | -0.010548 | 0.001272 | 0.979742 | 1.0585 | 2.6009 | 19.87% | 4.83% |
| [5.0C, 45.0C] | -0.009697 | 0.001387 | 0.925709 | 4.5468 | 12.3393 | 151.17% | 25.01% |

---

## 3. Part B — Adaptive Safe Non-Extrapolating Water-Film Window vs. Comparison Window Across Benchmark Climates
To prevent unphysical property extrapolation during counter-flow channel integration, the adaptive water-film window is defined as [T_dp,in, 0.5(T_in + T_wb,in)], compared against [T_dp,in, T_wb,in + 10°C].

| Climate | T_in (°C) | omega_in (kg/kg) | T_dp (°C) | T_wb (°C) | RH (%) | Adaptive Window | Adapt R² | Adapt Max Abs Err (g/kg) | Comp Window [T_dp, T_wb+10] | Comp Exceeds T_in? |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Hot-Dry | 45.0 | 0.0069 | 8.53 | 21.86 | 11.6% | [8.5, 33.4] | 0.968135 | 3.3933 | [8.5, 31.9] | No |
| Moderate-Dry | 35.0 | 0.0112 | 15.78 | 21.99 | 31.9% | [15.8, 28.5] | 0.991453 | 0.8614 | [15.8, 32.0] | No |
| Humid | 34.0 | 0.0190 | 24.11 | 26.61 | 56.4% | [24.1, 30.3] | 0.998030 | 0.2557 | [24.1, 36.6] | YES (Unsafe) |
| Cool-Dry | 25.0 | 0.0069 | 8.53 | 15.35 | 35.1% | [8.5, 20.2] | 0.992200 | 0.4779 | [8.5, 25.3] | YES (Unsafe) |

---

## 4. Key Physical & Mathematical Insights
1. **Climate Dependency of Linearization Coefficients:** The coefficients (alpha_omega, beta_omega) depend strictly on incoming air thermodynamic state (T_in, omega_in) via the adaptive window limits [T_dp,in, 0.5(T_in + T_wb,in)]. However, **they remain completely constant** with respect to design decision variables (H, L, r, u_in) for any given climate, enabling rigorous analytical KKT derivation and shape optimization.
2. **Comparison Window Pitfall:** In high-humidity climates (e.g., Humid climate where T_in = 34°C), the fixed offset comparison window [T_dp, T_wb + 10°C] extends **above** the incoming air temperature T_in, leading to physical contradiction and unwarranted property extrapolation. The adaptive window [T_dp, 0.5(T_in + T_wb)] guarantees absolute thermodynamic safety.
3. **Exact Bisection Closure:** Exact adiabatic wet-bulb bisection solvers verified residue convergence below 1.0e-12.
