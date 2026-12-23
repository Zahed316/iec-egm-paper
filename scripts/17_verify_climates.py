"""Re-evaluate fresh COBYLA candidates and try fixed Hot-Dry feasibility probes."""
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from iec_egm.bvp_solver import solve_stack_bvp
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.screening import failures


def main():
    cfg=json.loads((ROOT/"config/phase3_params.json").read_text())
    data=ROOT/"data"
    rows=[]
    for rec in json.loads((data/"fresh_climates.json").read_text())["climate_comparisons"]:
        name=rec["climate"]
        c=cfg["benchmark_climates"][name]
        candidate=rec["bvp_opt"]
        points=[candidate["x_opt"]] if candidate else [[0.003,1.0,0.3,u] for u in (0.5,0.7,1.0)]
        for x in points:
            b=solve_stack_bvp(*x,c["T_in_C"]+273.15,c["omega_in"],
                hydro=HydroConfig(mode=cfg["hydrodynamics"]["active_mode"]),
                n_cells=120,tol=1e-13,max_iter=800)
            issues=failures(x,b,rec["Q_req_W"])
            rows.append(dict(climate=name,source="COBYLA" if candidate else "probe",
                x=x,load=rec["Q_req_W"],Q=b.Q_cool,S=b.S_gen_local_tot,
                pressure=b.dP_branch_w,Re_d_in=b.Re_d_in,Re_d=b.Re_d_max,Re_w=b.Re_w_max,
                energy=b.energy_rel_res,cells=b.local_residuals,guards=b.guards_active,
                entropy=[b.entropy_rel_res_raw,b.entropy_rel_res_buck_adj],
                exergy=[b.exergy_rel_res_raw,b.exergy_rel_res_buck_adj],failures=issues))
            print(name,b.Q_cool,issues,flush=True)
    (data/"fresh_climate_checks.json").write_text(json.dumps(rows,indent=2,allow_nan=False,default=float)+"\n")
    if any(row["failures"] for row in rows if row["source"]=="COBYLA"):
        raise SystemExit("COBYLA candidate failed replay")


if __name__=="__main__":
    main()
