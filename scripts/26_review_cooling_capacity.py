#!/usr/bin/env python3
"""Recheck capacity on a common mass basis. Write only new review evidence."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean
import sys

from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from iec_egm.bvp_solver import PairGeometry, StackConfig, solve_pair_bvp, solve_stack_bvp
from iec_egm.four_e import FourEConfig, evaluate_common_service, evaluate_four_e
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.kkt_analytical import KKTParams, evaluate_kkt_model, solve_kkt_level1
from iec_egm.properties import moist_air_transport, omega_from_pv, p_v_sat
from iec_egm.replay import inputs
from iec_egm.screening import failures, numerical_failures, sampled_stream_limits

HYDRO = HydroConfig(mode="baseline_fd")
P = 101325.0


def pair(geom, count, t, omega, r, velocity):
    b = solve_pair_bvp(geom, t, omega, r, velocity, hydro=HYDRO,
                       scale_factor=count, n_cells=120, tol=1e-13, max_iter=800)
    issues = numerical_failures(b)
    if issues:
        raise RuntimeError(f"Benchmark numerical checks failed: {issues}")
    return b


def liu_cases():
    registry = json.loads((ROOT / "data/benchmarks_verified.json").read_text())
    source = next(b for b in registry["benchmarks"] if b["id"] == "BM5_OA")
    g = source["geometry_diagnostic"]
    geom = PairGeometry(g["H_m"], g["L_m"], g["W_m"], g["t_w_m"], g["k_w_W_mK"],
                        N_sides=source["N_sides"])
    count = g["N_ch_total"]
    area = count * geom.H * geom.W
    rows = []
    for p in source["points"]:
        t = p["T_in_C"] + 273.15
        t_obs = p["T_sup_exp_C"] + 273.15
        omega = omega_from_pv(p["RH_in_pct"] / 100 * p_v_sat(t, "buck"), P)
        rho_in = moist_air_transport(t, omega, P)["rho_da"]
        v_primary = p["V_primary_m3_h"] / 3600
        v_work = p["V_working_m3_h"] / 3600
        split = v_work / v_primary
        base = pair(geom, count, t, omega, split, v_primary / area)
        # Scenario: printed primary volume is the sum of local outlet volumes.
        # Product humidity equals inlet humidity. Exhaust state is modeled.
        m_product = (v_primary - v_work) * moist_air_transport(t_obs, omega, P)["rho_da"]
        m_work = v_work * rho_in
        for _ in range(25):
            total = m_product + m_work
            alt = pair(geom, count, t, omega, m_work / total, total / (rho_in * area))
            updated = v_work * moist_air_transport(alt.T_w[0], alt.omega_w[0], P)["rho_da"]
            if math.isclose(updated, m_work, rel_tol=1e-9):
                break
            m_work = updated
        else:
            raise RuntimeError("Outlet-volume scenario did not converge")
        q_obs = p["Q_cool_exp_W"]
        rows.append(dict(test=p["test_no"], T_obs_C=p["T_sup_exp_C"], Q_obs_W=q_obs,
                         T_base_C=base.T_sup - 273.15, Q_base_W=base.Q_cool,
                         Q_at_observed_drop_W=base.Q_cool * (t - t_obs) / (t - base.T_sup),
                         Q_base_error_pct=100 * (base.Q_cool / q_obs - 1),
                         Q_outlet_scenario_W=alt.Q_cool, T_outlet_scenario_C=alt.T_sup - 273.15,
                         Q_outlet_error_pct=100 * (alt.Q_cool / q_obs - 1),
                         volume_split=split, outlet_scenario_mass_split=m_work / total,
                         Re_dry_peak=base.Re_d_max))
    return rows


def lin_cases():
    # Lin et al. 2018, Tables 1–2, §§2.3, 5.1–5.3. Printed endpoints only.
    nominal = StackConfig()
    geom = PairGeometry(.003, .600, .150, .0004, nominal.k_w, N_sides=2)
    points = ((1.11, 18.4, 16.0, 19.9), (1.96, 20.3, 27.1, 39.1))
    rows = []
    for velocity, t_obs, dp_prod, dp_work in points:
        # Exact paired inlet states were not published in the text.
        for t in (34.9, 35.0, 35.2):
            for omega in (.0105, .011):
                b = pair(geom, 10, t + 273.15, omega, .33, velocity)
                rows.append(dict(u_in_m_s=velocity, inlet_C=t, omega_in=omega,
                                 T_obs_C=t_obs, T_pred_C=b.T_sup - 273.15,
                                 dP_product_obs_Pa=dp_prod, dP_working_obs_Pa=dp_work,
                                 dP_product_core_Pa=b.dP_dry, dP_working_core_Pa=b.dP_branch_w,
                                 Q_pred_W=b.Q_cool))
    return rows


def stack_result(x, p, n):
    b = solve_stack_bvp(*x, p.T_in_C + 273.15, p.omega_in, hydro=HYDRO,
                        n_cells=n, tol=1e-13, max_iter=800)
    issues = failures(x, b, p.Q_req, p.dP_max)
    limits = sampled_stream_limits(b)
    if any(v > (1 if k.startswith("RH") else p.Re_max) for k, v in limits.items()):
        issues.append("stream_limits")
    return b, dict(cells=n, Q_W=b.Q_cool, T_C=b.T_sup - 273.15, dP_Pa=b.dP_branch_w,
                   m_da_kg_s=b.m_da_in, issues=issues, max_local=max(map(abs, b.local_residuals.values())),
                   energy=b.energy_rel_res, S_raw=b.entropy_rel_res_raw, S_adj=b.entropy_rel_res_buck_adj,
                   Ex_raw=b.exergy_rel_res_raw, Ex_adj=b.exergy_rel_res_buck_adj, **limits)


def designs():
    frozen = inputs(ROOT)
    cfg = json.loads((frozen / "phase3_params.json").read_text())
    archived = json.loads((frozen / "phase3_kkt_vs_bvp.json").read_text())
    kw = {**cfg["tier2_4e_baseline"], **cfg["economic_water_energy_scenarios"]["vc_chiller_reference"],
          **cfg["packaged_unit_parasitic_scenarios"]["realistic_packaged_unit"]}
    scenario = FourEConfig(**{k: v for k, v in kw.items() if k in vars(FourEConfig())})
    rows = []
    for old in archived["climate_comparisons"]:
        name = old["climate"]
        c = cfg["benchmark_climates"][name]
        p = KKTParams(**{k: c[k] for k in ("T_in_C", "omega_in", "alpha_C", "beta_C")},
                      Q_req=old["Q_req_W"])
        x_old = [old["kkt_" + k] for k in ("H_mm", "L_m", "r", "u_f")]
        x_old[0] /= 1000
        corrected_old = evaluate_kkt_model(x_old, p)
        new = solve_kkt_level1(p)
        if new.is_slsqp_fallback or not new.sosc_passed:
            raise RuntimeError(f"Corrected direct stationary candidate not verified: {name}")
        x = list(map(float, new.x_opt))
        _, check = stack_result(x, p, 120)
        row = dict(climate=name, load_W=p.Q_req, archived_x=x_old, corrected_archived_Q_W=corrected_old["Q_cool"],
                   corrected_x=x, active=new.active_set, reduced_Q_W=new.Q_cool, nonlinear=check)
        if name == "Moderate-Dry":
            # Shorter trial geometry selected in a coarse screen. Compare both
            # load crossings at this fixed geometry and split.
            geometry = [.004, .3, .45]

            def excess(u):
                _, result = stack_result([*geometry, u], p, 120)
                if set(result["issues"]) - {"capacity", "stream_limits"}:
                    raise RuntimeError(f"Invalid flow during bracket: {result['issues']}")
                return result["Q_W"] - p.Q_req

            def reduced_excess(u):
                return evaluate_kkt_model([*geometry, u], p)["Q_cool"] - p.Q_req

            u_reduced = brentq(reduced_excess, .9, 1.1, xtol=1e-9)
            u_limit = brentq(excess, .9, 1.1, xtol=1e-9)
            row["alternative_reduced_x"] = [*geometry, u_reduced]
            row["alternative_reduced_replay"] = stack_result(row["alternative_reduced_x"], p, 120)[1]
            row["boundary_x"] = [*geometry, u_limit]
            row["boundary"] = [stack_result(row["boundary_x"], p, n)[1] for n in (60, 120, 240)]
            repair = [*geometry, 1.0]
            fine, fine_check = stack_result(repair, p, 240)
            row["redesign_x"] = repair
            row["redesign"] = [stack_result(repair, p, n)[1] for n in (60, 120)] + [fine_check]
            if any(result["issues"] for result in row["redesign"]):
                raise RuntimeError("Demonstration design failed a grid check")
            area = StackConfig().A_s(*repair[:2])
            row["equal_duty"] = evaluate_common_service(fine, area, p.Q_req, scenario)
            four_e = evaluate_four_e(fine, area, scenario)
            row["equal_duty"].update({field: four_e[field] for field in
                                      ("W_elec_sys_W", "COP_e_sys", "eta_ex")})
        print(name, new.Q_cool, check["Q_W"], check["issues"], flush=True)
        rows.append(row)
    return rows


def plot_liu(rows, destination):
    import matplotlib.pyplot as plt

    tests = [int(r["test"]) for r in rows]
    temp_errors = [float(r["T_base_C"]) - float(r["T_obs_C"]) for r in rows]
    capacity_errors = [float(r["Q_base_error_pct"]) for r in rows]
    fig, (top, bottom) = plt.subplots(2, 1, sharex=True, figsize=(5.5, 4.1), layout="constrained")
    top.bar(tests, temp_errors, color="#23668a", width=.65)
    top.set_ylabel("Temperature error (K)")
    bottom.axhspan(-6.4, 6.4, color="#e6e8ea")
    bottom.bar(tests, capacity_errors, color="#a5491e", width=.65)
    bottom.set_ylabel("Capacity error (%)")
    bottom.set_xlabel("Liu Table 2 test number")
    bottom.set_xticks(tests)
    for ax in (top, bottom):
        ax.axhline(0, color="#333333", linewidth=.7)
        ax.spines[["top", "right"]].set_visible(False)
    for ext in ("png", "pdf"):
        fig.savefig(destination / f"liu_capacity_review.{ext}", dpi=220)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New review output directory")
    parser.add_argument("--figures", type=Path, help="Directory for the paired Liu figure")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    liu = liu_cases()
    lin = lin_cases()
    if args.figures:
        args.figures.mkdir(parents=True, exist_ok=True)
        plot_liu(liu, args.figures)
    for name, rows in (("liu_capacity", liu), ("lin_flat_plate", lin)):
        with (args.output / f"{name}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    for col in ("Q_base_W", "Q_outlet_scenario_W"):
        errors = [r[col] - r["Q_obs_W"] for r in liu]
        print(col, mean(errors), mean(map(abs, errors)), math.sqrt(mean(v * v for v in errors)))
    (args.output / "capacity_designs.json").write_text(json.dumps(designs(), indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
