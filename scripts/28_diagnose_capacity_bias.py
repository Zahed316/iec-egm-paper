#!/usr/bin/env python3
"""Separate the Liu capacity residual and perturb existing transport assumptions."""
import argparse
import csv
from dataclasses import replace
from importlib import import_module
import json
from pathlib import Path

review = import_module("26_review_cooling_capacity")
from iec_egm.kkt_analytical import KKTParams, evaluate_kkt_model
from iec_egm.properties import CP_A, CP_V, R_A, pv_pa_from_omega, t_dp_k


def diagnostics():
    registry = json.loads((review.ROOT / "data/benchmarks_verified.json").read_text())
    source = next(b for b in registry["benchmarks"] if b["id"] == "BM5_OA")
    g = source["geometry_diagnostic"]
    geom = review.PairGeometry(g["H_m"], g["L_m"], g["W_m"], g["t_w_m"], g["k_w_W_mK"],
                               N_sides=source["N_sides"])
    count = g["N_ch_total"]
    archive = review.ROOT / "data/capacity_review/liu_capacity.csv"
    with archive.open() as handle:
        by_test = {int(row["test"]): row for row in csv.DictReader(handle)}
    for point in source["points"]:
        t = point["T_in_C"] + 273.15
        measured = point["T_sup_exp_C"] + 273.15
        humidity = review.omega_from_pv(point["RH_in_pct"] / 100 * review.p_v_sat(t, "buck"), review.P)
        pv, *_ = pv_pa_from_omega(humidity, review.P)
        flow = point["V_primary_m3_h"] / 3600
        split = point["V_working_m3_h"] / point["V_primary_m3_h"]
        velocity = flow / (count * geom.H * geom.W)
        m_cp = flow * (review.P - pv) / (R_A * t) * (1 - split) * (CP_A + humidity * CP_V)
        observed = point["Q_cool_exp_W"]
        prior = by_test[point["test_no"]]
        base_drop = t - 273.15 - float(prior["T_base_C"])
        reproduced = m_cp * base_drop
        if abs(reproduced - float(prior["Q_base_W"])) > 1e-8:
            raise RuntimeError(f"Capacity formula disagreement in test {point['test_no']}")
        row = dict(test=point["test_no"], observed_W=observed, baseline_W=reproduced,
                   observed_drop_basis_W=m_cp * (t - measured),
                   temperature_drop_effect_W=m_cp * (base_drop - (t - measured)),
                   flow_basis_effect_W=m_cp * (t - measured) - observed,
                   baseline_Re_dry_max=float(prior["Re_dry_peak"]))
        # Nu=8.235 is the existing fully developed constant-flux limit.
        # Compare saturation laws at fixed inlet humidity and all other settings.
        for key, hydro, saturation in (
            ("cc", review.HYDRO, "cc"),
            ("constant_flux", review.HydroConfig(Nu_fd=8.235), "buck"),
        ):
            b = review.solve_pair_bvp(geom, t, humidity, split, velocity, hydro=hydro,
                                      sat_mode=saturation, scale_factor=count, n_cells=180,
                                      tol=1e-13, max_iter=800)
            issues = review.numerical_failures(b)
            if issues:
                raise RuntimeError(f"{key} test {point['test_no']}: {issues}")
            capacity = m_cp * (t - b.T_sup)
            if abs(capacity - b.Q_cool) > 1e-8:
                raise RuntimeError(f"Independent {key} capacity calculation disagrees")
            row[f"{key}_W"] = capacity
            row[f"{key}_max_wet_RH"] = max(v for k, v in review.sampled_stream_limits(b).items()
                                           if k.startswith("RH_wet_"))
        yield row


def dew_point_diagnostics():
    frozen = review.inputs(review.ROOT)
    cfg = json.loads((frozen / "phase3_params.json").read_text())
    cases = json.loads((review.ROOT / "data/capacity_review/capacity_designs.json").read_text())
    for row in cases:
        climate = cfg["benchmark_climates"][row["climate"]]
        p = KKTParams(**{k: climate[k] for k in ("T_in_C", "omega_in", "alpha_C", "beta_C")},
                      Q_req=row["load_W"])
        dp = t_dp_k(p.omega_in, p.P_in, sat_mode="buck") - 273.15
        anchored = replace(p, alpha_C=p.omega_in - p.beta_C * dp)
        q = evaluate_kkt_model(row["corrected_x"], anchored)["Q_cool"]
        yield dict(climate=row["climate"], fitted_dew_point_C=p.derived()["T_dp_lin_C"],
                   exact_dew_point_C=dp, original_Q_W=row["reduced_Q_W"],
                   anchored_Q_W=q, nonlinear_Q_W=row["nonlinear"]["Q_W"],
                   nonlinear_issues=row["nonlinear"]["issues"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dew-point-output", type=Path)
    args = parser.parse_args()
    rows = list(diagnostics())
    with args.output.open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    if args.dew_point_output:
        with args.dew_point_output.open("x") as handle:
            json.dump(list(dew_point_diagnostics()), handle, indent=2)
            handle.write("\n")


if __name__ == "__main__":
    main()
