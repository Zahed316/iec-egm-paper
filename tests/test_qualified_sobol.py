"""Regression coverage for the physical and statistical Sobol gates."""
from dataclasses import replace
import json
from pathlib import Path
import runpy

import numpy as np
import pytest

from iec_egm.bvp_solver import StackConfig
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.properties import omega_sat
from iec_egm.screening import sampled_stream_limits
from iec_egm.sensitivity import BASE, solve_sample
from iec_egm.sobol_study import LOWER, UPPER, estimate, read_checkpoint, sobol_blocks, summarize, write_checkpoint

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/23_qualified_sobol.py"


def test_wet_face_and_midpoint_supersaturation():
    result = solve_sample((35, .325, 6, .25, .55, 1.05), StackConfig(), HydroConfig(), BASE)
    clean = sampled_stream_limits(result)
    assert max(v for k, v in clean.items() if k.startswith("RH_")) < 1
    assert max(v for k, v in clean.items() if k.startswith("Re_")) <= 2300
    omega = result.omega_w.copy()
    omega[10:12] = [1.01 * omega_sat(t, p) for t, p in
                    zip(result.T_w[10:12], result.P_w[10:12], strict=True)]
    humid = sampled_stream_limits(replace(result, omega_w=omega))
    assert humid["RH_wet_face"] > 1
    assert humid["RH_wet_center"] > 1
    assert humid["RH_dry_face"] == clean["RH_dry_face"]


def test_sweep_guards_are_accumulated(monkeypatch):
    from iec_egm import bvp_solver

    solve = bvp_solver._solve_coupled_wet_cell
    calls = 0

    def first_cell_only(*args, **kwargs):
        nonlocal calls
        values = solve(*args, **kwargs)
        calls += 1
        if calls == 1:
            values[-1]["clamp_T_film_bounds_count"] += 1
        return values

    monkeypatch.setattr(bvp_solver, "_solve_coupled_wet_cell", first_cell_only)
    result = solve_sample((35, .325, 6, .25, .55, 1.05), StackConfig(), HydroConfig(), BASE)
    assert result.n_iter > 1 and result.guards_active
    assert result.guard_counts["clamp_T_film_bounds_count"] == 1


def test_nested_centered_estimates_and_paired_intervals():
    design = sobol_blocks(LOWER, UPPER, 42, 9)
    np.testing.assert_array_equal(design[:, :256], sobol_blocks(LOWER, UPPER, 42, 8))
    unit = (design - LOWER) / (UPPER - LOWER)
    values = unit @ np.array([3, 1, 0, 0, 0, 0])
    truth = np.array([.9, .1, 0, 0, 0, 0])
    for computed in estimate(values + 500):
        np.testing.assert_allclose(computed, truth, atol=.02)
    indices = np.random.default_rng(42).integers(512, size=(1000, 512))
    report = summarize(values, indices)
    shift = summarize(values + 500, indices)
    for field in report:
        np.testing.assert_allclose(report[field], shift[field], atol=1e-12)
    assert report["ST_ci_95"][2] == [0, 0]
    with pytest.raises(ValueError):
        estimate(np.ones_like(values))


def test_unclamped_negative_and_invalid_production():
    values = np.array([[0, 1], [1, 0], [-1, 2]])
    assert estimate(values)[0][0] < 0
    stats = runpy.run_path(str(SCRIPT))["stats"]
    with pytest.raises(ValueError, match="ranking publication is blocked"):
        stats([{"errors": ["supersaturation"]}], (8, 512), 42)


def test_checkpoint_rejects_coordinate_and_content_changes(tmp_path):
    path = tmp_path / "checkpoint.json"
    records = [{"x": [1.5], "metrics": {"S_gen": 2.5}}]
    identity = {"version": "test", "offset": 32}
    write_checkpoint(path, identity, records)
    assert read_checkpoint(path, identity, [[1.5]]) == records
    with pytest.raises(ValueError, match="integrity failure"):
        read_checkpoint(path, identity, [[2.5]])
    with pytest.raises(ValueError, match="integrity failure"):
        read_checkpoint(path, {"version": "changed"}, [[1.5]])
    path.write_text(path.read_text().replace("2.5", "2.6"))
    with pytest.raises(ValueError, match="integrity failure"):
        read_checkpoint(path, identity, [[1.5]])


def test_qualification_cannot_downgrade_published_state(tmp_path):
    update = runpy.run_path(str(SCRIPT))["update_state"]
    state_file = tmp_path / "active_run.json"
    for stage in ("complete", "blocked"):
        terminal = dict(signature="archived", stage=stage, evaluations=12288)
        update(state_file, terminal)
        update(state_file, dict(signature="new", stage="qualified"))
        assert json.loads(state_file.read_text()) == terminal


def test_bilingual_sobol_anchor_checks_reject_wrong_value(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    from manuscript_evidence import FILES, MANUSCRIPT, mismatched_blocks

    sources = {name: (MANUSCRIPT / name).read_text() for name in FILES}
    assert not mismatched_blocks(sources)
    sources["manuscript_en.md"] = sources["manuscript_en.md"].replace("0.03034", "0.09034", 1)
    assert mismatched_blocks(sources) == ["manuscript_en.md"]
