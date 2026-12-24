#!/usr/bin/env python3
"""
Script 05: Psychrometric Linearization Audit
Audits the linearization of the Buck (1981) saturation humidity ratio curve
omega_sat(T) ≈ alpha_omega + beta_omega * T, matching PHASE2_PLAN.md v4 §4
and HANDOFF.md §6. Uses Python 3 standard library only.
"""

import math
import json
import os

# Physical constants and parameters
P = 101325.0  # Pa
c_p_a = 1006.0  # J/(kg·K)
c_p_v = 1860.0  # J/(kg·K)
c_p_l = 4186.0  # J/(kg·K)
h_fg_0 = 2501000.0  # J/kg
M_ratio = 0.621945  # M_v / M_a

def p_v_sat(T_C):
    """
    Exact Buck (1981) saturation vapor pressure over liquid water (Pa).
    Cite: Buck, A. L. (1981). New equations for computing vapor pressure and 
    enhancement factor. Journal of Applied Meteorology, 20(12), 1527-1532.
    DOI: 10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2
    """
    return 611.21 * math.exp((18.678 - T_C / 234.5) * (T_C / (257.14 + T_C)))

def omega_sat(T_C):
    """Saturation humidity ratio (kg_v / kg_da)."""
    p_v = p_v_sat(T_C)
    if p_v >= P:
        p_v = P - 1.0  # prevent division by zero or negative
    return M_ratio * p_v / (P - p_v)

def dew_point_C(omega):
    """Exact bisection solver for dew-point temperature (°C)."""
    low = -50.0
    high = 100.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        val = omega_sat(mid) - omega
        if abs(val) < 1e-12 or (high - low) < 1e-12:
            return mid
        if val < 0:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)

def relative_humidity(T_C, omega):
    """Relative humidity (0 to 1+)."""
    p_v = omega * P / (M_ratio + omega)
    p_sat = p_v_sat(T_C)
    return p_v / p_sat

def wet_bulb_C(T_C, omega):
    """
    Exact bisection solver for adiabatic wet-bulb temperature (°C).
    Solves the exact adiabatic saturation energy balance.
    """
    T_dp = dew_point_C(omega)
    low = max(-50.0, T_dp)
    high = T_C
    if low > high:
        high = low + 1.0

    def residual(T_wb):
        om_s_wb = omega_sat(T_wb)
        lhs = c_p_a * T_C + omega * (h_fg_0 + c_p_v * T_C) + (om_s_wb - omega) * c_p_l * T_wb
        rhs = c_p_a * T_wb + om_s_wb * (h_fg_0 + c_p_v * T_wb)
        return lhs - rhs

    f_low = residual(low)
    f_high = residual(high)
    
    if f_low * f_high > 0:
        if abs(f_low) < abs(f_high):
            return low
        else:
            return high

    for _ in range(300):
        mid = 0.5 * (low + high)
        f_mid = residual(mid)
        if abs(f_mid) < 1e-12 or (high - low) < 1e-12:
            return mid
        if f_low * f_mid < 0:
            high = mid
            f_high = f_mid
        else:
            low = mid
            f_low = f_mid
    return 0.5 * (low + high)

def linear_regression(T_vals, omega_vals):
    """Ordinary least-squares (OLS) linear regression on T_C."""
    n = len(T_vals)
    mean_T = sum(T_vals) / n
    mean_om = sum(omega_vals) / n

    num = sum((T_vals[i] - mean_T) * (omega_vals[i] - mean_om) for i in range(n))
    den = sum((T_vals[i] - mean_T) ** 2 for i in range(n))

    beta_C = num / den if den != 0 else 0.0
    alpha_C = mean_om - beta_C * mean_T

    beta_K = beta_C
    alpha_K = alpha_C - 273.15 * beta_C

    ss_res = 0.0
    ss_tot = 0.0
    max_abs_err = 0.0
    max_rel_err_pct = 0.0
    sum_rel_err_pct = 0.0

    for i in range(n):
        om_fit = alpha_C + beta_C * T_vals[i]
        err = abs(omega_vals[i] - om_fit)
        ss_res += err ** 2
        ss_tot += (omega_vals[i] - mean_om) ** 2
        if err > max_abs_err:
            max_abs_err = err
        
        rel_err = (err / max(1e-12, omega_vals[i])) * 100.0
        if rel_err > max_rel_err_pct:
            max_rel_err_pct = rel_err
        sum_rel_err_pct += rel_err

    r2 = 1.0 - (ss_res / ss_tot) if ss_tot != 0 else 0.0
    rmse = math.sqrt(ss_res / n)
    mean_abs_err_pct = sum_rel_err_pct / n

    return {
        "alpha_C": alpha_C,
        "beta_C": beta_C,
        "alpha_K": alpha_K,
        "beta_K": beta_K,
        "R2": r2,
        "RMSE_kg_kg": rmse,
        "RMSE_g_kg": rmse * 1000.0,
        "max_abs_err_kg_kg": max_abs_err,
        "max_abs_err_g_kg": max_abs_err * 1000.0,
        "max_rel_err_pct": max_rel_err_pct,
        "mean_abs_err_pct": mean_abs_err_pct
    }

def evaluate_window(T_min, T_max, num_points=401):
    step = (T_max - T_min) / (num_points - 1)
    T_vals = [T_min + i * step for i in range(num_points)]
    omega_vals = [omega_sat(T) for T in T_vals]
    
    fit = linear_regression(T_vals, omega_vals)
    
    T_mid = 0.5 * (T_min + T_max)
    om_mid_exact = omega_sat(T_mid)
    om_mid_fit = fit["alpha_C"] + fit["beta_C"] * T_mid
    mid_err = abs(om_mid_exact - om_mid_fit)

    om_min_exact = omega_sat(T_min)
    om_min_fit = fit["alpha_C"] + fit["beta_C"] * T_min
    min_err = abs(om_min_exact - om_min_fit)

    om_max_exact = omega_sat(T_max)
    om_max_fit = fit["alpha_C"] + fit["beta_C"] * T_max
    max_err = abs(om_max_exact - om_max_fit)

    fit["midpoint_abs_err_g_kg"] = mid_err * 1000.0
    fit["min_endpoint_abs_err_g_kg"] = min_err * 1000.0
    fit["max_endpoint_abs_err_g_kg"] = max_err * 1000.0
    return fit

def main():
    os.makedirs("data", exist_ok=True)

    print("=== Running Psychrometric Linearization Audit ===")

    fixed_windows = [
        [5.0, 25.0],
        [10.0, 30.0],
        [15.0, 35.0],
        [5.0, 45.0]
    ]

    part_a_results = {}
    for w in fixed_windows:
        key = f"[{w[0]}C, {w[1]}C]"
        print(f"Evaluating fixed window {key}...")
        res = evaluate_window(w[0], w[1])
        part_a_results[key] = res

    climates = [
        {"name": "Hot-Dry", "T_in": 45.0, "omega_in": 0.0069},
        {"name": "Moderate-Dry", "T_in": 35.0, "omega_in": 0.0112},
        {"name": "Humid", "T_in": 34.0, "omega_in": 0.0190},
        {"name": "Cool-Dry", "T_in": 25.0, "omega_in": 0.0069}
    ]

    part_b_results = {}
    for clim in climates:
        name = clim["name"]
        T_in = clim["T_in"]
        omega_in = clim["omega_in"]

        T_dp = dew_point_C(omega_in)
        T_wb = wet_bulb_C(T_in, omega_in)
        RH = relative_humidity(T_in, omega_in)

        T_max_adapt = 0.5 * (T_in + T_wb)
        if T_max_adapt <= T_dp:
            T_max_adapt = T_dp + 5.0
        
        fit_adapt = evaluate_window(T_dp, T_max_adapt)

        T_max_comp = T_wb + 10.0
        exceeds_in = T_max_comp > T_in
        fit_comp = evaluate_window(T_dp, T_max_comp)

        om_s_wb = omega_sat(T_wb)
        lhs = c_p_a * T_in + omega_in * (h_fg_0 + c_p_v * T_in) + (om_s_wb - omega_in) * c_p_l * T_wb
        rhs = c_p_a * T_wb + om_s_wb * (h_fg_0 + c_p_v * T_wb)
        wb_residual = abs(lhs - rhs)

        part_b_results[name] = {
            "T_in_C": T_in,
            "omega_in": omega_in,
            "T_dp_C": T_dp,
            "T_wb_C": T_wb,
            "RH_pct": RH * 100.0,
            "wb_residual": wb_residual,
            "adaptive_window": [T_dp, T_max_adapt],
            "adaptive_fit": fit_adapt,
            "comparison_window": [T_dp, T_max_comp],
            "comparison_fit": fit_comp,
            "comparison_exceeds_Tin": exceeds_in
        }
        print(f"Evaluated climate {name}: T_dp={T_dp:.2f}C, T_wb={T_wb:.2f}C, RH={RH*100:.1f}%, WB Residual={wb_residual:.2e}")

    output_data = {
        "description": "Psychrometric Linearization Audit for Buck (1981) saturation humidity ratio curve omega_sat(T) approx alpha + beta * T",
        "references": {
            "Buck_1981": {
                "title": "New equations for computing vapor pressure and enhancement factor",
                "journal": "Journal of Applied Meteorology",
                "doi": "10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2"
            },
            "Riangvilaikul_Kumar_2010": {
                "title": "An experimental study of a novel dew point evaporative cooler",
                "journal": "Energy and Buildings",
                "volume": "42",
                "issue": "5",
                "pages": "637-644",
                "doi": "10.1016/j.enbuild.2009.10.034"
            }
        },
        "constants": {
            "P_Pa": P,
            "c_p_a": c_p_a,
            "c_p_v": c_p_v,
            "c_p_l": c_p_l,
            "h_fg_0": h_fg_0,
            "M_ratio": M_ratio
        },
        "fixed_windows_audit": part_a_results,
        "benchmark_climates_audit": part_b_results
    }

    json_path = "data/linearization_audit.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
    print(f"Saved JSON audit to {json_path}")

    # Generate Markdown report
    md_lines = [
        "# Psychrometric Linearization Audit Report (Buck 1981)",
        "**Project:** Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers (`iec-egm-paper`)",
        "**References:**",
        "- Buck, A. L. (1981). New equations for computing vapor pressure and enhancement factor. *Journal of Applied Meteorology*, 20(12), 1527-1532. DOI: [10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2](https://doi.org/10.1175/1520-0450%281981%29020%3C1527:NEFCVP%3E2.0.CO;2)",
        "- Riangvilaikul, B., & Kumar, S. (2010). An experimental study of a novel dew point evaporative cooler. *Energy and Buildings*, 42(5), 637–644 (online 2009). DOI: [10.1016/j.enbuild.2009.10.034](https://doi.org/10.1016/j.enbuild.2009.10.034)",
        "",
        "---",
        "",
        "## 1. Executive Summary & Methodology",
        "To enable closed-form analytical KKT derivation and stable 1D BVP numerical integration without non-linear thermodynamic property lookups inside the differential equations, the saturation humidity ratio curve omega_sat(T) is linearized via Ordinary Least-Squares (OLS) regression over defined temperature intervals:",
        "omega_sat(T_C) ≈ alpha_C + beta_C * T_C  (and alpha_K + beta_K * T_K in Kelvin).",
        "Total atmospheric pressure is fixed at P = 101325 Pa. Gibbs-Duhem closure uses constant reference properties (c_p_a = 1006, c_p_v = 1860, c_p_l = 4186 J/(kg·K), h_fg_0 = 2501000 J/kg).",
        "",
        "---",
        "",
        "## 2. Part A — Fixed Temperature Windows Audit",
        "The table below summarizes OLS regression metrics across standard fixed temperature windows.",
        "",
        "| Temperature Window | alpha_C (kg_v/kg_da) | beta_C (kg_v/(kg_da·°C)) | R² | RMSE (g/kg) | Max Abs Err (g/kg) | Max Rel Err (%) | Mean Abs Err (%) |",
        "|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|"
    ]

    for w_name, res in part_a_results.items():
        md_lines.append(f"| {w_name} | {res['alpha_C']:.6f} | {res['beta_C']:,.6f} | {res['R2']:.6f} | {res['RMSE_g_kg']:.4f} | {res['max_abs_err_g_kg']:.4f} | {res['max_rel_err_pct']:.2f}% | {res['mean_abs_err_pct']:.2f}% |")

    md_lines.extend([
        "",
        "---",
        "",
        "## 3. Part B — Adaptive Safe Non-Extrapolating Water-Film Window vs. Comparison Window Across Benchmark Climates",
        "To prevent unphysical property extrapolation during counter-flow channel integration, the adaptive water-film window is defined as [T_dp,in, 0.5(T_in + T_wb,in)], compared against [T_dp,in, T_wb,in + 10°C].",
        "",
        "| Climate | T_in (°C) | omega_in (kg/kg) | T_dp (°C) | T_wb (°C) | RH (%) | Adaptive Window | Adapt R² | Adapt Max Abs Err (g/kg) | Comp Window [T_dp, T_wb+10] | Comp Exceeds T_in? |",
        "|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|"
    ])

    for clim_name, data in part_b_results.items():
        ad_w = data["adaptive_window"]
        ad_fit = data["adaptive_fit"]
        cp_w = data["comparison_window"]
        ex = "YES (Unsafe)" if data["comparison_exceeds_Tin"] else "No"
        md_lines.append(f"| {clim_name} | {data['T_in_C']:.1f} | {data['omega_in']:.4f} | {data['T_dp_C']:.2f} | {data['T_wb_C']:.2f} | {data['RH_pct']:.1f}% | [{ad_w[0]:.1f}, {ad_w[1]:.1f}] | {ad_fit['R2']:.6f} | {ad_fit['max_abs_err_g_kg']:.4f} | [{cp_w[0]:.1f}, {cp_w[1]:.1f}] | {ex} |")

    max_residual = max(row["wb_residual"] for row in part_b_results.values())
    md_lines.extend([
        "",
        "---",
        "",
        "## 4. Key Physical & Mathematical Insights",
        "1. **Climate Dependency of Linearization Coefficients:** The coefficients (alpha_omega, beta_omega) depend strictly on incoming air thermodynamic state (T_in, omega_in) via the adaptive window limits [T_dp,in, 0.5(T_in + T_wb,in)]. However, **they remain completely constant** with respect to design decision variables (H, L, r, u_in) for any given climate, enabling rigorous analytical KKT derivation and shape optimization.",
        "2. **Comparison Window Pitfall:** In high-humidity climates (e.g., Humid climate where T_in = 34°C), the fixed offset comparison window [T_dp, T_wb + 10°C] extends **above** the incoming air temperature T_in, leading to physical contradiction and unwarranted property extrapolation. The adaptive window [T_dp, 0.5(T_in + T_wb)] guarantees absolute thermodynamic safety.",
        f"3. **Wet-bulb closure:** The maximum absolute energy residual after bisection was {max_residual:.3e} J/kg dry air. The iteration stops at either the residual or the temperature interval tolerance."
    ])

    md_path = "data/linearization_audit.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")
    print(f"Saved Markdown report to {md_path}")

if __name__ == "__main__":
    main()
