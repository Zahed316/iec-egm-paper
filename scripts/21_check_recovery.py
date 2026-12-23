"""Audit Sobol identities, numerical gates, and inlet Reynolds limits before reuse."""
import csv
import hashlib
import json
from pathlib import Path
import runpy
import sys
import argparse

import numpy as np
from scipy.stats import qmc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from iec_egm.bvp_solver import StackConfig
from iec_egm.properties import moist_air_transport, omega_from_pv, p_v_sat
from iec_egm.sensitivity import REFINED
from iec_egm.kkt_analytical import KKTParams

DATA = ROOT/'data'
METRICS = ['N_s', 'Be_th', 'UCC']
LIMIT = KKTParams().Re_max


def design(seed, n, lo, hi):
    u = qmc.Sobol(d=12, scramble=True, seed=seed).random(n)
    a, b = lo+u[:,:6]*(hi-lo), lo+u[:,6:]*(hi-lo)
    x = np.repeat(a[None,:,:], 8, axis=0)
    x[1] = b
    for i in range(6):
        x[i+2,:,i] = b[:,i]
    return x


def inlet_re(x):
    st = StackConfig()
    t, rh, h, _, _, speed = map(float, x)
    t += 273.15
    omega = omega_from_pv(rh*p_v_sat(t, 'buck'), st.P_in)
    tr = moist_air_transport(t, omega, st.P_in)
    return 4*speed*(h/1000+st.t_w)*tr['rho']/tr['mu']


def accepted(r):
    return (not r['errors'] and r['diff'] < REFINED['tol']
            and not any(v for k,v in r['guards'].items() if k.startswith('clamp_'))
            and len(r['cells']) == 5 and all(0 <= v < 1e-8 for v in r['cells'].values())
            and 0 <= r['energy'] < 1e-12
            and all(0 <= r[k] < 1e-11 for k in ('entropy','exergy'))
            and all(np.isfinite(r[k]) for k in METRICS))


def check(cache, inlet_only=False):
    audit = runpy.run_path(str(next((ROOT/'scripts').glob('15_*.py'))))['audit_batch']
    records = {}
    if not inlet_only:
        recovery = json.loads((DATA/'sobol_recovery.json').read_text())
        if recovery['settings'] != REFINED or recovery['n_cells'] != 40:
            raise ValueError('Retry configuration mismatch')
        for r in recovery['records']:
            key = r['seed'], r['block'], r['row']
            if key in records or not accepted(r):
                raise ValueError(f'Duplicate or failed retry {key}')
            records[key] = r
    rows, summary = [], []
    for seed, n in [(42,512),(137,256),(2026,256)]:
        path = cache/f'sobol_seed{seed}_N{n}.npz'
        original = json.loads((DATA/f'sobol_rejections_{seed}.json').read_text())
        if audit(path) != original or original['guards']:
            raise ValueError('Unrecognized original batch or guards')
        with np.load(path,allow_pickle=False) as z:
            x = design(seed,n,z['lo'],z['hi'])
            failed = ~z['conv']
            y = np.stack([z[k] for k in METRICS],axis=-1)
        re = np.array([[inlet_re(point) for point in block] for block in x])
        stats = dict(seed=seed, total=8*n, initial_failures=int(failed.sum()),
                     inlet_above_limit=int((re>LIMIT).sum()),
                     sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        if not inlet_only:
            for i,j in np.argwhere(failed):
                r = records.pop((seed,i,j))
                if not np.array_equal(x[i,j],r['x']):
                    raise ValueError('Sobol coordinates changed')
                y[i,j] = [r[k] for k in METRICS]
            if not np.isfinite(y).all():
                raise ValueError('Nonfinite output')
            for i,j in np.ndindex(failed.shape):
                rows.append([seed,i,j,int(failed[i,j]),re[i,j],*y[i,j]])
        print(stats)
        summary.append(stats)
    if records:
        raise ValueError('Unexpected recovery keys')
    if not inlet_only:
        with (DATA/'sobol_numeric.csv').open('w',newline='') as f:
            writer = csv.writer(f,lineterminator='\n')
            writer.writerow(['seed','block','row','retried','Re_in',*METRICS])
            writer.writerows(rows)
        (DATA/'sobol_checks.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    parser.add_argument('--inlet-only',action='store_true')
    args = parser.parse_args()
    check(args.cache,args.inlet_only)
