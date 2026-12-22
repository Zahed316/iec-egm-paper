#!/usr/bin/env python3
"""Tier 2: Post-Optimality 4E Assessment, OAT & SciPy-Native Sobol Sensitivity + Q1 Figures.

Implements Red Line #4 and PHASE2_MATHEMATICAL_MODEL.md Section 8:
1. Evaluates every point on the locked 2-objective Pareto front (data/phase3_pareto_front.csv)
   across all 4E pillars: Energy (COP_e, WUR), Exergy (eta_ex), Environmental (dM_CO2_ann),
   and Economic (UCC in 2024 USD via CEPCI).
2. Univariate OAT sensitivity over (T_in, RH_in, H, L, r, u_f) and +/-50% economic/emission
   parameters (tariff_elec, tariff_water, EF_CO2, CEPCI).
3. Multivariate variance-based Sobol sensitivity (First-Order S_i and Total-Order S_Ti)
   implemented natively with scipy.stats.qmc.Sobol (Jansen estimator, zero extra deps).
4. Generates publication-ready vector figures (PDF + PNG 300 DPI) in figures/.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import qmc

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from iec_egm.bvp_solver import StackConfig, solve_stack_bvp
from iec_egm.four_e import FourEConfig, evaluate_four_e
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.properties import omega_from_pv, p_v_sat


def main() -> int:
    with open(REPO_ROOT / "config" / "phase3_params.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)

    fig_dir = REPO_ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    stack = StackConfig()
    hydro = HydroConfig(mode=cfg["hydrodynamics"]["active_mode"])
    e_raw = cfg["tier2_4e_baseline"]
    four_e_cfg = FourEConfig(
        eta_fan=e_raw["eta_fan"],
        eta_motor=e_raw["eta_motor"],
        COP_vc_ref=e_raw["COP_vc_ref"],
        tau_op_hr_yr=e_raw["tau_op_hr_yr"],
        EF_CO2_kg_kWh=e_raw["EF_CO2_kg_kWh"],
        discount_rate_i=e_raw["discount_rate_i"],
        lifetime_n_yr=e_raw["lifetime_n_yr"],
        CEPCI_base_2017=e_raw["CEPCI_base_2017"],
        CEPCI_target_2024=e_raw["CEPCI_target_2024"],
        c_hx_USD_m2_base=e_raw["c_hx_USD_m2_base"],
        c_fan_USD_W_base=e_raw["c_fan_USD_W_base"],
        c_fixed_USD_base=e_raw["c_fixed_USD_base"],
        om_fraction=e_raw["om_fraction"],
        tariff_elec_USD_kWh=e_raw["tariff_elec_USD_kWh"],
        tariff_water_USD_m3=e_raw["tariff_water_USD_m3"],
    )

    md = cfg["benchmark_climates"]["Moderate-Dry"]
    T_in_md = md["T_in_C"] + 273.15
    om_in_md = md["omega_in"]

    # ------------------------------------------------------------------
    # 1. Post-Optimality 4E Evaluation Along the Locked 2-Obj Pareto Front
    # ------------------------------------------------------------------
    pareto_4e_rows = []
    with open(REPO_ROOT / "data" / "phase3_pareto_front.csv", "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            H = float(row["H_mm"]) / 1000.0
            L = float(row["L_m"])
            r = float(row["r"])
            u_f = float(row["u_f"])
            res = solve_stack_bvp(
                H=H, L=L, r=r, u_f=u_f,
                T_in=T_in_md, omega_in=om_in_md,
                stack=stack, hydro=hydro, sat_mode="buck", n_cells=120, tol=1e-13,
            )
            fe = evaluate_four_e(res, stack.A_s(H, L), four_e_cfg)
            fe.update({"H_mm": float(row["H_mm"]), "L_m": L, "r": r, "u_f": u_f, "dP_branch_Pa": res.dP_branch_w})
            pareto_4e_rows.append(fe)

    csv_4e_path = REPO_ROOT / "data" / "phase3_pareto_4e.csv"
    with open(csv_4e_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pareto_4e_rows[0].keys()))
        w.writeheader()
        w.writerows(pareto_4e_rows)

    # Identify knee index from phase3_kkt_vs_bvp.json
    with open(REPO_ROOT / "data" / "phase3_kkt_vs_bvp.json", "r", encoding="utf-8") as f:
        s3 = json.load(f)
    knee_idx = min(s3["pareto_summary"]["knee_index"], len(pareto_4e_rows) - 1)
    knee = pareto_4e_rows[knee_idx]

    # Figure 5: 4E Pillars Along the Pareto Front
    eps_p = [r["eps_dp"] for r in pareto_4e_rows]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7.6), dpi=300)
    axes[0, 0].plot(eps_p, [r["COP_e"] for r in pareto_4e_rows], "-o", color="#1f77b4", lw=1.8)
    axes[0, 0].axvline(knee["eps_dp"], color="#2ca02c", ls="-.", lw=1.2)
    axes[0, 0].set_ylabel(r"Electrical $\mathrm{COP}_e$ [-]")
    axes[0, 0].set_title(r"(a) Energy: Electrical $\mathrm{COP}_e$ vs. $\varepsilon_{dp}$")
    axes[0, 0].grid(alpha=0.3)

    axes[0, 1].plot(eps_p, [r["eta_ex"] * 100.0 for r in pareto_4e_rows], "-s", color="#9467bd", lw=1.8)
    axes[0, 1].axvline(knee["eps_dp"], color="#2ca02c", ls="-.", lw=1.2)
    axes[0, 1].set_ylabel(r"Exergy Efficiency $\eta_{ex}$ [%]")
    axes[0, 1].set_title(r"(b) Exergy: Second-Law Efficiency $\eta_{ex}$ vs. $\varepsilon_{dp}$")
    axes[0, 1].grid(alpha=0.3)

    axes[1, 0].plot(eps_p, [r["dM_CO2_ann_kg_yr"] for r in pareto_4e_rows], "-^", color="#2ca02c", lw=1.8)
    axes[1, 0].axvline(knee["eps_dp"], color="#2ca02c", ls="-.", lw=1.2)
    axes[1, 0].set_xlabel(r"Dew-Point Effectiveness $\varepsilon_{dp}$ [-]")
    axes[1, 0].set_ylabel(r"Annual $\mathrm{CO_2}$ Mitigation [kg/yr]")
    axes[1, 0].set_title(r"(c) Environmental: $\Delta\dot{m}_{\mathrm{CO_2},ann}$ vs. $\varepsilon_{dp}$")
    axes[1, 0].grid(alpha=0.3)

    axes[1, 1].plot(eps_p, [r["UCC_USD_kWh"] for r in pareto_4e_rows], "-d", color="#d62728", lw=1.8)
    axes[1, 1].axvline(knee["eps_dp"], color="#2ca02c", ls="-.", lw=1.2, label="Knee Optimum")
    axes[1, 1].set_xlabel(r"Dew-Point Effectiveness $\varepsilon_{dp}$ [-]")
    axes[1, 1].set_ylabel(r"Unit Cost of Cooling UCC [2024 USD/kWh]")
    axes[1, 1].set_title(r"(d) Economic: CEPCI-Normalized UCC vs. $\varepsilon_{dp}$")
    axes[1, 1].legend(fontsize=8)
    axes[1, 1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(fig_dir / "fig5_4e_pareto_pillars.pdf")
    fig.savefig(fig_dir / "fig5_4e_pareto_pillars.png", dpi=300)
    plt.close(fig)

    # ------------------------------------------------------------------
    # 2. Univariate OAT Sensitivity Over (T_in, RH_in, H, L, r, u_f) + Economic +/-50%
    # ------------------------------------------------------------------
    base_phys = {
        "T_in_C": 35.0,
        "RH_in": 0.3185,
        "H_mm": knee["H_mm"],
        "L_m": knee["L_m"],
        "r": knee["r"],
        "u_f": knee["u_f"],
    }

    def eval_phys_point(p: dict[str, float], fe_c: FourEConfig = four_e_cfg) -> dict[str, float]:
        T_K = p["T_in_C"] + 273.15
        om = omega_from_pv(p["RH_in"] * p_v_sat(T_K, sat_mode="buck"), 101325.0)
        H_m = p["H_mm"] / 1000.0
        res = solve_stack_bvp(
            H=H_m, L=p["L_m"], r=p["r"], u_f=p["u_f"],
            T_in=T_K, omega_in=om,
            stack=stack, hydro=hydro, sat_mode="buck", n_cells=40, tol=1e-9,
        )
        return evaluate_four_e(res, stack.A_s(H_m, p["L_m"]), fe_c)

    base_out = eval_phys_point(base_phys)
    oat_perturb = {
        "T_in_C": (30.0, 40.0),
        "RH_in": (0.20, 0.45),
        "H_mm": (max(1.6, base_phys["H_mm"] * 0.8), base_phys["H_mm"] * 1.2),
        "L_m": (max(0.25, base_phys["L_m"] * 0.8), min(1.2, base_phys["L_m"] * 1.2)),
        "r": (max(0.18, base_phys["r"] * 0.8), min(0.65, base_phys["r"] * 1.2)),
        "u_f": (max(0.3, base_phys["u_f"] * 0.8), base_phys["u_f"] * 1.2),
    }
    oat_results = {}
    for k, (v_lo, v_hi) in oat_perturb.items():
        p_lo = dict(base_phys); p_lo[k] = v_lo
        p_hi = dict(base_phys); p_hi[k] = v_hi
        o_lo = eval_phys_point(p_lo)
        o_hi = eval_phys_point(p_hi)
        oat_results[k] = {
            "lo_val": v_lo,
            "hi_val": v_hi,
            "N_s_lo": o_lo["N_s"], "N_s_hi": o_hi["N_s"],
            "Be_th_lo": o_lo["Be_th"], "Be_th_hi": o_hi["Be_th"],
            "COP_e_lo": o_lo["COP_e"], "COP_e_hi": o_hi["COP_e"],
            "UCC_lo": o_lo["UCC_USD_kWh"], "UCC_hi": o_hi["UCC_USD_kWh"],
            "CO2_lo": o_lo["dM_CO2_ann_kg_yr"], "CO2_hi": o_hi["dM_CO2_ann_kg_yr"],
        }

    # Economic +/-50% sensitivity on UCC & CO2
    econ_oat = {}
    for field in ("tariff_elec_USD_kWh", "tariff_water_USD_m3", "EF_CO2_kg_kWh", "CEPCI_target_2024"):
        base_val = getattr(four_e_cfg, field)
        c_lo = FourEConfig(**{**four_e_cfg.__dict__, field: base_val * 0.5})
        c_hi = FourEConfig(**{**four_e_cfg.__dict__, field: base_val * 1.5})
        o_lo = eval_phys_point(base_phys, c_lo)
        o_hi = eval_phys_point(base_phys, c_hi)
        econ_oat[field] = {
            "UCC_lo": o_lo["UCC_USD_kWh"], "UCC_hi": o_hi["UCC_USD_kWh"],
            "CO2_lo": o_lo["dM_CO2_ann_kg_yr"], "CO2_hi": o_hi["dM_CO2_ann_kg_yr"],
        }

    # ------------------------------------------------------------------
    # 3. SciPy-Native Sobol Variance-Based Global Sensitivity (Jansen Estimator)
    # ------------------------------------------------------------------
    var_names = ["T_in_C", "RH_in", "H_mm", "L_m", "r", "u_f"]
    var_labels = [r"$T_{in}$", r"$\mathrm{RH}_{in}$", r"$H$", r"$L$", r"$r$", r"$u_f$"]
    lo_b = np.array([28.0, 0.15, 2.0, 0.4, 0.22, 0.6])
    hi_b = np.array([42.0, 0.50, 6.0, 1.1, 0.55, 2.0])
    d_dim = len(var_names)
    N_sobol = 16  # Power of 2 -> 16*(6+2) = 128 BVP evaluations (~15-25s)

    sampler = qmc.Sobol(d=2 * d_dim, scramble=True, seed=42)
    U = sampler.random(N_sobol)
    A = lo_b + U[:, :d_dim] * (hi_b - lo_b)
    B = lo_b + U[:, d_dim:] * (hi_b - lo_b)

    def eval_batch(X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        y_ns = np.empty(len(X))
        y_be = np.empty(len(X))
        y_ucc = np.empty(len(X))
        for idx, row in enumerate(X):
            p = {name: float(row[j]) for j, name in enumerate(var_names)}
            o = eval_phys_point(p)
            y_ns[idx] = o["N_s"]
            y_be[idx] = o["Be_th"]
            y_ucc[idx] = o["UCC_USD_kWh"]
        return y_ns, y_be, y_ucc

    fA_ns, fA_be, fA_ucc = eval_batch(A)
    fB_ns, fB_be, fB_ucc = eval_batch(B)

    def compute_sobol(fA: np.ndarray, fB: np.ndarray, fAB_list: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
        var_y = float(np.var(np.concatenate([fA, fB])))
        S1 = np.zeros(d_dim)
        ST = np.zeros(d_dim)
        for i in range(d_dim):
            fAB = fAB_list[i]
            # Saltelli / Jansen estimators
            S1[i] = max(0.0, float(np.mean(fB * (fAB - fA))) / max(var_y, 1e-30))
            ST[i] = max(0.0, 0.5 * float(np.mean((fA - fAB) ** 2)) / max(var_y, 1e-30))
        return S1, ST

    fAB_ns, fAB_be, fAB_ucc = [], [], []
    for i in range(d_dim):
        AB_i = A.copy()
        AB_i[:, i] = B[:, i]
        yn, yb, yu = eval_batch(AB_i)
        fAB_ns.append(yn)
        fAB_be.append(yb)
        fAB_ucc.append(yu)

    S1_ns, ST_ns = compute_sobol(fA_ns, fB_ns, fAB_ns)
    S1_be, ST_be = compute_sobol(fA_be, fB_be, fAB_be)
    S1_ucc, ST_ucc = compute_sobol(fA_ucc, fB_ucc, fAB_ucc)

    # Figure 6: Global Sobol Sensitivity Indices (S_i & S_Ti) for N_s, Be_th, UCC
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 4.0), dpi=300)
    xpos = np.arange(d_dim)
    w_bar = 0.36
    for ax, S1, ST, title in [
        (axes[0], S1_ns, ST_ns, r"(a) Sobol Indices for $N_s$"),
        (axes[1], S1_be, ST_be, r"(b) Sobol Indices for $\mathrm{Be}_{th}$"),
        (axes[2], S1_ucc, ST_ucc, r"(c) Sobol Indices for $\mathrm{UCC}$"),
    ]:
        ax.bar(xpos - w_bar / 2, S1, width=w_bar, label=r"First-Order $S_i$", color="#1f77b4")
        ax.bar(xpos + w_bar / 2, ST, width=w_bar, label=r"Total-Order $S_{Ti}$", color="#ff7f0e")
        ax.set_xticks(xpos)
        ax.set_xticklabels(var_labels, fontsize=9)
        ax.set_ylim(0.0, 1.05)
        ax.set_title(title)
        ax.grid(axis="y", alpha=0.3)
        ax.legend(fontsize=7.5)
    axes[0].set_ylabel("Sobol Sensitivity Index [-]")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig6_sobol_sensitivity_4e.pdf")
    fig.savefig(fig_dir / "fig6_sobol_sensitivity_4e.png", dpi=300)
    plt.close(fig)

    out_json = {
        "stage": "Tier 2 — Post-Optimality 4E Assessment & Global Sobol Sensitivity",
        "region_baseline": e_raw["region"],
        "knee_4e": knee,
        "oat_physical": oat_results,
        "oat_economic_pm50pct": econ_oat,
        "sobol_global": {
            "N_base": N_sobol,
            "total_bvp_evals": N_sobol * (d_dim + 2),
            "variables": var_names,
            "N_s": {"S1": S1_ns.tolist(), "ST": ST_ns.tolist()},
            "Be_th": {"S1": S1_be.tolist(), "ST": ST_be.tolist()},
            "UCC": {"S1": S1_ucc.tolist(), "ST": ST_ucc.tolist()},
        },
    }
    with open(REPO_ROOT / "data" / "phase3_4e_sensitivity.json", "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2)

    lines = [
        "# گزارش لایه ۲: ارزیابی چندهدفه 4E روی جبهه پارتو و تحلیل حساسیت سراسری سوبول",
        "# Tier-2 Report: Post-Optimality 4E Assessment & SciPy-Native Global Sobol Sensitivity",
        "",
        f"- **مبنای اقتصادی/زیست‌محیطی:** `{e_raw['region']}` (`ASSUMED_BASELINE_SENSITIVITY_SWEPT` با جاروب `±50%`؛ همگن‌سازی `CEPCI` به `2024 USD`).",
        "",
        "## ۱. شاخص‌های 4E در نقطه زانویی جبهه پارتو (`Knee Optimum` — `Moderate-Dry`)",
        "",
        "| ستون 4E | شاخص کلیدی | مقدار در نقطه زانویی |",
        "| :--- | :--- | :---: |",
        f"| **Energy** | $\\varepsilon_{{dp}}$ / $\\varepsilon_{{wb}}$ / $\\mathrm{{COP}}_e$ / $\\mathrm{{WUR}}$ | `{knee['eps_dp']:.3f}` / `{knee['eps_wb']:.3f}` / `{knee['COP_e']:.1f}` / `{knee['WUR_kg_kWh']:.2f} kg/kWh` |",
        f"| **Exergy** | $\\eta_{{ex}}$ / $\\mathrm{{Be}}_{{th}}$ / $\\phi_m$ / $N_s$ | `{knee['eta_ex']*100:.2f}%` / `{knee['Be_th']:.3f}` / `{knee['phi_m']:.3f}` / `{knee['N_s']:.4f}` |",
        f"| **Environmental** | کاهش نشر سالانه $\\Delta\\dot{{m}}_{{\\mathrm{{CO_2}},ann}}$ | `{knee['dM_CO2_ann_kg_yr']:.1f} kg CO2/yr` |",
        f"| **Economic** | هزینه واحد سرمایش $\\mathrm{{UCC}}$ (`2024 USD`) | `{knee['UCC_USD_kWh']:.4f} USD/kWh` |",
        "",
        f"## ۲. شاخص‌های حساسیت سراسری سوبول ($S_i$ و $S_{{Ti}}$ روی `{N_sobol * (d_dim + 2)}` اجرای BVP)",
        "",
        "| متغیر | $S_{Ti}(N_s)$ | $S_{Ti}(\\mathrm{Be}_{th})$ | $S_{Ti}(\\mathrm{UCC})$ |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for i, vn in enumerate(var_names):
        lines.append(f"| `{vn}` | `{ST_ns[i]:.3f}` | `{ST_be[i]:.3f}` | `{ST_ucc[i]:.3f}` |")

    lines.extend([
        "",
        "## ۳. حساسیت اقتصادی `±50%` روی $\\mathrm{UCC}$ و $\\mathrm{CO_2}$",
        "",
        "| پارامتر اقتصادی/زیست‌محیطی | $\\mathrm{UCC}(-50\\%)$ | $\\mathrm{UCC}(+50\\%)$ | $\\Delta\\dot{m}_{\\mathrm{CO_2}}(-50\\%)$ | $\\Delta\\dot{m}_{\\mathrm{CO_2}}(+50\\%)$ |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for k, v in econ_oat.items():
        lines.append(f"| `{k}` | `{v['UCC_lo']:.4f}` | `{v['UCC_hi']:.4f}` | `{v['CO2_lo']:.1f}` | `{v['CO2_hi']:.1f}` |")

    lines.extend([
        "",
        "- داده‌های کامل: `data/phase3_pareto_4e.csv` و `data/phase3_4e_sensitivity.json`.",
        "- شکل‌های برداری تراز Q1: `figures/fig5_4e_pareto_pillars.{pdf,png}` و `figures/fig6_sobol_sensitivity_4e.{pdf,png}`.",
        "",
    ])
    with open(REPO_ROOT / "data" / "phase3_4e_sensitivity_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(
        f"Tier 2 4E & Sobol complete! Knee: COP_e={knee['COP_e']:.1f}, eta_ex={knee['eta_ex']*100:.2f}%, "
        f"CO2={knee['dM_CO2_ann_kg_yr']:.1f} kg/yr, UCC={knee['UCC_USD_kWh']:.4f} USD/kWh"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
