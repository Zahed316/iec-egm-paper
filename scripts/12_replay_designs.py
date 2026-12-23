"""Replay the saved candidates independently of the optimization algorithm."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from iec_egm.bvp_solver import solve_stack_bvp
from iec_egm.hydrodynamics import HydroConfig


from iec_egm.screening import failures
from iec_egm.replay import inputs
from iec_egm.four_e import FourEConfig, evaluate_four_e, evaluate_common_service
from iec_egm.bvp_solver import StackConfig


def main():
    data = ROOT / "data"
    frozen = inputs(ROOT)
    cfg = json.loads((frozen/"phase3_params.json").read_text())
    climates = cfg["benchmark_climates"]
    kw = {**cfg["tier2_4e_baseline"], **cfg["economic_water_energy_scenarios"]["vc_chiller_reference"],
          **cfg["packaged_unit_parasitic_scenarios"]["realistic_packaged_unit"]}
    packaged = FourEConfig(**{k:v for k,v in kw.items() if k in vars(FourEConfig())})
    saved = json.loads((frozen / "phase3_kkt_vs_bvp.json").read_text())
    tasks = [(x["climate"], x["Q_req_W"], "KKT", [x["kkt_"+k] for k in ("H_mm","L_m","r","u_f")])
             for x in saved["climate_comparisons"]]
    with (frozen / "phase3_pareto_front.csv").open() as f:
        for i, x in enumerate(csv.DictReader(f), 1):
            tasks.append(("Moderate-Dry", 1500, str(i), [float(x[k]) for k in ("H_mm","L_m","r","u_f")]))
    dest = data / "design_replay.csv"
    with dest.with_suffix(".tmp").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("climate,id,load_W,H_mm,L_m,r,u_f,Q_W,eps_dp,N_s,Be_th,phi_m,max_local,energy,entropy_raw,entropy_adj,exergy_raw,exergy_adj,N_s_adj,excluded_by,COP_sys,eta_ex,CO2_avoided_kg_yr,UCC_shared,UCC_vc,Re_d_in,Re_d_max,Re_w_max".split(","))
        for name, load, label, x in tasks:
            c = climates[name]
            h,l,r,u = x
            b = solve_stack_bvp(h/1000,l,r,u,c["T_in_C"]+273.15,c["omega_in"],
                                hydro=HydroConfig(mode="baseline_fd"),n_cells=120,tol=1e-13,max_iter=800)
            errors = failures((h/1000,l,r,u), b, load)
            metrics = [""]*5
            if not errors:
                area = StackConfig().A_s(h/1000,l)
                energy = evaluate_four_e(b, area, packaged)
                service = evaluate_common_service(b, area, load, packaged)
                metrics = [energy["COP_e_sys"],energy["eta_ex"],service["dM_CO2_ann_kg_yr"],
                           service["UCC_iec_USD_kWh"],service["UCC_vc_USD_kWh"]]
            w.writerow([name,label,load,*x,b.Q_cool,b.eps_dp,b.N_s,b.Be_th,b.phi_m,
                        max(b.local_residuals.values()),b.energy_rel_res,b.entropy_rel_res_raw,
                        b.entropy_rel_res_buck_adj,b.exergy_rel_res_raw,b.exergy_rel_res_buck_adj,
                        b.N_s*(1-b.buck_cc_entropy_offset/b.S_gen_local_tot)," ".join(errors),*metrics,b.Re_d_in,b.Re_d_max,b.Re_w_max])
            f.flush()
            print(name,label,errors,flush=True)
    dest.with_suffix(".tmp").replace(dest)


if __name__ == "__main__":
    main()
