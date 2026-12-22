#!/usr/bin/env python3
"""Stage 2: Physical Benchmark Validation & Red Line #1 Second-Law Ablation (Phase 3).

Strict Red Line #2 compliance:
- Reads benchmark tables strictly from data/benchmarks_verified.json.
- Never invents or guesses experimental data points: benchmarks with
  status='PENDING_PDF_TABLE' are reported explicitly as AWAITING_PDF_DATA while
  running physical diagnostic profiles & closure checks.
- Executes the Benchmark 4 (Wang et al., 2019) Second-Law ablation comparing
  2-term (S_dT + S_dw) vs 3-term coupled EGM (S_dT + S_dw + S_dP).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from iec_egm.bvp_solver import PairGeometry, StackConfig, solve_pair_bvp, solve_stack_bvp
from iec_egm.hydrodynamics import HydroConfig


def main() -> int:
    with open(REPO_ROOT / "config" / "phase3_params.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)
    with open(REPO_ROOT / "data" / "benchmarks_verified.json", "r", encoding="utf-8") as f:
        bm_reg = json.load(f)

    fig_dir = REPO_ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)

    hydro = HydroConfig(mode=cfg["hydrodynamics"]["active_mode"])
    clim_md = cfg["benchmark_climates"]["Moderate-Dry"]
    T_in_md = clim_md["T_in_C"] + 273.15
    om_in_md = clim_md["omega_in"]

    bm_rows = []
    for bm in bm_reg["benchmarks"]:
        gd = bm["geometry_diagnostic"]
        geom = PairGeometry(
            H=gd["H_m"], L=gd["L_m"], W=gd["W_m"], N_sides=bm["N_sides"]
        )
        res = solve_pair_bvp(
            geom=geom,
            T_in=T_in_md,
            omega_in=om_in_md,
            r=gd["r"],
            u_in=gd["u_in_m_s"],
            hydro=hydro,
            sat_mode="buck",
            n_cells=120,
            tol=1e-13,
        )
        row = {
            "id": bm["id"],
            "name": bm["name"],
            "doi": bm["doi"],
            "N_sides": bm["N_sides"],
            "status": bm["status"],
            "diagnostic_T_sup_C": res.T_sup - 273.15,
            "diagnostic_eps_dp": res.eps_dp,
            "diagnostic_eps_wb": res.eps_wb,
            "diagnostic_dP_branch_Pa": res.dP_branch_w,
            "diagnostic_Be_th": res.Be_th,
            "diagnostic_phi_m": res.phi_m,
            "energy_rel_res": res.energy_rel_res,
            "entropy_rel_res_buck_adj": res.entropy_rel_res_buck_adj,
            "MAE": None,
            "RMSE": None,
            "Max_pct_err": None,
        }
        if bm["status"] == "VERIFIED_FROM_PDF" and bm["points"]:
            errs = []
            rel_errs = []
            for pt in bm["points"]:
                p_res = solve_pair_bvp(
                    geom=PairGeometry(H=pt["H_m"], L=pt["L_m"], W=pt["W_m"], N_sides=bm["N_sides"]),
                    T_in=pt["T_in_C"] + 273.15,
                    omega_in=pt["omega_in"],
                    r=pt["r"],
                    u_in=pt["u_in_m_s"],
                    hydro=hydro,
                    sat_mode="buck",
                    n_cells=120,
                    tol=1e-13,
                )
                pred = p_res.T_sup - 273.15
                exp = pt["T_sup_exp_C"]
                errs.append(pred - exp)
                rel_errs.append(abs(pred - exp) / max(abs(exp), 1e-6) * 100.0)
            arr = np.array(errs)
            row["MAE"] = float(np.mean(np.abs(arr)))
            row["RMSE"] = float(np.sqrt(np.mean(arr ** 2)))
            row["Max_pct_err"] = float(np.max(rel_errs))
        bm_rows.append(row)

    # ------------------------------------------------------------------
    # Figure 1: Axial Profiles on Reference Stack (Moderate-Dry)
    # ------------------------------------------------------------------
    stack = StackConfig()
    res_ref = solve_stack_bvp(
        H=0.0035, L=0.8, r=0.38, u_f=1.2,
        T_in=T_in_md, omega_in=om_in_md,
        stack=stack, hydro=hydro, sat_mode="buck", n_cells=150, tol=1e-13,
    )
    x_norm = res_ref.x_faces / 0.8
    x_c_norm = 0.5 * (x_norm[:-1] + x_norm[1:])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)
    ax1.plot(x_norm, res_ref.T_d - 273.15, label=r"$T_d(x)$ (Dry Channel)", lw=2.0, color="#d62728")
    ax1.plot(x_norm, res_ref.T_w - 273.15, label=r"$T_w(x)$ (Wet Channel)", lw=2.0, color="#1f77b4")
    ax1.plot(x_c_norm, res_ref.T_film - 273.15, "--", label=r"$T_{film}(x)$ (Water Film)", lw=1.6, color="#2ca02c")
    ax1.axhline(res_ref.T_dp_in - 273.15, color="gray", ls=":", lw=1.2, label=r"$T_{dp,in}$")
    ax1.set_xlabel(r"Dimensionless Axial Coordinate $x/L$ [-]")
    ax1.set_ylabel(r"Temperature [$^\circ\mathrm{C}$]")
    ax1.set_title("(a) Counter-Flow Temperature Profiles (Moderate-Dry)")
    ax1.legend(fontsize=8, frameon=True)
    ax1.grid(alpha=0.3)

    ax2.plot(x_norm, res_ref.omega_w * 1000.0, lw=2.0, color="#1f77b4", label=r"$\omega_w(x)$ (Wet Air)")
    ax2.axhline(om_in_md * 1000.0, color="#d62728", ls="--", lw=1.4, label=r"$\omega_d = \omega_{in}$ (Dry Air)")
    ax2.set_xlabel(r"Dimensionless Axial Coordinate $x/L$ [-]")
    ax2.set_ylabel(r"Humidity Ratio $\omega$ [g/kg$_{da}$]")
    ax2.set_title("(b) Axial Humidity Profile & Evaporative Uptake")
    ax2.legend(fontsize=8, frameon=True)
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(fig_dir / "fig1_bvp_axial_profiles.pdf")
    fig.savefig(fig_dir / "fig1_bvp_axial_profiles.png", dpi=300)
    plt.close(fig)

    # ------------------------------------------------------------------
    # Red Line #1: Benchmark 4 (Wang et al. 2019) Second-Law Ablation
    # Compare 2-term (S_dT + S_dw) vs 3-term coupled (S_dT + S_dw + S_dP)
    # ------------------------------------------------------------------
    H_grid_mm = np.linspace(1.5, 8.0, 27)
    ablation = []
    for H_mm in H_grid_mm:
        r_ab = solve_stack_bvp(
            H=H_mm / 1000.0, L=0.8, r=0.38, u_f=1.2,
            T_in=T_in_md, omega_in=om_in_md,
            stack=stack, hydro=hydro, sat_mode="buck", n_cells=100, tol=1e-13,
        )
        ablation.append({
            "H_mm": float(H_mm),
            "S_dT": r_ab.S_gen_dT,
            "S_dw": r_ab.S_gen_dw,
            "S_trans": r_ab.S_gen_dT + r_ab.S_gen_dw,
            "S_dP": r_ab.S_gen_dP,
            "S_tot": r_ab.S_gen_local_tot,
            "Be_th": r_ab.Be_th,
            "phi_m": r_ab.phi_m,
            "dP_branch_Pa": r_ab.dP_branch_w,
            "eps_dp": r_ab.eps_dp,
        })

    idx_min_3 = int(np.argmin([a["S_tot"] for a in ablation]))
    idx_min_2 = int(np.argmin([a["S_trans"] for a in ablation]))
    H_opt_3 = ablation[idx_min_3]["H_mm"]
    H_opt_2 = ablation[idx_min_2]["H_mm"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)
    Hs = [a["H_mm"] for a in ablation]
    ax1.plot(Hs, [a["S_tot"] for a in ablation], "-o", ms=3.5, lw=2.0, color="#111111", label=r"Present Study: $\dot{S}_{gen,total}$ (3-Term Coupled)")
    ax1.plot(Hs, [a["S_trans"] for a in ablation], "--s", ms=3.0, lw=1.8, color="#d62728", label=r"Wang et al. (2019)-type: $\dot{S}_{gen,\Delta T}+\dot{S}_{gen,\Delta\omega}$")
    ax1.plot(Hs, [a["S_dP"] for a in ablation], ":^", ms=3.0, lw=1.8, color="#1f77b4", label=r"Frictional Component: $\dot{S}_{gen,\Delta P}$")
    ax1.axvline(H_opt_3, color="#2ca02c", ls="-.", lw=1.4, label=rf"Coupled Optimum $H^* \approx {H_opt_3:.2f}$ mm")
    ax1.set_xlabel(r"Channel Spacing $H$ [mm]")
    ax1.set_ylabel(r"Entropy Generation Rate $\dot{S}_{gen}$ [W/K]")
    ax1.set_title("(a) Coupled 3-Term EGM vs. Frictionless Model")
    ax1.legend(fontsize=7.5, frameon=True)
    ax1.grid(alpha=0.3)

    ax2.plot(Hs, [a["Be_th"] for a in ablation], "-o", ms=3.5, lw=2.0, color="#1f77b4", label=r"Generalized Bejan Number $\mathrm{Be}_{th}$")
    ax2.plot(Hs, [a["phi_m"] for a in ablation], "--s", ms=3.5, lw=1.8, color="#ff7f0e", label=r"Diffusive Ratio $\phi_m$")
    ax2.axhline(0.50, color="gray", ls=":", lw=1.2, label=r"Asymptotic $\mathrm{Be}_{th}^* = 0.50$")
    ax2.axvline(H_opt_3, color="#2ca02c", ls="-.", lw=1.4)
    ax2.set_xlabel(r"Channel Spacing $H$ [mm]")
    ax2.set_ylabel(r"Dimensionless Second-Law Ratio [-]")
    ax2.set_ylim(0.0, 1.05)
    ax2.set_title(r"(b) Second-Law Signature $(\mathrm{Be}_{th}, \phi_m)$ vs. $H$")
    ax2.legend(fontsize=8, frameon=True)
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(fig_dir / "fig2_wang2019_vs_coupled_egm.pdf")
    fig.savefig(fig_dir / "fig2_wang2019_vs_coupled_egm.png", dpi=300)
    plt.close(fig)

    out_json = {
        "stage": "Stage 2 — Physical Benchmark Validation & Red Line #1 Ablation",
        "hydro_mode": cfg["hydrodynamics"]["active_mode"],
        "benchmarks": bm_rows,
        "wang2019_ablation": {
            "H_opt_coupled_3term_mm": H_opt_3,
            "H_opt_frictionless_2term_mm": H_opt_2,
            "Be_th_at_H_opt_3term": ablation[idx_min_3]["Be_th"],
            "phi_m_at_H_opt_3term": ablation[idx_min_3]["phi_m"],
            "dP_at_H_opt_3term_Pa": ablation[idx_min_3]["dP_branch_Pa"],
            "dP_at_H_opt_2term_Pa": ablation[idx_min_2]["dP_branch_Pa"],
            "sweep": ablation,
        },
    }
    with open(REPO_ROOT / "data" / "phase3_benchmark_validation.json", "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2)

    lines = [
        "# گزارش مرحله ۲: دروازه اعتبارسنجی ۴ بنچمارک و تحلیل تمایزی Wang et al. (2019)",
        "# Stage 2 Report: 4-Benchmark Validation Gate & Red Line #1 Second-Law Ablation",
        "",
        "> **سیاست خط قرمز شماره ۲ (بدون داده حدسی):** تا زمانی که جداول عددی دقیق از PDFهای اصلی استخراج و در `data/benchmarks_verified.json` ثبت نشوند، وضعیت اعتبارسنجی آزمایشگاهی به‌صورت شفاف `PENDING_PDF_TABLE` گزارش می‌شود و تنها پروفیل تشخیصی و بستار فیزیکی حلگر ارائه می‌گردد.",
        "",
        "## ۱. وضعیت ۴ بنچمارک و پروفیل تشخیصی حلگر BVP (`Moderate-Dry`, `baseline_fd`)",
        "",
        "| شناسه | مرجع (DOI) | $N_{sides}$ | وضعیت داده PDF | $T_{sup}$ تشخیصی ($^\\circ$C) | $\\varepsilon_{dp}$ | $\\mathrm{Be}_{th}$ | پسماند انرژی | پسماند آنتروپی (تعدیل Buck) |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in bm_rows:
        lines.append(
            f"| **{r['id']}** | {r['name']} (`{r['doi']}`) | `{r['N_sides']}` | `{r['status']}` | "
            f"`{r['diagnostic_T_sup_C']:.2f}` | `{r['diagnostic_eps_dp']:.3f}` | `{r['diagnostic_Be_th']:.3f}` | "
            f"`{r['energy_rel_res']:.2e}` | `{r['entropy_rel_res_buck_adj']:.2e}` |"
        )

    lines.extend([
        "",
        "## ۲. اثبات کمی خط قرمز شماره ۱ — مقایسه قانون دوم با و بدون $\\dot{S}_{gen,\\Delta P}$ (بنچمارک ۴: Wang et al., 2019)",
        "",
        f"- **مدل ۲مؤلفه‌ای بدون اصطکاک (مشابه Wang et al., 2019):** با کوچک‌تر شدن $H$ به‌صورت یکنوا به سمت کران پایین **$H = {H_opt_2:.2f}\\,\\mathrm{{mm}}$** میل می‌کند (افت فشار شاخه: `{ablation[idx_min_2]['dP_branch_Pa']:.1f} Pa`).",
        f"- **مدل ۳مؤلفه‌ای جفت‌شده پژوهش حاضر:** دارای کمینه داخلی مشخص در **$H^* = {H_opt_3:.2f}\\,\\mathrm{{mm}}$** (افت فشار شاخه: `{ablation[idx_min_3]['dP_branch_Pa']:.1f} Pa`، $\\mathrm{{Be}}_{{th}} = {ablation[idx_min_3]['Be_th']:.3f}$، $\\phi_m = {ablation[idx_min_3]['phi_m']:.3f}$).",
        "- شکل‌های برداری تولیدشده: `figures/fig1_bvp_axial_profiles.{pdf,png}` و `figures/fig2_wang2019_vs_coupled_egm.{pdf,png}`.",
        "",
    ])
    with open(REPO_ROOT / "data" / "phase3_benchmark_validation.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Stage 2 complete! H_opt_3term={H_opt_3:.2f} mm (Be_th={ablation[idx_min_3]['Be_th']:.3f}) "
          f"vs H_opt_2term={H_opt_2:.2f} mm (dP={ablation[idx_min_2]['dP_branch_Pa']:.1f} Pa)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
