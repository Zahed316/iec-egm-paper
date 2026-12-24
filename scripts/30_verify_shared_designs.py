#!/usr/bin/env python3
"""Replay saved design coordinates and independently calculate duty and constraints."""
import argparse
from importlib import import_module
import json
from math import isclose, isfinite
from pathlib import Path

review = import_module("26_review_cooling_capacity")
from iec_egm.properties import CP_A, CP_V, moist_air_transport, p_v_sat, pv_pa_from_omega


def verify(case, design, cells):
    p = case["params"]
    H, L, r, u = design
    stack = review.StackConfig()
    b = review.solve_stack_bvp(H, L, r, u, p["T_in_C"] + 273.15, p["omega_in"],
                               stack=stack, hydro=review.HYDRO, n_cells=cells,
                               tol=1e-13, max_iter=800)
    duty = (b.m_da_in - b.m_da_w) * (CP_A + CP_V * p["omega_in"]) * (b.T_d[0] - b.T_d[-1])
    entropy = b.S_gen_dT + b.S_gen_dw + b.S_gen_dP + b.S_gen_turn
    pressure_drop = b.P_d[0] - b.P_d[-1] + b.P_w[-1] - b.P_w[0] + b.dP_turn
    for value, reference in ((duty, b.Q_cool), (entropy, b.S_gen_local_tot),
                             (pressure_drop, b.dP_branch_w)):
        if not isclose(value, reference, rel_tol=1e-9, abs_tol=1e-8):
            raise RuntimeError(f"Reconstruction disagreement for {case['climate']}: {value}, {reference}")

    total_area = stack.N_ch(H) * stack.W * H
    rh, reynolds = [], []
    for t, w, pressure, flow in (
        (b.T_d, [p["omega_in"]] * len(b.T_d), b.P_d, b.m_da_in),
        (b.T_w, b.omega_w, b.P_w, b.m_da_w),
    ):
        faces = list(zip(t, w, pressure, strict=True))
        centers = [tuple((left + right) / 2 for left, right in zip(a, z, strict=True))
                   for a, z in zip(faces[:-1], faces[1:], strict=True)]
        for t_air, humidity, local_pressure in faces + centers:
            mu = moist_air_transport(t_air, humidity, local_pressure)["mu"]
            rh.append(pv_pa_from_omega(humidity, local_pressure)[0] / p_v_sat(t_air, b.sat_mode))
            reynolds.append(flow * (1 + humidity) * (2 * H) / (mu * total_area))

    checks = {
        "capacity": duty >= p["Q_req"], "pressure": 0 <= pressure_drop <= p["dP_max"],
        "physical_profiles": all(isfinite(v) and 0 <= v <= 1 for v in rh)
        and all(isfinite(v) and 0 <= v <= p["Re_max"] for v in reynolds),
        "box": all(p[key + "_min"] <= v <= p[key + "_max"]
                   for key, v in zip(("H", "L", "r", "u_f"), design, strict=True)),
        "iteration": b.converged and not b.guards_active,
        "cells": len(b.local_residuals) == 5 and all(abs(v) < 1e-8 for v in b.local_residuals.values()),
        "energy": abs(b.energy_rel_res) < 1e-12,
        "entropy": abs(b.entropy_rel_res_buck_adj) < 1e-11,
        "exergy": abs(b.exergy_rel_res_buck_adj) < 1e-11,
    }
    return dict(x=design, cells=cells, duty_W=float(duty), local_entropy_W_K=float(entropy),
                pressure_Pa=float(pressure_drop), peak_RH=float(max(rh)),
                peak_Re=float(max(reynolds)), failures=[k for k, ok in checks.items() if not ok])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("search", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x") as handle:
        for line in args.search.read_text().splitlines():
            case = json.loads(line)
            row = dict(climate=case["climate"], params=case["params"])
            if "kkt" in case:
                row["kkt"] = verify(case, case["kkt"]["x"], 180)
                selected = case["nonlinear"]["selected"]
            else:
                selected = case["selected"]
            row["nonlinear"] = [verify(case, selected["x"], n) for n in (180, 360)] if selected else []
            handle.write(json.dumps(row, allow_nan=False) + "\n")
            handle.flush()


if __name__ == "__main__":
    main()
