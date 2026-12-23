"""Numerical recovery must preserve coordinates and physical exclusions."""
import json
from pathlib import Path
import runpy
import sys
import pytest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from iec_egm import sensitivity
from iec_egm.bvp_solver import StackConfig
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.screening import numerical_failures

check = runpy.run_path(str(next((ROOT/'scripts').glob('21_*.py'))))


def rejected(seed):
    return json.loads((ROOT/f'data/sobol_rejections_{seed}.json').read_text())['rejected']


def test_entropy_quadrature_on_same_fields():
    x = rejected(137)[1][2:]
    def solve(order):
        return sensitivity.solve_sample(x, StackConfig(), HydroConfig(mode='baseline_fd'),
                                        dict(sensitivity.BASE, entropy_order=order))
    coarse, fine, reference = map(solve, (4,16,32))
    np.testing.assert_array_equal(coarse.T_w, fine.T_w)
    assert coarse.entropy_rel_res_buck_adj > 1e-11
    assert not numerical_failures(fine) and not numerical_failures(reference)
    assert fine.N_s == pytest.approx(reference.N_s,rel=1e-11,abs=0)
    assert fine.Be_th == pytest.approx(reference.Be_th,rel=1e-11,abs=0)


def test_failed_film_replay_reports_legacy_transient_clamps():
    x = rejected(42)[2][2:]
    stack = StackConfig()
    hydro = HydroConfig(mode='baseline_fd')
    b = sensitivity.solve_sample(x, stack, hydro, sensitivity.REFINED)
    assert numerical_failures(b) == ["guards"]
    assert b.guard_counts["clamp_omega_min_count"] > 0
    assert sensitivity.checked_sample(x, stack, hydro).guards_active
    assert len(b.T_d) == 41
    assert b.max_iter_diff < sensitivity.REFINED['tol']
    assert b.Re_d_in == pytest.approx(check['inlet_re'](x),rel=1e-13)


def test_original_sobol_indexing():
    for seed,n in ((42,512),(137,256),(2026,256)):
        x = check['design'](seed,n,np.array([28,.15,1.5,.2,.15,.2]),np.array([42,.5,12,1.2,.7,4]))
        for i,j,*values in rejected(seed):
            np.testing.assert_array_equal(x[i,j],values)
