"""Reproduce the initial numerical gate failures at the frozen Sobol coordinates."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from iec_egm.sensitivity import solve_sample, BASE
from iec_egm.bvp_solver import StackConfig
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.screening import numerical_failures, dry_peak_rh


def replay(point):
    seed, block, row, *x = point
    b = solve_sample(x, StackConfig(), HydroConfig(mode='baseline_fd'), BASE)
    return [seed, block, row, numerical_failures(b), b.local_residuals,
            b.energy_rel_res, b.entropy_rel_res_buck_adj, b.exergy_rel_res_buck_adj,
            max(b.Re_w_max, b.Re_d_max), dry_peak_rh(b)]


def save(rows):
    keys = ['seed','block','row','errors','cells','energy','entropy','exergy','peak_Re','peak_RH']
    records = [dict(zip(keys, row, strict=True)) for row in rows]
    records.sort(key=lambda r: (r['seed'], r['block'], r['row']))
    out = dict(settings=BASE, n_cells=40, records=records)
    (ROOT/'data/sobol_initial.json').write_text(json.dumps(out, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    points = [[seed,*p] for seed in (42,137,2026) for p in
              json.loads((ROOT/f'data/sobol_rejections_{seed}.json').read_text())['rejected']]
    with ProcessPoolExecutor(4) as pool:
        save(pool.map(replay, points))
