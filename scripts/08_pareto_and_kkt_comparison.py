#!/usr/bin/env python3
"""Stage 3: Linearization & Optimization Validation (KKT vs BVP), 6-Regime Map & 2-Obj Pareto Front.

Implements the audited Phase 3 v2 plan:
- Part A: Direct comparison of Level-1 Analytical KKT (v2.1) vs Full Nonlinear Stack BVP
  across all 4 climates (explicitly quantifying Hot-Dry 3.39 g/kg linearization error on
  T_sup, Q_cool, S_gen_total, H*, r*, and Be_th*).
- Part B: 2D KKT Active-Set Regime Map over (Q_req, dP_max) showing Regimes I-VI & Be_th.
- Part C: Locked 2-Objective Nonlinear Pareto Front (max eps_dp vs min N_s, with
  dP_branch <= dP_max and Re_Dh <= 2300 as hard constraints — per DECISIONS.md).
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
from scipy.optimize import minimize

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from iec_egm.bvp_solver import StackConfig, solve_stack_bvp
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.kkt_analytical import KKTParams, asymptotic_scaling_law, solve_kkt_level1


def optimize_bvp_min_S(
    T_in_K: float,
    omega_in: float,
    Q_req: float,
    dP_max: float,
    x_warm: np.ndarray,
    stack: StackConfig,
    hydro: HydroConfig,
    n_cells_opt: int = 30,
    n_cells_ver: int = 120,
) -> dict:
    """Noise-resilient derivative-free (COBYLA) nonlinear BVP minimizer for S_gen_total."""
    scales = np.array([0.004, 0.8, 0.35, 1.0])
    lo = np.array([0.0015, 0.2, 0.15, 0.2]) / scales
    hi = np.array([0.012, 1.2, 0.70, 4.0]) / scales

    cache: dict[tuple, object] = {}

    def eval_u(u: np.ndarray):
        u_clip = np.clip(u, lo, hi)
        key = tuple(np.round(u_clip, 7))
        if key not in cache:
            x = u_clip * scales
            cache[key] = solve_stack_bvp(
                H=float(x[0]), L=float(x[1]), r=float(x[2]), u_f=float(x[3]),
                T_in=T_in_K, omega_in=omega_in,
                stack=stack, hydro=hydro, sat_mode="buck",
                n_cells=n_cells_opt, tol=1e-8, max_iter=150,
            )
        return cache[key]

    cons = [
        {"type": "ineq", "fun": lambda u: (eval_u(u).Q_cool - Q_req) / max(Q_req, 100.0)},
        {"type": "ineq", "fun": lambda u: (dP_max - eval_u(u).dP_branch_w) / max(dP_max, 50.0)},
        {"type": "ineq", "fun": lambda u: (2300.0 - eval_u(u).Re_d_in) / 2300.0},
        {"type": "ineq", "fun": lambda u: u[0] - lo[0]},
        {"type": "ineq", "fun": lambda u: hi[0] - u[0]},
        {"type": "ineq", "fun": lambda u: u[1] - lo[1]},
        {"type": "ineq", "fun": lambda u: hi[1] - u[1]},
        {"type": "ineq", "fun": lambda u: u[2] - lo[2]},
        {"type": "ineq", "fun": lambda u: hi[2] - u[2]},
        {"type": "ineq", "fun": lambda u: u[3] - lo[3]},
        {"type": "ineq", "fun": lambda u: hi[3] - u[3]},
    ]

    starts = [
        x_warm / scales,
        np.array([0.0035, 1.15, 0.32, 1.3]) / scales,
    ]
    best_x = x_warm.copy()
    best_S = float("inf")

    for u0 in starts:
        u0 = np.clip(u0, lo + 1e-3, hi - 1e-3)
        res = minimize(
            lambda u: eval_u(u).S_gen_local_tot,
            u0,
            method="COBYLA",
            constraints=cons,
            options={"maxiter": 65, "rhobeg": 0.12, "tol": 1e-3},
        )
        r_ev = eval_u(res.x)
        feas = (
            r_ev.Q_cool >= Q_req * 0.995
            and r_ev.dP_branch_w <= dP_max * 1.005
            and r_ev.Re_d_in <= 2305.0
        )
        if feas and r_ev.S_gen_local_tot < best_S:
            best_S = r_ev.S_gen_local_tot
            best_x = np.clip(res.x, lo, hi) * scales

    # High-resolution final verification on n_cells_ver
    r_ver = solve_stack_bvp(
        H=float(best_x[0]), L=float(best_x[1]), r=float(best_x[2]), u_f=float(best_x[3]),
        T_in=T_in_K, omega_in=omega_in,
        stack=stack, hydro=hydro, sat_mode="buck",
        n_cells=n_cells_ver, tol=1e-13, max_iter=350,
    )
    return {
        "x_opt": best_x.tolist(),
        "H_mm": float(best_x[0] * 1000.0),
        "L_m": float(best_x[1]),
        "r": float(best_x[2]),
        "u_f": float(best_x[3]),
        "T_sup_C": r_ver.T_sup - 273.15,
        "Q_cool_W": r_ver.Q_cool,
        "S_tot_W_K": r_ver.S_gen_local_tot,
        "S_dT_W_K": r_ver.S_gen_dT,
        "S_dw_W_K": r_ver.S_gen_dw,
        "S_dP_W_K": r_ver.S_gen_dP,
        "Be_th": r_ver.Be_th,
        "phi_m": r_ver.phi_m,
        "N_s": r_ver.N_s,
        "eps_dp": r_ver.eps_dp,
        "dP_branch_Pa": r_ver.dP_branch_w,
        "Re_Dh": r_ver.Re_d_in,
        "energy_rel_res": r_ver.energy_rel_res,
    }


def main() -> int:
    with open(REPO_ROOT / "config" / "phase3_params.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)

    fig_dir = REPO_ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    stack = StackConfig()
    hydro = HydroConfig(mode=cfg["hydrodynamics"]["active_mode"])

    # ------------------------------------------------------------------
    # PART A: 4-Climate Linearization & Optimization Validation (KKT vs BVP)
    # ------------------------------------------------------------------
    Q_reqs = {
        "Hot-Dry": 1800.0,
        "Moderate-Dry": 1500.0,
        "Humid": 800.0,
        "Cool-Dry": 1100.0,
    }
    climate_comparisons = []
    for cname, cdata in cfg["benchmark_climates"].items():
        Q_req = Q_reqs[cname]
        kp = KKTParams(
            T_in_C=cdata["T_in_C"],
            omega_in=cdata["omega_in"],
            alpha_C=cdata["alpha_C"],
            beta_C=cdata["beta_C"],
            Q_req=Q_req,
            dP_max=300.0,
            L_max=1.2,
        )
        kkt_res = solve_kkt_level1(kp)
        asymp = asymptotic_scaling_law(kp, L=float(kkt_res.x_opt[1]))

        # Direct evaluation of nonlinear BVP at x_kkt (pure linearization error)
        bvp_at_kkt = solve_stack_bvp(
            H=float(kkt_res.x_opt[0]),
            L=float(kkt_res.x_opt[1]),
            r=float(kkt_res.x_opt[2]),
            u_f=float(kkt_res.x_opt[3]),
            T_in=cdata["T_in_C"] + 273.15,
            omega_in=cdata["omega_in"],
            stack=stack,
            hydro=hydro,
            sat_mode="buck",
            n_cells=120,
            tol=1e-13,
        )
        # Full nonlinear BVP optimum
        bvp_opt = optimize_bvp_min_S(
            T_in_K=cdata["T_in_C"] + 273.15,
            omega_in=cdata["omega_in"],
            Q_req=Q_req,
            dP_max=300.0,
            x_warm=kkt_res.x_opt,
            stack=stack,
            hydro=hydro,
        )

        rec = {
            "climate": cname,
            "Q_req_W": Q_req,
            "kkt_regime": kkt_res.regime,
            "kkt_active_set": kkt_res.active_set,
            "kkt_licq_sv": kkt_res.licq_min_singular_value,
            "kkt_sosc_passed": kkt_res.sosc_passed,
            "kkt_H_mm": float(kkt_res.x_opt[0] * 1000.0),
            "kkt_L_m": float(kkt_res.x_opt[1]),
            "kkt_r": float(kkt_res.x_opt[2]),
            "kkt_u_f": float(kkt_res.x_opt[3]),
            "kkt_T_sup_C": kkt_res.T_sup_C,
            "kkt_S_tot": kkt_res.S_tot,
            "kkt_Be_th": kkt_res.Be_th,
            "asymp_H_mm": asymp["H_star_mm"],
            "bvp_at_kkt_T_sup_C": bvp_at_kkt.T_sup - 273.15,
            "bvp_at_kkt_Q_cool_W": bvp_at_kkt.Q_cool,
            "bvp_at_kkt_S_tot": bvp_at_kkt.S_gen_local_tot,
            "bvp_at_kkt_Be_th": bvp_at_kkt.Be_th,
            "lin_err_T_sup_K": abs(kkt_res.T_sup_C - (bvp_at_kkt.T_sup - 273.15)),
            "lin_err_Q_pct": abs(kkt_res.Q_cool - bvp_at_kkt.Q_cool) / max(bvp_at_kkt.Q_cool, 1e-6) * 100.0,
            "lin_err_S_pct": abs(kkt_res.S_tot - bvp_at_kkt.S_gen_local_tot) / max(bvp_at_kkt.S_gen_local_tot, 1e-6) * 100.0,
            "bvp_opt": bvp_opt,
            "opt_diff_H_pct": abs(kkt_res.x_opt[0] * 1000.0 - bvp_opt["H_mm"]) / bvp_opt["H_mm"] * 100.0,
            "opt_diff_r_pct": abs(kkt_res.x_opt[2] - bvp_opt["r"]) / bvp_opt["r"] * 100.0,
            "opt_diff_S_pct": abs(bvp_at_kkt.S_gen_local_tot - bvp_opt["S_tot_W_K"]) / bvp_opt["S_tot_W_K"] * 100.0,
        }
        climate_comparisons.append(rec)
        print(
            f"[Part A] {cname:12s} | KKT H*={rec['kkt_H_mm']:.2f}mm, r*={rec['kkt_r']:.3f}, Be*={rec['kkt_Be_th']:.3f} "
            f"| BVP H*={bvp_opt['H_mm']:.2f}mm, r*={bvp_opt['r']:.3f}, Be*={bvp_opt['Be_th']:.3f} "
            f"| dT_lin={rec['lin_err_T_sup_K']:.2f}K | S_gap={rec['opt_diff_S_pct']:.1f}%"
        )

    # ------------------------------------------------------------------
    # PART B: 2D KKT Active-Set Regime Map over (Q_req, dP_max) [Moderate-Dry]
    # ------------------------------------------------------------------
    md = cfg["benchmark_climates"]["Moderate-Dry"]
    Q_map = np.linspace(800.0, 2800.0, 9)
    dP_map = np.linspace(25.0, 265.0, 9)
    regime_code_map = {
        "Regime I (Unconstrained Interior Balance)": 1,
        "Regime II (Fan-Pressure Limited)": 2,
        "Regime III (Laminar-Transition Limited)": 3,
        "Regime IV (Simultaneous Fan + Laminar Corner)": 4,
        "Regime V (Core-Length / Volume Limited)": 5,
        "Regime VI (Box/Geometric Bound Active)": 6,
    }
    Z_reg = np.zeros((len(dP_map), len(Q_map)))
    Z_Be = np.full((len(dP_map), len(Q_map)), np.nan)
    for j, dPm in enumerate(dP_map):
        for i, Qr in enumerate(Q_map):
            try:
                kr = solve_kkt_level1(
                    KKTParams(
                        T_in_C=md["T_in_C"], omega_in=md["omega_in"],
                        alpha_C=md["alpha_C"], beta_C=md["beta_C"],
                        Q_req=float(Qr), dP_max=float(dPm), L_max=1.2,
                    )
                )
                Z_reg[j, i] = regime_code_map.get(kr.regime, 0)
                Z_Be[j, i] = kr.Be_th
            except Exception:
                Z_reg[j, i] = 0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)
    im1 = ax1.imshow(
        Z_reg, origin="lower", aspect="auto",
        extent=[Q_map[0], Q_map[-1], dP_map[0], dP_map[-1]],
        cmap="tab10", vmin=0, vmax=6,
    )
    ax1.set_xlabel(r"Required Cooling Capacity $\dot{Q}_{req}$ [W]")
    ax1.set_ylabel(r"Max Branch Pressure Drop $\Delta P_{max}$ [Pa]")
    ax1.set_title("(a) KKT Active-Set Operating Regimes (I–VI)")
    cbar1 = fig.colorbar(im1, ax=ax1, ticks=[0, 1, 2, 3, 4, 5, 6])
    cbar1.ax.set_yticklabels(["Infeas", "I", "II (dP)", "III (Re)", "IV", "V (L)", "VI (Box)"])

    im2 = ax2.imshow(
        Z_Be, origin="lower", aspect="auto",
        extent=[Q_map[0], Q_map[-1], dP_map[0], dP_map[-1]],
        cmap="viridis", vmin=0.4, vmax=0.98,
    )
    ax2.set_xlabel(r"Required Cooling Capacity $\dot{Q}_{req}$ [W]")
    ax2.set_ylabel(r"Max Branch Pressure Drop $\Delta P_{max}$ [Pa]")
    ax2.set_title(r"(b) Optimal Bejan Number $\mathrm{Be}_{th}^*$ Across Design Space")
    fig.colorbar(im2, ax=ax2, label=r"$\mathrm{Be}_{th}^*$ [-]")

    fig.tight_layout()
    fig.savefig(fig_dir / "fig3_kkt_regime_map.pdf")
    fig.savefig(fig_dir / "fig3_kkt_regime_map.png", dpi=300)
    plt.close(fig)

    # ------------------------------------------------------------------
    # PART C: Locked 2-Objective Nonlinear Pareto Front (max eps_dp vs min N_s)
    #         Sobol quasi-random feasible cloud (160 pts, Q_cool >= 1500 W, u_f >= 0.8 m/s)
    #         + exact non-dominated extraction verified at n_cells=120, tol=1e-13
    # ------------------------------------------------------------------
    from scipy.stats import qmc

    T_in_md = md["T_in_C"] + 273.15
    om_in_md = md["omega_in"]
    Q_req_pareto = 1500.0

    sampler = qmc.Sobol(d=4, scramble=True, seed=2026)
    U_cloud = sampler.random(128)
    lo_c = np.array([0.0018, 0.30, 0.18, 0.80])
    hi_c = np.array([0.0075, 1.20, 0.55, 2.20])
    X_cloud = lo_c + U_cloud * (hi_c - lo_c)
    # Add structured high-effectiveness & low-Ns boundary anchor points
    anchors = np.array([
        [0.0020, 1.20, 0.40, 0.85],
        [0.0022, 1.20, 0.45, 0.85],
        [0.0025, 1.20, 0.38, 0.90],
        [0.0030, 1.20, 0.32, 1.00],
        [0.0035, 1.10, 0.28, 1.10],
        [0.0040, 0.90, 0.24, 1.25],
        [0.0050, 0.70, 0.20, 1.40],
        [0.0060, 0.55, 0.18, 1.60],
        [0.0070, 0.45, 0.18, 1.80],
    ])
    X_all = np.vstack([X_cloud, anchors])

    feas_cloud = []
    for row in X_all:
        r_c = solve_stack_bvp(
            H=float(row[0]), L=float(row[1]), r=float(row[2]), u_f=float(row[3]),
            T_in=T_in_md, omega_in=om_in_md,
            stack=stack, hydro=hydro, sat_mode="buck",
            n_cells=35, tol=1e-9, max_iter=180,
        )
        if r_c.converged and r_c.Q_cool >= Q_req_pareto and r_c.dP_branch_w <= 300.0 and r_c.Re_d_in <= 2300.0:
            feas_cloud.append((row, r_c.eps_dp, r_c.N_s))

    # Extract strictly non-dominated Pareto set in (max eps_dp, min N_s)
    nondom_rows = []
    for row, ep, ns in feas_cloud:
        dom = any((ep2 >= ep and ns2 <= ns and (ep2 > ep or ns2 < ns)) for _, ep2, ns2 in feas_cloud)
        if not dom:
            nondom_rows.append(row)

    # High-resolution final verification (n_cells=120, tol=1e-13) on every Pareto point
    pareto_pts = []
    for x_opt in nondom_rows:
        r_ver = solve_stack_bvp(
            H=float(x_opt[0]), L=float(x_opt[1]), r=float(x_opt[2]), u_f=float(x_opt[3]),
            T_in=T_in_md, omega_in=om_in_md,
            stack=stack, hydro=hydro, sat_mode="buck",
            n_cells=120, tol=1e-13, max_iter=350,
        )
        if r_ver.converged and r_ver.Q_cool >= Q_req_pareto * 0.99 and r_ver.dP_branch_w <= 302.0 and r_ver.Re_d_in <= 2302.0:
            pareto_pts.append({
                "eps_dp": r_ver.eps_dp,
                "eps_wb": r_ver.eps_wb,
                "N_s": r_ver.N_s,
                "S_tot_W_K": r_ver.S_gen_local_tot,
                "S_dT_W_K": r_ver.S_gen_dT,
                "S_dw_W_K": r_ver.S_gen_dw,
                "S_dP_W_K": r_ver.S_gen_dP,
                "Be_th": r_ver.Be_th,
                "phi_m": r_ver.phi_m,
                "Q_cool_W": r_ver.Q_cool,
                "dP_branch_Pa": r_ver.dP_branch_w,
                "W_hyd_W": r_ver.W_hyd,
                "Re_Dh": r_ver.Re_d_in,
                "H_mm": float(x_opt[0] * 1000.0),
                "L_m": float(x_opt[1]),
                "r": float(x_opt[2]),
                "u_f": float(x_opt[3]),
                "A_s_m2": stack.A_s(float(x_opt[0]), float(x_opt[1])),
            })

    # Final non-dominated sort after high-res verification
    pareto_pts.sort(key=lambda p: p["eps_dp"])
    pareto_pts = [
        p for p in pareto_pts
        if not any(
            (q["eps_dp"] >= p["eps_dp"] and q["N_s"] <= p["N_s"] and (q["eps_dp"] > p["eps_dp"] or q["N_s"] < p["N_s"]))
            for q in pareto_pts
        )
    ]

    # Identify Knee point (closest to Utopia (max eps_dp, min N_s) in normalized space)
    eps_arr = np.array([p["eps_dp"] for p in pareto_pts])
    ns_arr = np.array([p["N_s"] for p in pareto_pts])
    eps_n = (eps_arr - eps_arr.min()) / max(eps_arr.max() - eps_arr.min(), 1e-12)
    ns_n = (ns_arr - ns_arr.min()) / max(ns_arr.max() - ns_arr.min(), 1e-12)
    knee_idx = int(np.argmin((1.0 - eps_n) ** 2 + ns_n ** 2))

    # Save Pareto CSV
    csv_path = REPO_ROOT / "data" / "phase3_pareto_front.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(pareto_pts[0].keys()))
        writer.writeheader()
        writer.writerows(pareto_pts)

    # Plot Figure 4: 2-Objective Pareto Front (eps_dp vs N_s) + feasible cloud + (Be_th, phi_m)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)
    ax1.scatter(
        [c[1] for c in feas_cloud], [c[2] for c in feas_cloud],
        s=14, color="#cccccc", alpha=0.7, zorder=1, label=f"Feasible Cloud ({len(feas_cloud)} pts)",
    )
    sc = ax1.scatter(eps_arr, ns_arr, c=[p["dP_branch_Pa"] for p in pareto_pts], cmap="plasma", s=55, zorder=3, label="Pareto Front")
    ax1.plot(eps_arr, ns_arr, "-", color="#222222", lw=1.4, zorder=2)
    ax1.scatter([eps_arr[knee_idx]], [ns_arr[knee_idx]], marker="*", s=220, color="#2ca02c", edgecolor="black", zorder=5, label="Knee Optimum")
    ax1.set_xlabel(r"Dew-Point Effectiveness $\varepsilon_{dp}$ [-]")
    ax1.set_ylabel(r"Entropy Generation Number $N_s$ [-]")
    ax1.set_title(r"(a) 2-Objective Nonlinear Pareto Front ($\varepsilon_{dp}$ vs. $N_s$)")
    fig.colorbar(sc, ax=ax1, label=r"$\Delta P_{branch,w}$ [Pa]")
    ax1.legend(fontsize=7.5, frameon=True)
    ax1.grid(alpha=0.3)

    ax2.plot(eps_arr, [p["Be_th"] for p in pareto_pts], "-o", ms=4.5, lw=1.8, color="#1f77b4", label=r"$\mathrm{Be}_{th}$")
    ax2.plot(eps_arr, [p["phi_m"] for p in pareto_pts], "--s", ms=4.5, lw=1.8, color="#ff7f0e", label=r"$\phi_m$")
    ax2.axvline(eps_arr[knee_idx], color="#2ca02c", ls="-.", lw=1.3, label="Knee Point")
    ax2.set_xlabel(r"Dew-Point Effectiveness $\varepsilon_{dp}$ [-]")
    ax2.set_ylabel(r"Dimensionless Second-Law Ratio [-]")
    ax2.set_ylim(0.0, 1.05)
    ax2.set_title(r"(b) Evolution of $(\mathrm{Be}_{th}, \phi_m)$ Along Pareto Front")
    ax2.legend(fontsize=8, frameon=True)
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(fig_dir / "fig4_pareto_2obj_epsdp_Ns.pdf")
    fig.savefig(fig_dir / "fig4_pareto_2obj_epsdp_Ns.png", dpi=300)
    plt.close(fig)

    out_json = {
        "stage": "Stage 3 — KKT vs BVP Linearization Audit, 6-Regime Map & 2-Obj Pareto Front",
        "climate_comparisons": climate_comparisons,
        "pareto_summary": {
            "n_nondominated": len(pareto_pts),
            "knee_index": knee_idx,
            "knee_point": pareto_pts[knee_idx],
            "min_Ns_point": pareto_pts[0],
            "max_eps_dp_point": pareto_pts[-1],
        },
    }
    with open(REPO_ROOT / "data" / "phase3_kkt_vs_bvp.json", "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2)

    lines = [
        "# گزارش مرحله ۳: اعتبارسنجی بهینه‌سازی KKT در برابر BVP غیرخطی و جبهه پارتوی دوهدفه",
        "# Stage 3 Report: KKT vs. Nonlinear BVP Optimization Audit & 2-Objective Pareto Front",
        "",
        "## ۱. ممیزی خطای خطی‌سازی و مقایسه بهینه KKT (`v2.1`) در برابر BVP غیرخطی روی ۴ اقلیم (استک متقارن $N_{sides}=2$)",
        "",
        "| اقلیم | $\\dot{Q}_{req}$ (W) | رژیم KKT | $H^*_{KKT}$ (mm) | $H^*_{BVP}$ (mm) | $r^*_{KKT}$ | $r^*_{BVP}$ | $\\mathrm{Be}_{th,BVP}^*$ | خطای خطی‌سازی $T_{sup}$ (K) | شکاف هدف $\\dot{S}_{tot}$ (%) |",
        "| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in climate_comparisons:
        bo = r["bvp_opt"]
        lines.append(
            f"| **{r['climate']}** | `{r['Q_req_W']:.0f}` | {r['kkt_regime']} | `{r['kkt_H_mm']:.2f}` | `{bo['H_mm']:.2f}` | "
            f"`{r['kkt_r']:.3f}` | `{bo['r']:.3f}` | `{bo['Be_th']:.3f}` | `{r['lin_err_T_sup_K']:.2f}` | `{r['opt_diff_S_pct']:.2f}%` |"
        )

    kp_pt = pareto_pts[knee_idx]
    lines.extend([
        "",
        "## ۲. خلاصه جبهه پارتوی دوهدفه قفل‌شده ($\\max\\,\\varepsilon_{dp}$ در برابر $\\min\\,N_s$؛ اقلیم `Moderate-Dry`)",
        "",
        f"- **تعداد نقاط نامغلوب:** `{len(pareto_pts)}` (ذخیره‌شده در `data/phase3_pareto_front.csv`).",
        f"- **نقطه زانویی (Knee Optimum):** $\\varepsilon_{{dp}} = {kp_pt['eps_dp']:.3f}$، $N_s = {kp_pt['N_s']:.4f}$، $\\mathrm{{Be}}_{{th}} = {kp_pt['Be_th']:.3f}$، $\\phi_m = {kp_pt['phi_m']:.3f}$، $H = {kp_pt['H_mm']:.2f}\\,\\mathrm{{mm}}$، $L = {kp_pt['L_m']:.2f}\\,\\mathrm{{m}}$، $r = {kp_pt['r']:.3f}$، $u_f = {kp_pt['u_f']:.2f}\\,\\mathrm{{m/s}}$، $\\Delta P_{{branch,w}} = {kp_pt['dP_branch_Pa']:.1f}\\,\\mathrm{{Pa}}$.",
        "- شکل‌های برداری تولیدشده: `figures/fig3_kkt_regime_map.{pdf,png}` و `figures/fig4_pareto_2obj_epsdp_Ns.{pdf,png}`.",
        "",
    ])
    with open(REPO_ROOT / "data" / "phase3_kkt_vs_bvp.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Stage 3 complete! {len(pareto_pts)} Pareto points; Knee: eps_dp={kp_pt['eps_dp']:.3f}, N_s={kp_pt['N_s']:.4f}, Be_th={kp_pt['Be_th']:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
