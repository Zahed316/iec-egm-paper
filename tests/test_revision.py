import csv
from pathlib import Path
import runpy
import sys
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "src"))
from iec_egm.replay import inputs

sensitivity = runpy.run_path(str(next((ROOT/'scripts').glob('09_*.py'))))


def test_replay_identifiers():
    frozen = inputs(ROOT)
    with (frozen / 'phase3_pareto_front.csv').open() as f:
        assert len(list(csv.DictReader(f))) == 17


def test_no_selective_deletion():
    raw = dict(seed=42, conv=np.ones((8,16),bool), guards=np.zeros((8,16),bool))
    raw['guards'][2,3] = True
    with pytest.raises(RuntimeError, match="Invalid Sobol blocks"):
        sensitivity['_compute_sobol_stats_for_slice'](raw,16,1000,12345)


def test_resumable_sobol(tmp_path):
    class MockPool:
        batches = 0

        def map(self, fn, xs, chunksize):
            self.batches += 1
            return [(True, False, x[0], x[1], x[2], x[0]<35) for x in xs]

    pool = MockPool()
    sample = sensitivity['_evaluate_sobol_sample_pool']
    raw = sample(pool,8,42,tmp_path)
    assert pool.batches == 2
    cached = sample(pool,8,42,tmp_path)
    assert pool.batches == 2
    np.testing.assert_array_equal(raw['UCC'],cached['UCC'])
    np.testing.assert_array_equal(raw['domain'],cached['domain'])
    with pytest.raises(RuntimeError, match="Physical domain"):
        sensitivity['_compute_sobol_stats_for_slice'](cached,8)
    next(tmp_path.glob('*.npz')).unlink()
    replayed = sample(pool,8,42,tmp_path)
    assert pool.batches == 2
    np.testing.assert_array_equal(raw['N_s'],replayed['N_s'])


def test_replay_choices_and_signed_shortfalls():
    summary = runpy.run_path(str(next((ROOT/'scripts').glob('15_*.py'))))
    with (ROOT/'data/design_replay.csv').open() as f:
        rows=list(csv.DictReader(f))
    kkt=[r for r in rows if r["id"]=="KKT"]
    assert len(kkt)==4 and all(float(r["Q_W"])<float(r["load_W"]) for r in kkt)
    old=[r for r in rows if r["id"]!="KKT"]
    retained=[r for r in old if not r["excluded_by"]]
    for objective in ("N_s","N_s_adj"):
        for pts, expected in [(old,"14"),(retained,"10")]:
            result=summary["select"](pts,objective)
            assert result["nearest"]["id"]==result["chord"]["id"]==expected


def test_cost_comparisons_are_paired():
    with (ROOT/'data/common_service.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==648
    assert {r["climate"] for r in rows if r["excluded_by"]}=={"Hot-Dry"}
    for r in rows:
        if r["status"]!="accepted":
            continue
        assert not r["excluded_by"]
        assert float(r["Q_cool_W"]) >= float(r["Q_req_W"])
        assert float(r["UCC_iec_USD_kWh"])>float(r["UCC_vc_USD_kWh"])
        assert float(r["breakeven_elec_USD_kWh"])>float(r["elec_USD_kWh"])


def test_matched_load_rejects_missing_bracket(monkeypatch):
    from types import SimpleNamespace
    study=runpy.run_path(str(next((ROOT/'scripts').glob('07_*.py'))))
    match=study['_solve_uf_for_Q']
    def simulated(**kw):
        assert .2<=kw['u_f']<=4
        return SimpleNamespace(converged=True,guards_active=False,Q_cool=1000*kw['u_f'])
    monkeypatch.setitem(match.__globals__,'solve_stack_bvp',simulated)
    assert match(.003,.8,.38,1500,308,.01,None,None)==pytest.approx(1.5)
    assert match(.003,.8,.38,4100,308,.01,None,None) is None
    with pytest.raises(RuntimeError):
        study['_minima']([])
    assert study['_minima']([dict(S_tot=3,S_trans=1),dict(S_tot=2,S_trans=2)])==(1,0)
