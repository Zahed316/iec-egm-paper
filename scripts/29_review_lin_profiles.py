#!/usr/bin/env python3
"""Compare the BVP against temperature values printed by Lin et al."""
import argparse
import csv
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from iec_egm.bvp_solver import PairGeometry, solve_pair_bvp
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.screening import numerical_failures, sampled_stream_limits


def rows_for_grid(n_cells):
    # Applied Energy, DOI 10.1016/j.apenergy.2018.02.120, Table 1 and §4.1.1.
    # Polymer and film properties follow the existing model. Table 3 gives
    # 0.25 mm as the nominal plate-plus-film thickness in Lin's simulation.
    geometry = PairGeometry(H=0.004, L=0.8, W=0.18, t_w=0.0002)
    hydro = HydroConfig(mode="baseline_fd")
    for test, t_in, omega_in, observations in (
        (1, 32.6, 0.014, (("product", 0.8, 21.9), ("dry", 0.08, 30.5),
                            ("dry", 0.78, 22.3), ("wet", 0.78, 21.1),
                            ("wet", 0.68, 21.0))),
        (2, 38.2, 0.0102, (("product", 0.8, 20.0), ("exhaust", 0, 31.6))),
    ):
        for u_in, split in product((1.9, 2.0, 2.1), (0.31, 0.33, 0.35)):
            bvp = solve_pair_bvp(geometry, t_in + 273.15, omega_in, split, u_in,
                                 hydro=hydro, n_cells=n_cells)
            issues = numerical_failures(bvp)
            if issues:
                raise RuntimeError(f"Test {test}, {u_in=}, {split=}, {n_cells=}: {issues}")
            limits = sampled_stream_limits(bvp)
            peak_wet_rh = max(limits["RH_wet_face"], limits["RH_wet_center"])
            temperatures = {"dry": bvp.T_d, "wet": bvp.T_w,
                            "product": bvp.T_d, "exhaust": bvp.T_w}
            for location, x, observed in observations:
                predicted = np.interp(x, bvp.x_faces, temperatures[location]) - 273.15
                yield dict(test=test, n_cells=n_cells, T_in_C=t_in, omega_in=omega_in,
                           u_in_m_s=u_in, dry_air_split_proxy=split, location=location,
                           x_m=x, T_observed_C=observed, T_predicted_C=round(predicted, 8),
                           peak_wet_RH=round(peak_wet_rh, 8),
                           energy_rel_res=bvp.energy_rel_res,
                           entropy_rel_res_buck=bvp.entropy_rel_res_raw,
                           entropy_rel_res_buck_adj=bvp.entropy_rel_res_buck_adj,
                           exergy_rel_res_buck=bvp.exergy_rel_res_raw,
                           exergy_rel_res_buck_adj=bvp.exergy_rel_res_buck_adj,
                           max_cell_res=max(abs(value) for value in bvp.local_residuals.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = [row for n_cells in (120, 180) for row in rows_for_grid(n_cells)]
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
