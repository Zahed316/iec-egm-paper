"""Re-evaluate fixed BVP designs under equal cooling demand and economic scenarios."""
import csv
import json
from dataclasses import replace
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from iec_egm.bvp_solver import StackConfig, solve_stack_bvp
from iec_egm.four_e import FourEConfig, evaluate_four_e, evaluate_common_service
from iec_egm.hydrodynamics import HydroConfig


from iec_egm.replay import inputs
from iec_egm.screening import failures


def scenarios():
    frozen = inputs(ROOT)
    cfg = json.loads((frozen / "phase3_params.json").read_text())
    econ = cfg["economic_water_energy_scenarios"]
    params = {**cfg["tier2_4e_baseline"], **econ["vc_chiller_reference"],
              **cfg["packaged_unit_parasitic_scenarios"]["realistic_packaged_unit"]}
    base = FourEConfig(**{k: v for k, v in params.items() if k in vars(FourEConfig())})
    stack = StackConfig()
    hydro = HydroConfig(mode=cfg["hydrodynamics"]["active_mode"])
    audit = json.loads((frozen / "phase3_kkt_vs_bvp.json").read_text())
    for row in audit["climate_comparisons"]:
        label, demand = row["climate"], row["Q_req_W"]
        climate = cfg["benchmark_climates"][label]
        if row["bvp_opt"] is None:
            continue
        H, L, r, uf = row["bvp_opt"]["x_opt"]
        area = stack.A_s(H, L)
        res = solve_stack_bvp(H=H, L=L, r=r, u_f=uf, T_in=climate["T_in_C"] + 273.15,
                              omega_in=climate["omega_in"], stack=stack, hydro=hydro,
                              sat_mode="buck", n_cells=120, tol=1e-13, max_iter=800)
        reasons = failures((H,L,r,uf),res,demand)
        valid = not reasons
        for topology, pe, pw, life, scale in product(
            ("split", "common"), econ["tariff_elec_USD_kWh_grid"],
            econ["tariff_water_USD_m3_grid"], (10, base.lifetime_n_yr, 20), (.5, 1., 1.5)
        ):
            case = replace(base, fan_topology=topology, tariff_elec_USD_kWh=pe,
                           tariff_water_USD_m3=pw, lifetime_n_yr=life,
                           c_hx_USD_m2_base=base.c_hx_USD_m2_base * scale,
                           c_fixed_USD_base=base.c_fixed_USD_base * scale,
                           c_fan_USD_W_base=base.c_fan_USD_W_base * scale)
            out = evaluate_common_service(res, area, demand, case)
            fe = evaluate_four_e(res, area, case)
            yield dict(climate=label, design_id=f"3894ddc-{label}-BVP", excluded_by=" ".join(reasons),
                       H_m=H,L_m=L,r=r,u_f=uf,eta_ex=fe["eta_ex"], Q_req_W=demand, Q_cool_W=res.Q_cool, fan=topology,
                       elec_USD_kWh=pe, water_USD_m3=pw, lifetime_yr=life, IEC_cost_factor=scale,
                       W_elec_sys_W=fe["W_elec_sys_W"], COP_e_sys=fe["COP_e_sys"],
                       C_inv_USD=fe["C_inv_2024_USD"], **out,
                       status="accepted" if valid else "diagnostic_only",
                       entropy_raw=res.entropy_rel_res_raw, entropy_adj=res.entropy_rel_res_buck_adj,
                       exergy_raw=res.exergy_rel_res_raw, exergy_adj=res.exergy_rel_res_buck_adj)


if __name__ == "__main__":
    rows = list(scenarios())
    with (ROOT / "data/common_service.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
