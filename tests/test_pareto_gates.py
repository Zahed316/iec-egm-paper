"""Acceptance criteria for the fine-grid comparison and isolated validation."""
from pathlib import Path
import runpy
from types import SimpleNamespace

import numpy as np

mod = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/08_pareto_and_kkt_comparison.py"))


def test_common_domain_and_independent_scrambles():
    assert mod["TRAIN_SEED"] not in mod["TEST_SEEDS"]
    assert len(set(mod["TEST_SEEDS"])) >= 3
    limits = mod["KKTParams"]()
    for key, side in (("LOW", "min"), ("HIGH", "max")):
        np.testing.assert_equal(mod[key], np.array([
            getattr(limits, f"{v}_{side}") for v in ("H", "L", "r", "u_f")
        ]))


def test_exact_load_and_balance_gates():
    candidate = dict(T_d=[300.], P_d=[101325.], omega_in=.01, sat_mode="buck", Re_d_max=2300., Re_w_max=1200., converged=True, guards_active=False, energy_rel_res=0.,
                     entropy_rel_res_buck_adj=0., exergy_rel_res_buck_adj=0.,
                     local_residuals=dict.fromkeys(range(5), 0.),
                     Q_cool=1500., dP_branch_w=300., Re_d_in=2300.)
    def accepted(x, **changes):
        return mod["_eligible"](x, SimpleNamespace(**(candidate | changes)), 1500., 300.)

    x = mod["LOW"]
    assert accepted(x)
    assert not accepted(x, omega_in=.05)
    assert not accepted(np.nextafter(x, -np.inf))
    for field, value in dict(converged=False, guards_active=True, Q_cool=1499.999,
                             dP_branch_w=300.001, Re_d_max=2300.001, Re_w_max=2300.001, Re_d_in=2300.001, energy_rel_res=1e-12,
                             entropy_rel_res_buck_adj=1e-11, exergy_rel_res_buck_adj=1e-11,
                             local_residuals={**candidate["local_residuals"], 4: 1e-8}).items():
        assert not accepted(x, **{field: value})


def test_checkpoint_reuse(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor

    resume = mod["_resume"]
    monkeypatch.setitem(resume.__globals__, "REPO_ROOT", tmp_path)
    calls = []
    def compute(x):
        calls.append(x)
        return {"value": x}
    with ThreadPoolExecutor(1) as ex:
        for _ in range(2):
            assert list(resume(ex, compute, [12])) == [{"value": 12}]
        assert list(resume(ex, compute, [13])) == [{"value": 13}]
    assert calls == [12, 13]


def test_budget_recorded_on_resume(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor

    resume = mod["_resume"]
    monkeypatch.setitem(resume.__globals__, "REPO_ROOT", tmp_path)
    monkeypatch.setitem(resume.__globals__, "_solve_stack", lambda **kw: kw["n_cells"])
    def compute(cells):
        return mod["solve_stack_bvp"](n_cells=cells)
    with ThreadPoolExecutor(1) as pool:
        for _ in range(2):
            mod["_COST"].clear()
            assert list(resume(pool,compute,[25,120])) == [25,120]
            assert mod["_COST"] == {"25":1, "120":1}


def test_hypervolume_clips_outside_reference():
    front = [{"eps_dp":.3,"N_s":4},{"eps_dp":.7,"N_s":6},{"eps_dp":.8,"N_s":12}]
    assert np.isclose(mod["_hypervolume_2d"](front,0,10),.3*6+.4*4)


def test_repeated_epsilon_solution_counts_once():
    a = dict(eps_dp=.9, N_s=.001)
    b = dict(eps_dp=.95, N_s=.002)
    dominated = dict(eps_dp=.89, N_s=.001)
    assert mod["_nondominated_sort"]([b, a, a.copy(), dominated]) == [a, b]
