"""Independently replay the retained nonlinear candidates on 120 cells."""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from iec_egm.properties import pv_pa_from_omega, p_v_sat
from iec_egm.bvp_solver import solve_stack_bvp, StackConfig
from iec_egm.four_e import FourEConfig, evaluate_four_e, evaluate_common_service
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.screening import failures

def verify(row):
    cfg=json.loads((ROOT/'config/phase3_params.json').read_text())
    c=cfg['benchmark_climates']['Moderate-Dry']
    h,l,r,u=[float(row[k]) for k in ('H_mm','L_m','r','u_f')]
    x=(h/1000,l,r,u)
    b=solve_stack_bvp(*x,c['T_in_C']+273.15,c['omega_in'],hydro=HydroConfig(mode='baseline_fd'),
                      n_cells=120,tol=1e-13,max_iter=800)
    bad=failures(x,b,1500.)
    rh=max(pv_pa_from_omega(b.omega_in,p)[0]/p_v_sat(t) for t,p in zip(b.T_d,b.P_d))
    if rh>1:
        bad.append('dry_supersaturation')
    result=dict(x=x,eps=b.eps_dp,N_s=b.N_s,Q=b.Q_cool,peak_Re=max(b.Re_d_max,b.Re_w_max),
                peak_RH=rh,failures=bad,eps_change=b.eps_dp-float(row['eps_dp']))
    if not bad:
        kw={**cfg['tier2_4e_baseline'],**cfg['economic_water_energy_scenarios']['vc_chiller_reference'],
            **cfg['packaged_unit_parasitic_scenarios']['realistic_packaged_unit']}
        pkg=FourEConfig(**{k:v for k,v in kw.items() if k in vars(FourEConfig())})
        a=StackConfig().A_s(h/1000,l)
        e=evaluate_four_e(b,a,pkg)
        s=evaluate_common_service(b,a,1500.,pkg)
        result.update(COP=e['COP_e_sys'],eta_ex=e['eta_ex'],CO2=s['dM_CO2_ann_kg_yr'],
                      UCC=s['UCC_iec_USD_kWh'],VC=s['UCC_vc_USD_kWh'])
    print(h,b.eps_dp,rh,bad,flush=True)
    return result

if __name__=='__main__':
    with (ROOT/'data/fresh_front.csv').open() as f, ProcessPoolExecutor(4) as pool:
        out=list(pool.map(verify,csv.DictReader(f)))
    (ROOT/'data/front_checks.json').write_text(json.dumps(out,indent=2,allow_nan=False,default=float)+'\n')
