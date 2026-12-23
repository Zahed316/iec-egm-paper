"""Acceptance and checkpoint behavior in validation ablations."""
import runpy
from pathlib import Path
from types import SimpleNamespace
import pytest

module = runpy.run_path(str(next((Path(__file__).parents[1]/'scripts').glob('07_*.py'))))


def test_spacing_unbracketed_is_excluded(tmp_path, monkeypatch):
    solve = module["_spacing"]
    monkeypatch.setitem(solve.__globals__, "_solve_uf_for_Q", lambda *args: None)
    task = ("Moderate-Dry-load", 5., 308.15, .0112, None, None, 1500., tmp_path)
    row = solve(task)
    assert row["reasons"] == ["unbracketed"]
    monkeypatch.setitem(solve.__globals__, "_solve_uf_for_Q", None)
    assert solve(task) == row


def test_spacing_duty_upper_limit(tmp_path, monkeypatch):
    solve = module["_spacing"]
    monkeypatch.setitem(solve.__globals__, "_solve_uf_for_Q", lambda *args: 1.)
    monkeypatch.setitem(solve.__globals__, "solve_stack_bvp", lambda **args: SimpleNamespace(Q_cool=1500.002))
    monkeypatch.setitem(solve.__globals__, "failures", lambda *args: [])
    task = ("Moderate-Dry-load", 5., 308.15, .0112, None, None, 1500., tmp_path)
    assert solve(task)["reasons"] == ["excess_duty"]


def test_spacing_no_eligible_minimum():
    with pytest.raises(RuntimeError, match="No verified point"):
        module["_minima"]([])
