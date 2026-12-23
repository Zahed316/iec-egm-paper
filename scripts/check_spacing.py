"""Audit the archived 07 --revision run, without reading historical results."""
import csv
import json
import math
from collections import Counter
from pathlib import Path


def main():
    data = Path(__file__).resolve().parents[1] / 'data'
    folder = data / 'validation_run'
    run = json.loads((folder / 'phase3_benchmark_validation.json').read_text())
    grid = run['grid_convergence_study']
    assert grid['n_cells_list'] == [50, 100, 200, 400] and grid['converged_all']
    for name in ('T_sup', 'eps_dp', 'dP_branch_w', 'S_gen_local_tot'):
        item = grid[name]
        assert 1.85 <= item['p_obs_fine'] <= 2.15
        assert 0 <= item['GCI_fine_pct'] < .05
    with (data / 'liu_replay.csv').open() as stream:
        measured = [row for row in csv.DictReader(stream) if row['regime']=='steady']
    bm = next(row for row in run['benchmarks'] if row['id']=='BM5_OA')
    points = bm['table2_falling_film']['points']
    assert len(measured) == len(points) == 17
    for a,b in zip(measured,points):
        assert a['test_no'] == str(b['test_no'])
        assert math.isclose(float(a['T_error_K']), b['T_sup_err_C'], abs_tol=1e-8)
        assert math.isclose(float(a['Q_error_W']), b['Q_cool_pred_W']-b['Q_cool_exp_W'], abs_tol=1e-6)
    groups = dict(run['internal_ablation_all_climates_fixed_uf'])
    assert len(groups) == 4
    groups['Moderate-Dry-load'] = run['internal_ablation_fixed_Q_1500W']
    rejected = run['excluded_sweep_points']
    for name,group in groups.items():
        valid = group['sweep']
        invalid = [p for p in rejected if p['climate'] == name]
        assert sorted(p['H_mm'] for p in valid+invalid) == [1.5 + n/8 for n in range(85)]
        for p in valid:
            assert p['climate']==name and 0 <= p['dP_branch_Pa'] <= 300
            if name.endswith('-load'):
                assert 1500 <= p['Q_cool_W'] <= 1500.001
            else:
                assert p['u_f_m_s'] == 1.2
        for key,label in [('S_tot','coupled_3term'),('S_trans','frictionless_2term')]:
            assert min(valid, key=lambda p:p[key])['H_mm'] == group[f'H_opt_{label}_mm']
        print(name,len(valid),'accepted',len(invalid),'rejected',
              Counter(r for p in invalid for r in p['reasons']))
    print('Grid, 17 steady comparisons and 425 spacing records checked.')


if __name__ == '__main__':
    main()
