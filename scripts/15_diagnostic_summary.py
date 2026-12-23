"""Descriptive, paired replay diagnostics. Rows are neither replications nor new optima."""
from pathlib import Path
import argparse
import csv
import json
import sys
import numpy as np
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / 'src'))
from iec_egm.replay import inputs


def select(rows, objective):
    e, s = (np.array([float(r[k]) for r in rows]) for k in ('eps_dp',objective))
    if np.any(np.diff(e)<=0) or np.any(np.diff(s)<=0):
        raise ValueError("Expected frontier ordered by increasing effectiveness and cost")
    x, y = ((v-v.min())/np.ptp(v) for v in (e,s))
    chord = (x-y)/np.sqrt(2)
    u = np.hypot(1-x,y)
    def identify(i):
        return {k:rows[i][k] for k in ('id','H_mm','L_m','r','u_f','eps_dp',objective)}
    return dict(count=len(rows),nearest=identify(u.argmin()),chord=identify(chord.argmax()))


def audit_batch(file):
    with np.load(file,allow_pickle=False) as z:
        n,seed=int(z['N_base']),int(z['seed'])
        bad=(~z['conv'])|z['guards']
        lo,hi=z['lo'],z['hi']
        if not (bad.shape==(8,n) and np.array_equal(lo,[28,.15,1.5,.2,.15,.2])
                and np.array_equal(hi,[42,.5,12,1.2,.7,4])):
            raise ValueError('Unexpected sample design')
        u=qmc.Sobol(d=12,scramble=True,seed=seed).random(n)
        a,b=lo+u[:,:6]*(hi-lo),lo+u[:,6:]*(hi-lo)
        rejected=[]
        for block,ix in np.argwhere(bad):
            v=a[ix].copy()
            if block==1:
                v=b[ix]
            elif block>=2:
                v[block-2]=b[ix,block-2]
            rejected.append([int(block),int(ix),*v.tolist()])
        return dict(seed=seed,n_base=n,failed_evaluations=len(rejected),
                    affected_rows=int(np.any(bad,axis=0).sum()),guards=int(z['guards'].sum()),
                    rejected_columns=['block','row','T_C','RH','H_mm','L_m','r','u_f'],rejected=rejected)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--batch',type=Path,action='append',default=[])
    args=parser.parse_args()
    data=ROOT/'data'
    historical=inputs(ROOT)
    with (data/'design_replay.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['id']!='KKT']
    retained=[r for r in rows if not r['excluded_by']]
    results={name:{k:select(group,k) for k in ('N_s','N_s_adj')}
             for name,group in [('original_diagnostic',rows),('retained',retained)]}
    obs=json.loads((historical/'phase3_benchmark_validation.json').read_text())['benchmarks'][-1]
    err=np.asarray([pt['T_sup_pred_C']-pt['T_sup_exp_C'] for pt in obs['table2_falling_film']['points']])
    loo=np.asarray([np.mean(np.abs(np.delete(err,i))) for i in range(len(err))])
    results['steady_tests']=dict(n=len(err),negative=int((err<0).sum()),mae_K=np.mean(abs(err)),
        rmse_K=np.sqrt(np.mean(err**2)),leave_one_out_mae_range_K=[loo.min(),loo.max()])
    if 'UCC_shared' in retained[0]:
        results['packaged_ranges']={k:[min(v),max(v)] for k in
            ['COP_sys','eta_ex','CO2_avoided_kg_yr','UCC_shared','UCC_vc']
            for v in [[float(r[k]) for r in retained]]}
    for path in args.batch:
        audit=audit_batch(path)
        # Keep the original failure coordinates immutable across solver revisions.
        destination = path.with_suffix('.audit.json')
        destination.write_text(json.dumps(audit,indent=2)+'\n')
    (data/'diagnostic_summary.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    main()
