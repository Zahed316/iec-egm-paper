#!/usr/bin/env python3
"""Stage 2: Physical Benchmark Validation, Grid Convergence & Red Line #1 Second-Law Ablation (Phase 3).

Strict Red Line #2 compliance:
- Reads benchmark tables strictly from data/benchmarks_verified.json.
- Never invents or guesses experimental data points: BM1-BM4 remain PENDING_PDF_TABLE
  while running physical diagnostic profiles & paired CC/Buck closure checks.
- Compares BM5_OA (Liu et al., 2019, DOI: 10.1016/j.enbuild.2019.05.038) directly
  from the open-access PDF across both Table 2 (17 falling-film tests) and Table 3
  (Test 8 transient diagnostic only).
- Executes ceteris-paribus friction-term Second-Law ablation comparing 2-term
  (S_dT + S_dw) vs 3-term coupled EGM (S_dT + S_dw + S_dP) across all 4 climates at
  fixed u_f = 1.2 m/s AND at fixed Q_cool = 1500 W in Moderate-Dry.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from iec_egm.bvp_solver import (
    PairGeometry,
    StackConfig,
    run_grid_convergence_study,
    solve_pair_bvp,
    solve_stack_bvp,
)
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.screening import failures
from iec_egm.properties import omega_from_pv, p_v_sat


def _error_stats(preds: list[float], exps: list[float], scale_floor: float = 1e-6) -> dict[str, float]:
    p = np.asarray(preds, dtype=float)
    e = np.asarray(exps, dtype=float)
    diff = p - e
    rel_pct = np.abs(diff) / np.maximum(np.abs(e), scale_floor) * 100.0
    return {
        "MAE": float(np.mean(np.abs(diff))),
        "RMSE": float(np.sqrt(np.mean(diff ** 2))),
        "mean_bias": float(np.mean(diff)),
        "max_rel_err_pct": float(np.max(rel_pct)),
    }


def _eval_bm5_point(
    pt: dict, geom: PairGeometry, N_ch: float, hydro: HydroConfig, n_cells: int = 120
) -> dict:
    T_in_K = pt["T_in_C"] + 273.15
    if "omega_in" in pt:
        om_in = float(pt["omega_in"])
    else:
        rh = float(pt["RH_in_pct"]) / 100.0
        om_in = omega_from_pv(rh * p_v_sat(T_in_K, sat_mode="buck"), 101325.0)
    if "u_in_m_s" in pt:
        u_in = float(pt["u_in_m_s"])
        r_val = float(pt["r"])
    else:
        u_in = (float(pt["V_primary_m3_h"]) / 3600.0) / (N_ch * geom.H * geom.W)
        r_val = float(pt["V_working_m3_h"]) / float(pt["V_primary_m3_h"])

    res = solve_pair_bvp(
        geom=geom,
        T_in=T_in_K,
        omega_in=om_in,
        r=r_val,
        u_in=u_in,
        hydro=hydro,
        sat_mode="buck",
        n_cells=n_cells,
        tol=1e-13,
        max_iter=800,
        scale_factor=N_ch,
    )
    local = max(map(abs,res.local_residuals.values()), default=float("inf"))
    if (len(res.local_residuals) != 5 or not res.converged or res.guards_active
            or not all(np.isfinite(v) for v in res.local_residuals.values())
            or local >= 1e-8 or not np.isfinite(res.T_sup)
            or not abs(res.energy_rel_res) < 1e-11
            or not abs(res.entropy_rel_res_buck_adj) < 1e-11):
        raise RuntimeError(f"Rejected Liu test {pt['test_no']}: {res.local_residuals}")
    T_sup_pred = res.T_sup - 273.15
    return {
        "max_local_residual": local,
        "converged": res.converged,
        "T_water_C": pt.get("T_water_C"),
        "V_water_L_h": pt.get("V_water_L_h"),
        "test_no": pt.get("test_no"),
        "T_in_C": pt["T_in_C"],
        "RH_in_pct": pt.get("RH_in_pct"),
        "r": r_val,
        "u_in_m_s": u_in,
        "T_sup_pred_C": T_sup_pred,
        "T_sup_exp_C": pt["T_sup_exp_C"],
        "T_sup_err_C": T_sup_pred - pt["T_sup_exp_C"],
        "eps_wb_pred": res.eps_wb,
        "eps_wb_exp": pt.get("eps_wb_exp"),
        "eps_dp_pred": res.eps_dp,
        "eps_dp_exp": pt.get("eps_dp_exp"),
        "Q_cool_pred_W": res.Q_cool,
        "Q_cool_exp_W": pt.get("Q_cool_exp_W"),
        "dP_branch_Pa": res.dP_branch_w,
        "Be_th": res.Be_th,
        "phi_m": res.phi_m,
        "energy_rel_res": res.energy_rel_res,
        "entropy_rel_res_raw": res.entropy_rel_res_raw,
        "entropy_rel_res_buck_adj": res.entropy_rel_res_buck_adj,
        "guards_active": res.guards_active,
    }


def _solve_uf_for_Q(
    H_m: float, L_m: float, r: float, Q_target: float,
    T_in: float, om_in: float, stack: StackConfig, hydro: HydroConfig
) -> float | None:
    """Find a bracket inside the speed bounds. Verify the resulting duty separately."""
    def fq(uf: float) -> float:
        res = solve_stack_bvp(
            H=H_m, L=L_m, r=r, u_f=uf, T_in=T_in, omega_in=om_in,
            stack=stack, hydro=hydro, sat_mode="buck", n_cells=120, tol=1e-13, max_iter=800,
        )
        if not res.converged or res.guards_active:
            return float("nan")
        return res.Q_cool - (Q_target + 1e-5)

    left = .2
    fl = fq(left)
    for right in (.4, .8, 1.6, 3.2, 4.):
        fr = fq(right)
        if np.isfinite(fl) and np.isfinite(fr) and fl*fr <= 0:
            try:
                return float(brentq(fq,left,right,xtol=1e-10))
            except ValueError:
                # A nonfinite intermediate evaluation disqualifies this bracket.
                pass
        left, fl = right, fr
    return None


def _spacing(task):
    name, H_mm, T, omega, stack, hydro, duty, cache = task
    path = cache / f"{name}_{H_mm}.json"
    if path.exists():
        return json.loads(path.read_text())
    H = H_mm / 1000.
    uf = _solve_uf_for_Q(H,.8,.38,duty,T,omega,stack,hydro) if duty else 1.2
    point = dict(H_mm=H_mm, climate=name, mode="fixed_load" if duty else "fixed_speed")
    if uf is None:
        point.update(reasons=["unbracketed"])
    else:
        b = solve_stack_bvp(H=H,L=.8,r=.38,u_f=uf,T_in=T,omega_in=omega,
                            stack=stack,hydro=hydro,sat_mode="buck",n_cells=120,tol=1e-13,max_iter=800)
        reasons = failures((H,.8,.38,uf),b,duty)
        if duty and b.Q_cool > duty + 1e-3:
            reasons.append("excess_duty")
        if reasons:
            point.update(reasons=reasons)
        else:
            point.update(u_f_m_s=uf,Q_cool_W=b.Q_cool,S_dT=b.S_gen_dT,S_dw=b.S_gen_dw,
                         S_trans=b.S_gen_dT+b.S_gen_dw,S_dP=b.S_gen_dP,S_tot=b.S_gen_local_tot,
                         Be_th=b.Be_th,phi_m=b.phi_m,dP_branch_Pa=b.dP_branch_w,eps_dp=b.eps_dp)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(point, allow_nan=False))
    temp.replace(path)
    return point


def _minima(sweep):
    if not sweep:
        raise RuntimeError("No verified point in the spacing sweep")
    return tuple(min(range(len(sweep)),key=lambda i:sweep[i][k]) for k in ("S_tot","S_trans"))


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

    # ------------------------------------------------------------------
    # 1. Benchmark Diagnostic Profiles, Paired CC/Buck Closure, & BM5_OA Validation
    # ------------------------------------------------------------------
    parser = argparse.ArgumentParser()
    parser.add_argument("--liu-only", action="store_true", help="Replay measured points without diagnostic sweeps")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--revision", action="store_true", help="Keep historical outputs intact")
    args = parser.parse_args()
    output = REPO_ROOT / "data"
    if args.revision:
        output /= "validation_run"
        output.mkdir(exist_ok=True)
        fig_dir = output / "figures"
        fig_dir.mkdir(exist_ok=True)
    if args.liu_only:
        bm = next(row for row in bm_reg["benchmarks"] if row["id"]=="BM5_OA")
        gd = bm["geometry_diagnostic"]
        pair = PairGeometry(H=gd["H_m"],L=gd["L_m"],W=gd["W_m"],t_w=gd["t_w_m"],
                            k_w=gd["k_w_W_mK"],N_sides=bm["N_sides"])
        path = REPO_ROOT / "data/liu_replay.csv"
        with path.with_suffix(".tmp").open("w",newline="") as f:
            writer = csv.writer(f,lineterminator="\n")
            writer.writerow(["regime","test_no","converged","guards","max_local","T_error_K","Q_error_W"])
            for index, pt in enumerate([bm["thin_film_pump_off_point"],*bm["points"]]):
                out = _eval_bm5_point(pt,pair,gd["N_ch_total"],hydro,n_cells=120)
                writer.writerow(["steady" if index else "transient",pt["test_no"],out["converged"],
                                 out["guards_active"],out["max_local_residual"],out["T_sup_err_C"],
                                 out["Q_cool_pred_W"]-out["Q_cool_exp_W"]])
        path.with_suffix(".tmp").replace(path)
        return 0
    bm_rows = []
    for bm in bm_reg["benchmarks"]:
        gd = bm["geometry_diagnostic"]
        t_w = gd.get("t_w_m", 1.0e-4)
        k_w = gd.get("k_w_W_mK", 0.2)
        geom = PairGeometry(
            H=gd["H_m"], L=gd["L_m"], W=gd["W_m"],
            t_w=t_w, k_w=k_w, N_sides=bm["N_sides"],
        )
        res_buck = solve_pair_bvp(
            geom=geom, T_in=T_in_md, omega_in=om_in_md,
            r=gd["r"], u_in=gd["u_in_m_s"], hydro=hydro,
            sat_mode="buck", n_cells=120, tol=1e-13, max_iter=800,
        )
        res_cc = solve_pair_bvp(
            geom=geom, T_in=T_in_md, omega_in=om_in_md,
            r=gd["r"], u_in=gd["u_in_m_s"], hydro=hydro,
            sat_mode="cc", n_cells=120, tol=1e-13, max_iter=800,
        )
        row = {
            "id": bm["id"],
            "name": bm["name"],
            "doi": bm["doi"],
            "N_sides": bm["N_sides"],
            "status": bm["status"],
            "diagnostic_T_sup_C": res_buck.T_sup - 273.15,
            "diagnostic_eps_dp": res_buck.eps_dp,
            "diagnostic_eps_wb": res_buck.eps_wb,
            "diagnostic_dP_branch_Pa": res_buck.dP_branch_w,
            "diagnostic_Be_th": res_buck.Be_th,
            "diagnostic_phi_m": res_buck.phi_m,
            "energy_rel_res": res_buck.energy_rel_res,
            "entropy_rel_res_raw": res_buck.entropy_rel_res_raw,
            "entropy_rel_res_buck_adj": res_buck.entropy_rel_res_buck_adj,
            "guards_active": res_buck.guards_active,
            "cc_energy_rel_res": res_cc.energy_rel_res,
            "cc_entropy_rel_res": res_cc.entropy_rel_res,
            "cc_exergy_rel_res": res_cc.exergy_rel_res,
            "MAE": None,
            "RMSE": None,
            "mean_bias": None,
            "Max_pct_err": None,
        }

        if bm["status"] in ("VERIFIED_FROM_PDF", "VERIFIED_FROM_OA_PDF") and bm["points"]:
            N_ch_tot = float(gd.get("N_ch_total", 1.0))
            pts_eval = [_eval_bm5_point(pt, geom, N_ch_tot, hydro, n_cells=120) for pt in bm["points"]]
            stats_T = _error_stats([p["T_sup_pred_C"] for p in pts_eval], [p["T_sup_exp_C"] for p in pts_eval])
            row["MAE"] = stats_T["MAE"]
            row["RMSE"] = stats_T["RMSE"]
            row["mean_bias"] = stats_T["mean_bias"]
            row["Max_pct_err"] = stats_T["max_rel_err_pct"]
            row["table2_falling_film"] = {
                "n_points": len(pts_eval),
                "cold_bias_count": sum(p["T_sup_err_C"] < 0 for p in pts_eval),
                "T_sup_C_stats": stats_T,
                "eps_wb_stats": _error_stats(
                    [p["eps_wb_pred"] for p in pts_eval], [p["eps_wb_exp"] for p in pts_eval]
                ),
                "Q_cool_W_stats": _error_stats(
                    [p["Q_cool_pred_W"] for p in pts_eval], [p["Q_cool_exp_W"] for p in pts_eval]
                ),
                "points": pts_eval,
            }

            if "thin_film_pump_off_point" in bm:
                p_off = bm["thin_film_pump_off_point"]
                ev_off = _eval_bm5_point(p_off, geom, N_ch_tot, hydro, n_cells=120)
                t_w_sens = {}
                for tw_test in (0.0002, 0.0005, 0.0010):
                    g_tw = PairGeometry(
                        H=gd["H_m"], L=gd["L_m"], W=gd["W_m"],
                        t_w=tw_test, k_w=k_w, N_sides=bm["N_sides"],
                    )
                    ev_tw = _eval_bm5_point(p_off, g_tw, N_ch_tot, hydro, n_cells=120)
                    t_w_sens[f"tw_{tw_test*1000:.1f}mm"] = {
                        "T_sup_pred_C": ev_tw["T_sup_pred_C"],
                        "Q_cool_pred_W": ev_tw["Q_cool_pred_W"],
                    }
                row["table3_test8_pump_off"] = {
                    "role": "transient_diagnostic_only",
                    "point": ev_off,
                    "T_sup_C_stats": _error_stats([ev_off["T_sup_pred_C"]], [ev_off["T_sup_exp_C"]]),
                    "eps_wb_stats": _error_stats([ev_off["eps_wb_pred"]], [ev_off["eps_wb_exp"]]),
                    "Q_cool_W_stats": _error_stats([ev_off["Q_cool_pred_W"]], [ev_off["Q_cool_exp_W"]]),
                    "t_w_sensitivity": t_w_sens,
                }
        bm_rows.append(row)

    # ------------------------------------------------------------------
    # 2. Formal Grid Convergence Study (N = 50, 100, 200, 400)
    # ------------------------------------------------------------------
    stack = StackConfig()
    grid_study = run_grid_convergence_study(
        H=0.004, L=0.8, r=0.40, u_f=1.2,
        T_in=T_in_md, omega_in=om_in_md,
        stack=stack, hydro=hydro, sat_mode="buck", tol=1e-13,
    )

    # ------------------------------------------------------------------
    # 3. Figure 1: Axial Profiles on Reference Stack (Moderate-Dry)
    # ------------------------------------------------------------------
    res_ref = solve_stack_bvp(
        H=0.0035, L=0.8, r=0.38, u_f=1.2,
        T_in=T_in_md, omega_in=om_in_md,
        stack=stack, hydro=hydro, sat_mode="buck", n_cells=150, tol=1e-13, max_iter=800,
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
    # 4. Red Line #1: Strictly Ceteris-Paribus friction-term Second-Law Ablation
    #    (a) Fixed u_f = 1.2 m/s across all 4 climates
    #    (b) Fixed Q_cool = 1500.0 W in Moderate-Dry
    # ------------------------------------------------------------------
    H_grid_mm = np.linspace(1.5, 12.0, 85)
    Q_fixed_target = 1500.
    digest = hashlib.sha256(Path(__file__).read_bytes())
    for module in sorted((REPO_ROOT / "src/iec_egm").glob("*.py")):
        digest.update(module.read_bytes())
    digest.update(json.dumps(cfg,sort_keys=True).encode())
    cache = REPO_ROOT / "data/.sobol_cache/spacing" / digest.hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    tasks = [("Moderate-Dry-load",float(h),T_in_md,om_in_md,stack,hydro,Q_fixed_target,cache)
             for h in H_grid_mm]
    for cname, cl in cfg["benchmark_climates"].items():
        tasks.extend((cname,float(h),cl["T_in_C"]+273.15,cl["omega_in"],stack,hydro,0.,cache)
                     for h in H_grid_mm)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        points = list(pool.map(_spacing,tasks))
    rejected = [p for p in points if p.get("reasons")]
    accepted = [p for p in points if not p.get("reasons")]
    ablation_climates = {}
    for cname in cfg["benchmark_climates"]:
        sweep = [p for p in accepted if p["climate"] == cname]
        i3, i2 = _minima(sweep)
        ablation_climates[cname] = {
            "coupled_at_sample_edge": i3 in (0,len(sweep)-1),
            "transport_at_sample_edge": i2 in (0,len(sweep)-1),
            "H_opt_coupled_3term_mm": sweep[i3]["H_mm"],
            "H_opt_frictionless_2term_mm": sweep[i2]["H_mm"],
            "Be_th_at_H_opt_3term": sweep[i3]["Be_th"],
            "phi_m_at_H_opt_3term": sweep[i3]["phi_m"],
            "dP_at_H_opt_3term_Pa": sweep[i3]["dP_branch_Pa"],
            "dP_at_H_opt_2term_Pa": sweep[i2]["dP_branch_Pa"],
            "S_tot_min_3term": sweep[i3]["S_tot"],
            "sweep": sweep,
        }

    # Fixed Q_cool = 1500.0 W sweep in Moderate-Dry
    sweep_fixed_Q = [p for p in accepted if p["mode"] == "fixed_load"]
    iq3, iq2 = _minima(sweep_fixed_Q)
    ablation_fixed_Q = {
        "coupled_at_sample_edge": iq3 in (0,len(sweep_fixed_Q)-1),
        "transport_at_sample_edge": iq2 in (0,len(sweep_fixed_Q)-1),
        "Q_target_W": Q_fixed_target,
        "H_opt_coupled_3term_mm": sweep_fixed_Q[iq3]["H_mm"],
        "H_opt_frictionless_2term_mm": sweep_fixed_Q[iq2]["H_mm"],
        "Be_th_at_H_opt_3term": sweep_fixed_Q[iq3]["Be_th"],
        "phi_m_at_H_opt_3term": sweep_fixed_Q[iq3]["phi_m"],
        "dP_at_H_opt_3term_Pa": sweep_fixed_Q[iq3]["dP_branch_Pa"],
        "dP_at_H_opt_2term_Pa": sweep_fixed_Q[iq2]["dP_branch_Pa"],
        "max_Q_deviation_W": float(max(abs(a["Q_cool_W"] - Q_fixed_target) for a in sweep_fixed_Q)),
        "sweep": sweep_fixed_Q,
    }

    md_ab = ablation_climates["Moderate-Dry"]
    ablation = md_ab["sweep"]
    H_opt_3 = md_ab["H_opt_coupled_3term_mm"]
    H_opt_2 = md_ab["H_opt_frictionless_2term_mm"]

    with (output / "spacing_points.json").open("w") as file:
        json.dump(points,file,allow_nan=False)
    # Figure 2: 2x2 Ceteris-Paribus Ablation (Moderate-Dry + 4 Climates + Fixed-Q + Signature)
    fig, axes = plt.subplots(2, 2, figsize=(11.0, 8.0), dpi=300)
    Hs = [a["H_mm"] for a in ablation]

    axes[0, 0].plot(Hs, [a["S_tot"] for a in ablation], "-o", ms=3.5, lw=2.0, color="#111111", label=r"3-Term Coupled: $\dot{S}_{gen,total}$")
    axes[0, 0].plot(Hs, [a["S_trans"] for a in ablation], "--s", ms=3.0, lw=1.8, color="#d62728", label=r"Transport only: $\dot{S}_{\Delta T}+\dot{S}_{\Delta\omega}$")
    axes[0, 0].plot(Hs, [a["S_dP"] for a in ablation], ":^", ms=3.0, lw=1.8, color="#1f77b4", label=r"Frictional: $\dot{S}_{gen,\Delta P}$")
    axes[0, 0].axvline(H_opt_3, color="#2ca02c", ls="-.", lw=1.4, label=rf"Coupled $H^* = {H_opt_3:.2f}$ mm")
    axes[0, 0].set_xlabel(r"Channel Spacing $H$ [mm]")
    axes[0, 0].set_ylabel(r"Entropy Generation Rate $\dot{S}_{gen}$ [W/K]")
    axes[0, 0].set_title(r"(a) Moderate-Dry Fixed $u_f=1.2$ m/s: 3-Term vs. 2-Term")
    axes[0, 0].legend(fontsize=7.3, frameon=True)
    axes[0, 0].grid(alpha=0.3)

    clim_colors = {"Hot-Dry": "#d62728", "Moderate-Dry": "#111111", "Humid": "#1f77b4", "Cool-Dry": "#2ca02c"}
    for cname, ab_c in ablation_climates.items():
        s_min_c = ab_c["S_tot_min_3term"]
        axes[0, 1].plot(
            [p["H_mm"] for p in ab_c["sweep"]], [a["S_tot"] / s_min_c for a in ab_c["sweep"]],
            "-", lw=1.8, color=clim_colors[cname],
            label=rf"{cname} (3-term, $H^*={ab_c['H_opt_coupled_3term_mm']:.2f}$ mm)",
        )
        axes[0, 1].plot(
            [p["H_mm"] for p in ab_c["sweep"]], [a["S_trans"] / s_min_c for a in ab_c["sweep"]],
            "--", lw=1.1, color=clim_colors[cname], alpha=0.65,
        )
    axes[0, 1].set_xlabel(r"Channel Spacing $H$ [mm]")
    axes[0, 1].set_ylabel(r"Normalized $\dot{S}_{gen}(H) / \dot{S}_{gen,min,3term}$ [-]")
    axes[0, 1].set_title("(b) 4-Climate Ablation (Solid: 3-Term, Dashed: 2-Term)")
    axes[0, 1].legend(fontsize=7.0, frameon=True)
    axes[0, 1].grid(alpha=0.3)

    axes[1, 0].plot([p["H_mm"] for p in sweep_fixed_Q], [a["S_tot"] for a in sweep_fixed_Q], "-o", ms=3.5, lw=2.0, color="#111111", label=r"3-Term Coupled: $\dot{S}_{gen,total}$")
    axes[1, 0].plot([p["H_mm"] for p in sweep_fixed_Q], [a["S_trans"] for a in sweep_fixed_Q], "--s", ms=3.0, lw=1.8, color="#d62728", label=r"2-Term Frictionless: $\dot{S}_{\Delta T}+\dot{S}_{\Delta\omega}$")
    axes[1, 0].plot([p["H_mm"] for p in sweep_fixed_Q], [a["S_dP"] for a in sweep_fixed_Q], ":^", ms=3.0, lw=1.8, color="#1f77b4", label=r"Frictional: $\dot{S}_{gen,\Delta P}$")
    axes[1, 0].axvline(ablation_fixed_Q["H_opt_coupled_3term_mm"], color="#2ca02c", ls="-.", lw=1.4, label=rf"Fixed-$\dot{{Q}}$ $H^* = {ablation_fixed_Q['H_opt_coupled_3term_mm']:.2f}$ mm")
    axes[1, 0].set_xlabel(r"Channel Spacing $H$ [mm]")
    axes[1, 0].set_ylabel(r"Entropy Generation Rate $\dot{S}_{gen}$ [W/K]")
    axes[1, 0].set_title(r"(c) Moderate-Dry Fixed $\dot{Q}_{cool} = 1500$ W Ablation")
    axes[1, 0].legend(fontsize=7.3, frameon=True)
    axes[1, 0].grid(alpha=0.3)

    axes[1, 1].plot(Hs, [a["Be_th"] for a in ablation], "-o", ms=3.5, lw=1.9, color="#1f77b4", label=r"$\mathrm{Be}_{th}$ (fixed $u_f=1.2$ m/s)")
    axes[1, 1].plot([p["H_mm"] for p in sweep_fixed_Q], [a["Be_th"] for a in sweep_fixed_Q], "-^", ms=3.5, lw=1.6, color="#9467bd", label=r"$\mathrm{Be}_{th}$ (fixed $\dot{Q}_{cool}=1500$ W)")
    axes[1, 1].plot(Hs, [a["phi_m"] for a in ablation], "--s", ms=3.2, lw=1.7, color="#ff7f0e", label=r"$\phi_m$ (fixed $u_f=1.2$ m/s)")
    axes[1, 1].axhline(0.50, color="gray", ls=":", lw=1.2, label=r"Level-2 Asymptotic $\mathrm{Be}_{th}^* = 0.50$")
    axes[1, 1].axvline(H_opt_3, color="#2ca02c", ls="-.", lw=1.3)
    axes[1, 1].set_xlabel(r"Channel Spacing $H$ [mm]")
    axes[1, 1].set_ylabel(r"Dimensionless Second-Law Ratio [-]")
    axes[1, 1].set_ylim(0.0, 1.05)
    axes[1, 1].set_title(r"(d) Second-Law Signature $(\mathrm{Be}_{th}, \phi_m)$ vs. $H$")
    axes[1, 1].legend(fontsize=7.3, frameon=True)
    axes[1, 1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(fig_dir / "fig2_internal_ablation.pdf")
    fig.savefig(fig_dir / "fig2_internal_ablation.png", dpi=300)
    plt.close(fig)

    out_json = {
        "stage": "Stage 2 — Physical Benchmark Validation, Grid Independence & Red Line #1 Ablation",
        "hydro_mode": cfg["hydrodynamics"]["active_mode"],
        "benchmarks": bm_rows,
        "grid_convergence_study": grid_study,
        "excluded_sweep_points": rejected,
        "internal_ablation": {
            "H_opt_coupled_3term_mm": H_opt_3,
            "H_opt_frictionless_2term_mm": H_opt_2,
            "Be_th_at_H_opt_3term": md_ab["Be_th_at_H_opt_3term"],
            "phi_m_at_H_opt_3term": md_ab["phi_m_at_H_opt_3term"],
            "dP_at_H_opt_3term_Pa": md_ab["dP_at_H_opt_3term_Pa"],
            "dP_at_H_opt_2term_Pa": md_ab["dP_at_H_opt_2term_Pa"],
            "sweep": ablation,
        },
        "internal_ablation_all_climates_fixed_uf": ablation_climates,
        "internal_ablation_fixed_Q_1500W": ablation_fixed_Q,
    }
    with open(output / "phase3_benchmark_validation.json", "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2)

    # Markdown report (strictly keeping BM1-BM4 as PENDING_PDF_TABLE)
    lines = [
        "# گزارش مرحله ۲: دروازه اعتبارسنجی بنچمارک‌ها، مطالعه استقلال از شبکه و تحلیل حذف سهم اصطکاک",
        "# Stage 2 Report: Benchmark Validation Gate, Grid Study & Ceteris-Paribus friction-term Ablation",
        "",
        "> **سیاست خط قرمز شماره ۲ (بدون داده حدسی):** بنچمارک‌های `BM1` تا `BM4` به‌علت دسترسی‌پذیر نبودن جداول PDF اصلی همچنان در وضعیت **`PENDING_PDF_TABLE`** باقی می‌مانند (هرگز به‌عنوان «اعتبارسنجی آزمایشگاهی تکمیل‌شده» گزارش نمی‌شوند). در مقابل، بنچمارک آزمایشگاهی دسترس‌باز **`BM5_OA`** ([Liu et al., 2019](https://doi.org/10.1016/j.enbuild.2019.05.038)) مستقیماً از PDF اصلی ([Zenodo](https://zenodo.org/records/3588290)) استخراج و با مدل مقایسه شده است.",
        "",
        "## ۱. وضعیت ۵ بنچمارک و بستار دوگانه `cc` / `buck` حلگر BVP (`n_cells=120`, `tol=1e-13`)",
        "",
        "| شناسه | مرجع (DOI) | $N_{sides}$ | وضعیت داده PDF | $T_{sup}$ تشخیصی ($^\\circ$C) | $\\varepsilon_{dp}$ | پسماند انرژی (`buck`) | پسماند آنتروپی خام / تعدیل `buck` | پسماند آنتروپی `cc` | پسماند اگزرژی `cc` |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in bm_rows:
        lines.append(
            f"| **{r['id']}** | {r['name']} (`{r['doi']}`) | `{r['N_sides']}` | `{r['status']}` | "
            f"`{r['diagnostic_T_sup_C']:.2f}` | `{r['diagnostic_eps_dp']:.3f}` | "
            f"`{r['energy_rel_res']:.2e}` | `{r['entropy_rel_res_raw']:.2e}` / `{r['entropy_rel_res_buck_adj']:.2e}` | "
            f"`{r['cc_entropy_rel_res']:.2e}` | `{r['cc_exergy_rel_res']:.2e}` |"
        )

    # BM5_OA detailed section
    bm5 = [r for r in bm_rows if r["id"] == "BM5_OA"][0]
    t2s = bm5["table2_falling_film"]
    t3s = bm5["table3_test8_pump_off"]
    p3 = t3s["point"]
    lines.extend([
        "",
        "## ۲. اعتبارسنجی تجربی دسترس‌باز `BM5_OA` — Liu et al. (2019, *Energy & Buildings* 197, 120–130)",
        "",
        "- **یادداشت تفاوت فیزیکی مدل (Model Mismatch):** نمونه آزمایشگاهی Liu et al. (2019) از صفحات **موج‌دار آلومینیومی** با الیاف متخلخل (بیش از ۱۰٪ $\\varepsilon_{wb}$ بالاتر از صفحه تخت، Fig. 12)، بخش ورودی هوای ۱۷۵ میلی‌متری در پایین (۶۲٪–۶۷٪ اثربخشی جریان مخالف ایده‌آل، Fig. 18) و در جدول ۲ از **فیلم آب در حال گردش با دمای گرم‌تر** (`360–960 L/h`, $T_{water}=20\\text{--}27^\\circ\\mathrm{C}$) استفاده می‌کند؛ در جدول ۳ ردیف Test 8 پس از خاموش‌کردن پمپ آب (مشاهدهٔ گذرا، خارج از آمار پایا، Fig. 11) برای اعتبارسنجی مدل پایا قابل استفاده نیست. ضخامت ورق آلومینیومی در Table 1 چاپ نشده و به‌صراحت $t_w = 0.5\\,\\mathrm{mm}$ ($k_w=205\\,\\mathrm{W/(m\\cdot K)}$) فرض شده است.",
        f"- **الف) تمام ۱۷ نقطه جدول ۲ (فیلم آب ریزشی در گردش):** `T_sup`: `MAE = {t2s['T_sup_C_stats']['MAE']:.2f} °C`, `RMSE = {t2s['T_sup_C_stats']['RMSE']:.2f} °C`, `Mean Bias = {t2s['T_sup_C_stats']['mean_bias']:+.2f} °C` | `eps_wb`: `MAE = {t2s['eps_wb_stats']['MAE']:.3f}` | `Q_cool`: `MAE = {t2s['Q_cool_W_stats']['MAE']:.0f} W` (`Bias = {t2s['Q_cool_W_stats']['mean_bias']:+.0f} W`).",
        f"- **ب) نقطه جدول ۳ — Test 8 پمپ خاموش (مشاهدهٔ گذرا، خارج از آمار پایا):** آزمایشگاه $T_{{sup,exp}} = {p3['T_sup_exp_C']:.1f}^\\circ\\mathrm{{C}}$ ($\\varepsilon_{{wb,exp}} = {p3['eps_wb_exp']:.2f}$، $\\dot{{Q}}_{{exp}} = {p3['Q_cool_exp_W']:.0f}\\,\\mathrm{{W}}$) در برابر پیش‌بینی مدل صفحه تخت $T_{{sup,pred}} = {p3['T_sup_pred_C']:.2f}^\\circ\\mathrm{{C}}$ ($\\varepsilon_{{wb,pred}} = {p3['eps_wb_pred']:.3f}$، $\\dot{{Q}}_{{pred}} = {p3['Q_cool_pred_W']:.0f}\\,\\mathrm{{W}}$)؛ خطای مطلق دما `{abs(p3['T_sup_err_C']):.2f} °C` و خطای ظرفیت `{t3s['Q_cool_W_stats']['max_rel_err_pct']:.2f}%` (حساسیت به $t_w \\in [0.2, 1.0]\\,\\mathrm{{mm}}$ کمتر از `{abs(t3s['t_w_sensitivity']['tw_1.0mm']['T_sup_pred_C'] - t3s['t_w_sensitivity']['tw_0.2mm']['T_sup_pred_C']):.4f} °C`).",
        "",
        "## ۳. مطالعه رسمی همگرایی شبکه و برون‌یابی ریچاردسون (`N = 50, 100, 200, 400`)",
        "",
        "| متغیر خروجی | $N=50$ | $N=100$ | $N=200$ | $N=400$ | مرتبه مشاهده‌شده $p_{obs,fine}$ | شاخص $\\mathrm{GCI}_{fine}$ (%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for metric in ("T_sup", "eps_dp", "dP_branch_w", "S_gen_local_tot"):
        gm = grid_study[metric]
        vals = gm["values"]
        p_str = "roundoff" if gm["exact_or_roundoff_dominated"] else f"{gm['p_obs_fine']:.3f}"
        lines.append(
            f"| `{metric}` | `{vals[50]:.6f}` | `{vals[100]:.6f}` | `{vals[200]:.6f}` | `{vals[400]:.6f}` | "
            f"`{p_str}` | `{gm['GCI_fine_pct']:.5f}%` |"
        )

    lines.extend([
        "",
        "## ۴. تحلیل حذف سهم اصطکاک از تابع هدف",
        "",
        "| سناریو (اقلیم / قید) | $H^*_{\\text{2-term}}$ بدون اصطکاک (mm) | $\\Delta P$ در $H^*_{\\text{2-term}}$ (Pa) | $H^*_{\\text{3-term}}$ جفت‌شده (mm) | $\\Delta P$ در $H^*_{\\text{3-term}}$ (Pa) | $\\mathrm{Be}_{th}^*$ | $\\phi_m^*$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for cname, ab_c in ablation_climates.items():
        lines.append(
            f"| Fixed $u_f=1.2\\,\\mathrm{{m/s}}$ — **{cname}** | `{ab_c['H_opt_frictionless_2term_mm']:.2f}` | "
            f"`{ab_c['dP_at_H_opt_2term_Pa']:.1f}` | `{ab_c['H_opt_coupled_3term_mm']:.2f}` | "
            f"`{ab_c['dP_at_H_opt_3term_Pa']:.1f}` | `{ab_c['Be_th_at_H_opt_3term']:.3f}` | `{ab_c['phi_m_at_H_opt_3term']:.3f}` |"
        )
    lines.append(
        f"| Fixed $\\dot{{Q}}_{{cool}}=1500\\,\\mathrm{{W}}$ — **Moderate-Dry** | `{ablation_fixed_Q['H_opt_frictionless_2term_mm']:.2f}` | "
        f"`{ablation_fixed_Q['dP_at_H_opt_2term_Pa']:.1f}` | `{ablation_fixed_Q['H_opt_coupled_3term_mm']:.2f}` | "
        f"`{ablation_fixed_Q['dP_at_H_opt_3term_Pa']:.1f}` | `{ablation_fixed_Q['Be_th_at_H_opt_3term']:.3f}` | `{ablation_fixed_Q['phi_m_at_H_opt_3term']:.3f}` |"
    )
    lines.extend([
        "",
        "- شکل‌های برداری تولیدشده: `figures/fig1_bvp_axial_profiles.{pdf,png}` و `figures/fig2_internal_ablation.{pdf,png}`.",
        "",
    ])
    with open(output / "phase3_benchmark_validation.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(
        f"Stage 2 complete! BM5_OA Table2 T_sup MAE={t2s['T_sup_C_stats']['MAE']:.2f}C | "
        f"Table3 Test8 PumpOff T_sup={p3['T_sup_pred_C']:.2f}C vs exp={p3['T_sup_exp_C']:.1f}C | "
        f"Fixed-uf H_opt_3={H_opt_3:.2f}mm vs H_opt_2={H_opt_2:.2f}mm | "
        f"Fixed-Q H_opt_3={ablation_fixed_Q['H_opt_coupled_3term_mm']:.2f}mm vs H_opt_2={ablation_fixed_Q['H_opt_frictionless_2term_mm']:.2f}mm"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

