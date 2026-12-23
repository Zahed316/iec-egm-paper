"""Cross-check replay using archived annual accounts, independent of four_e.py."""
import csv
import json
from math import isclose
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from iec_egm.replay import inputs


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def coordinates(row):
    return tuple(float(row[k]) for k in ('H_mm','L_m','r','u_f'))


def main():
    frozen=inputs(ROOT)
    data=ROOT/'data'
    cfg=json.loads((frozen/'phase3_params.json').read_text())
    e=cfg['tier2_4e_baseline']
    vc=cfg['economic_water_energy_scenarios']['vc_chiller_reference']
    i,n=e['discount_rate_i'],e['lifetime_n_yr']
    crf=i/(1-(1+i)**(-n))
    hours=e['tau_op_hr_yr']
    historical=read(frozen/'phase3_pareto_4e.csv')
    saved={coordinates(row): row for row in historical}
    if len(saved)!=len(historical):
        raise ValueError('Duplicate historical design')
    table=[]
    for r in read(data/'design_replay.csv'):
        if r['excluded_by'] or r['id']=='KKT':
            continue
        a=saved[coordinates(r)]
        load=float(r['load_W'])/1000
        power=float(a['W_elec_sys_pkg_W'])
        if not isclose(float(a['Q_cool_W']),float(r['Q_W']),rel_tol=1e-6):
            raise ValueError(f"Different BVP duty at design {r['id']}")
        metrics={
            'COP_sys':float(a['Q_cool_W'])/power,
            'eta_ex':float(a['Ex_product_W'])/(float(a['Ex_mu_W'])+power),
            'CO2_avoided_kg_yr':(load/vc['COP_vc_ref']-power/1000)*hours*e['EF_CO2_kg_kWh'],
            'UCC_shared':float(a['C_tot_ann_pkg_USD_yr'])/(hours*load),
            'UCC_vc':(crf+vc['om_vc_fraction'])*vc['c_vc_USD_kW_2024']/hours+e['tariff_elec_USD_kWh']/vc['COP_vc_ref'],
        }
        for k,v in metrics.items():
            if k in r and not isclose(v,float(r[k]),rel_tol=1e-6,abs_tol=1e-10):
                raise ValueError(f"Different {k} at design {r['id']}")
        table.append({'id':r['id'],'load_kW':load,**metrics})
    if not table:
        raise ValueError('No verified designs')
    with (data/'service_crosscheck.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=table[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
    print(len(table),'eligible designs, direct comparison:', 'UCC_shared' in r)


if __name__=='__main__':
    main()
