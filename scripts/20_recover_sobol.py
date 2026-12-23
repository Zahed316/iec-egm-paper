"""Recompute the original failed Sobol coordinates without replacing raw batches."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import hashlib
import json
import sys
import os

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from iec_egm.bvp_solver import StackConfig
from iec_egm.four_e import FourEConfig, evaluate_four_e
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.screening import dry_peak_rh, numerical_failures
from iec_egm.sensitivity import solve_sample, REFINED

DATA = ROOT / 'data'
CFG = ROOT / 'config/phase3_params.json'


def recover(point):
    seed, block, row, *x = point
    cfg = json.loads(CFG.read_text())
    stack = StackConfig()
    hydro = HydroConfig(mode=cfg['hydrodynamics']['active_mode'])
    b = solve_sample(x, stack, hydro, REFINED)
    bad = numerical_failures(b)
    result = dict(seed=seed, block=block, row=row, x=x, errors=bad, iterations=b.n_iter,
                  diff=b.max_iter_diff, guards=b.guard_counts, cells=b.local_residuals,
                  energy=b.energy_rel_res, entropy_raw=b.entropy_rel_res_raw,
                  entropy=b.entropy_rel_res_buck_adj, exergy_raw=b.exergy_rel_res_raw,
                  exergy=b.exergy_rel_res_buck_adj, peak_Re=max(b.Re_d_max,b.Re_w_max),
                  peak_RH=dry_peak_rh(b), capacity_W=b.Q_cool, pressure_Pa=b.dP_branch_w)
    if not bad:
        kw = {**cfg['tier2_4e_baseline'], **cfg['economic_water_energy_scenarios']['vc_chiller_reference'],
              **cfg['packaged_unit_parasitic_scenarios']['realistic_packaged_unit']}
        pkg = FourEConfig(**{k:v for k,v in kw.items() if k in vars(FourEConfig())})
        fe = evaluate_four_e(b, stack.A_s(x[2]/1000, x[3]), pkg)
        result.update(N_s=fe['N_s'], Be_th=fe['Be_th'], UCC=fe['UCC_USD_kWh'])
    return result


def main():
    signature = hashlib.sha256()
    for path in [Path(__file__), CFG, *sorted((ROOT/'src/iec_egm').glob('*.py'))]:
        signature.update(path.read_bytes())
    cache = DATA/'.sobol_cache'/'retry'/signature.hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    records = []
    with ProcessPoolExecutor(int(os.getenv('IEC_WORKERS', '4'))) as pool:
        jobs = {}
        for seed in (42, 137, 2026):
            batch = json.loads((DATA/f'sobol_rejections_{seed}.json').read_text())
            for p in batch['rejected']:
                file = cache/f'{seed}_{p[0]}_{p[1]}.json'
                if file.exists() and json.loads(file.read_text())['x'] == p[2:]:
                    records.append(json.loads(file.read_text()))
                else:
                    jobs[pool.submit(recover, [seed, *p])] = file
        for job in as_completed(jobs):
            record = job.result()
            records.append(record)
            target = jobs[job]
            tmp = target.with_suffix('.tmp')
            tmp.write_text(json.dumps(record, allow_nan=False))
            tmp.replace(target)
            print(len(records), target.name, record['errors'], record['iterations'], flush=True)
    records.sort(key=lambda r: (r['seed'], r['block'], r['row']))
    out = dict(settings=REFINED, n_cells=40, records=records)
    (DATA/'sobol_recovery.json').write_text(json.dumps(out, indent=2, allow_nan=False)+'\n')
    return int(any(r['errors'] for r in records))


if __name__ == '__main__':
    raise SystemExit(main())
