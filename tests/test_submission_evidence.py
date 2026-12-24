from importlib import import_module
import json
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def submission_tools(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return (import_module("27_compare_design_methods"),
            import_module("11_audit_manuscript_consistency"))


def test_climate_checkpoint_recovers_completed_work(tmp_path, submission_tools):
    search, _ = submission_tools
    output = tmp_path / "search.jsonl"
    climates = ["Hot-Dry", "Cool-Dry"]

    def interrupted(name):
        if name == "Cool-Dry":
            raise InterruptedError
        return {"climate": name}

    with pytest.raises(InterruptedError):
        search.run_search(output, {"protocol": 1}, climates, interrupted, resume=False)
    assert not output.exists()
    with pytest.raises(ValueError, match="Incompatible"):
        search.run_search(output, {"protocol": 2}, climates, interrupted, resume=True)

    def finish(name):
        assert name == "Cool-Dry"
        return {"climate": name}

    search.run_search(output, {"protocol": 1}, climates, finish, resume=True)
    rows = [json.loads(line) for line in output.read_text().splitlines()]
    assert [row["climate"] for row in rows] == climates
    search.run_search(output, {"protocol": 1}, climates, pytest.fail, resume=True)


def test_shared_comparison_rejects_swapped_values_and_units(submission_tools):
    _, audit = submission_tools
    source = ROOT / "data/capacity_review/shared_design_search.jsonl"
    search = [json.loads(line) for line in source.read_text().splitlines()]
    document = (ROOT / "manuscript/manuscript_en.md").read_text()
    assert audit.shared_design_table_matches(document, search, persian=False, latex=False)
    swapped = document.replace("1800.08", "PLACEHOLDER").replace("1676.39", "1800.08").replace(
        "PLACEHOLDER", "1676.39")
    assert not audit.shared_design_table_matches(swapped, search, persian=False, latex=False)
    wrong_unit = document.replace("Direct entropy (W/K)", "Direct entropy (W)")
    assert not audit.shared_design_table_matches(wrong_unit, search, persian=False, latex=False)


def test_design_verification_rejects_stale_coordinates(submission_tools):
    _, audit = submission_tools
    data = ROOT / "data/capacity_review"
    search = json.loads((data / "shared_design_search.jsonl").read_text().splitlines()[0])
    replay = json.loads((data / "shared_design_verification.jsonl").read_text().splitlines()[0])
    assert audit.replay_binds_design(search, replay)
    search["nonlinear"]["selected"]["x"][0] *= 2
    assert not audit.replay_binds_design(search, replay)


def test_wet_bulb_report_uses_computed_residual(tmp_path):
    script = ROOT / "scripts/05_psychrometric_linearization_audit.py"
    subprocess.run([sys.executable, str(script)], cwd=tmp_path, check=True, capture_output=True)
    data = tmp_path / "data"
    report = (data / "linearization_audit.md").read_text()
    results = json.loads((data / "linearization_audit.json").read_text())
    maximum = max(row["wb_residual"] for row in results["benchmark_climates_audit"].values())
    assert f"{maximum:.3e} J/kg dry air" in report
    assert "convergence below 1.0e-12" not in report
