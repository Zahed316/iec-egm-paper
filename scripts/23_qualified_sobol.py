"""Qualify, freeze, evaluate and audit a physically admissible Sobol box."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from iec_egm.bvp_solver import PairGeometry, StackConfig
from iec_egm.four_e import FourEConfig, evaluate_four_e
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.properties import moist_air_transport, omega_from_pv, p_v_sat
from iec_egm.screening import numerical_failures, sampled_stream_limits
from iec_egm.sensitivity import BASE, REFINED, solve_sample
from iec_egm.sobol_study import (
    LOWER, UPPER, VARIABLES, METRICS, SEEDS, SIZES, compare_ranks, digest,
    read_checkpoint, sobol_blocks, summarize, write_checkpoint, write_json,
)

DATA = ROOT / "data"
CONFIG = ROOT / "config/phase3_params.json"
CACHE = DATA / ".sobol_cache"
OUTPUT = DATA / "qualified_sobol_v1"
FILES = sorted((ROOT / "src/iec_egm").glob("*.py")) + [CONFIG, Path(__file__).resolve()]


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def file_hashes(paths):
    return {str(p.relative_to(ROOT)): file_hash(p) for p in paths if p.is_file()}


def verify_originals(hashes):
    missing = [name for name in hashes if not (ROOT / name).is_file()]
    if missing:
        raise FileNotFoundError(f"Missing {len(missing)} archived files (first: {missing[0]}). "
                                "Restore the archive described in docs/qualified_sobol.md.")
    changed = [name for name, old in hashes.items() if file_hash(ROOT / name) != old]
    if changed:
        raise ValueError(f"Checksum mismatch for {len(changed)} archived files (first: {changed[0]})")


def dry_inlet_re(x, stack):
    t, rh, h, length, _, speed = map(float, x)
    t += 273.15
    h /= 1000
    omega = omega_from_pv(rh * p_v_sat(t, "buck"), stack.P_in)
    transport = moist_air_transport(t, omega, stack.P_in)
    velocity = 2 * speed * (h + stack.t_w) / h
    return transport["rho"] * velocity * PairGeometry(h, length, stack.W).D_h / transport["mu"]


def preflight(lo, hi):
    designs = {seed: sobol_blocks(lo, hi, seed, 9) for seed in SEEDS}
    model = StackConfig()
    for seed, blocks in designs.items():
        if blocks.shape != (8, 512, len(VARIABLES)):
            raise ValueError(f"Invalid Sobol shape for seed {seed}: {blocks.shape}")
        np.testing.assert_array_equal(blocks[:, :256], sobol_blocks(lo, hi, seed, 8))
        if not np.all(np.isfinite(blocks) & (blocks >= lo) & (blocks <= hi)):
            raise ValueError(f"Out-of-bounds Sobol coordinates for seed {seed}")
        row_re = [dry_inlet_re(x, model) for x in blocks.reshape(-1, len(VARIABLES))]
        print(f"Seed {seed} dry inlet Re: {max(row_re):.2f} max, "
              f"{sum(not 0 <= re <= 2300 for re in row_re)} inadmissible", flush=True)
    return designs


def init_worker():
    global stack, hydro, package
    cfg = json.loads(CONFIG.read_text())
    stack = StackConfig()
    hydro = HydroConfig(mode=cfg["hydrodynamics"]["active_mode"])
    kwargs = {**cfg["tier2_4e_baseline"],
              **cfg["economic_water_energy_scenarios"]["vc_chiller_reference"],
              **cfg["packaged_unit_parasitic_scenarios"]["realistic_packaged_unit"]}
    package = FourEConfig(**{k: v for k, v in kwargs.items() if k in vars(FourEConfig())})


def finite(value):
    return float(value) if np.isfinite(value) else None


def attempt(result, x, settings):
    limits = sampled_stream_limits(result)
    errors = numerical_failures(result)
    if any(not (0 <= v <= 2300) for k, v in limits.items() if k.startswith("Re_")):
        errors.append("laminar")
    if any(not (0 <= v <= 1) for k, v in limits.items() if k.startswith("RH_")):
        errors.append("supersaturation")
    return dict(settings=settings, errors=errors, converged=result.converged,
                guards=result.guard_counts, iterations=result.n_iter,
                iteration_diff=finite(result.max_iter_diff),
                cells={k: finite(v) for k, v in result.local_residuals.items()},
                energy=finite(result.energy_rel_res),
                entropy_raw=finite(result.entropy_rel_res_raw),
                entropy_adjusted=finite(result.entropy_rel_res_buck_adj),
                exergy_raw=finite(result.exergy_rel_res_raw),
                exergy_adjusted=finite(result.exergy_rel_res_buck_adj),
                capacity_W=finite(result.Q_cool), branch_pressure_Pa=finite(result.dP_branch_w),
                limits={k: finite(v) for k, v in limits.items()})


def evaluate(x):
    inlet_re = dry_inlet_re(x, stack)
    if not 0 <= inlet_re <= 2300:
        errors = ["laminar"]
        return dict(x=x, errors=errors, metrics={}, attempts=[
            dict(settings="inlet_preflight", errors=errors, Re_dry_in=finite(inlet_re)),
        ])
    attempts = []
    metrics = {}
    for settings in (BASE, REFINED):
        try:
            result = solve_sample(x, stack, hydro, settings)
            diagnostics = attempt(result, x, settings)
        except (ValueError, ArithmeticError, np.linalg.LinAlgError) as error:
            diagnostics = dict(settings=settings, errors=["solver_exception"], detail=repr(error))
        attempts.append(diagnostics)
        errors = diagnostics["errors"]
        if not errors:
            fe = evaluate_four_e(result, stack.A_s(x[2] / 1000, x[3]), package)
            metrics = {k: finite(v) for k, v in zip(METRICS, (
                result.S_gen_local_tot, fe["N_s"], fe["Be_th"], fe["COP_e_core"],
                fe["COP_e_sys"], fe["eta_ex"], fe["dM_CO2_ann_kg_yr"], fe["UCC_USD_kWh"],
            ), strict=True)}
            if any(v is None for v in metrics.values()):
                errors.append("nonfinite_metric")
            break
        if set(errors) & {"guards", "laminar", "supersaturation"}:
            break
    return dict(x=x, attempts=attempts, errors=errors, metrics=metrics)


def evaluate_chunk(rows):
    return [evaluate(row) for row in rows]


def collect(pool, directory, signature, rows):
    directory.mkdir(parents=True, exist_ok=True)
    parts = {}
    pending = {}
    for offset in range(0, len(rows), 8):
        chunk = rows[offset:offset + 8]
        path = directory / f"{offset:05d}.json"
        identity = dict(signature=signature, batch=directory.name, offset=offset)
        if path.exists():
            parts[offset] = read_checkpoint(path, identity, chunk)
        else:
            pending[pool.submit(evaluate_chunk, chunk)] = (offset, path, identity)
    done = sum(map(len, parts.values()))
    for job in as_completed(pending):
        offset, path, identity = pending[job]
        records = parts[offset] = job.result()
        write_checkpoint(path, identity, records)
        done += len(records)
        if done % 128 == 0 or done == len(rows):
            print(f"{directory.name}: {done}/{len(rows)}", flush=True)
    return [r for offset in sorted(parts) for r in parts[offset]]


def stats(records, shape, seed):
    if any(record["errors"] for record in records):
        raise ValueError("Invalid production evaluation; ranking publication is blocked")
    result = {}
    for size in SIZES:
        indices = np.random.default_rng(seed + size).integers(size, size=(1000, size))
        result[str(size)] = {key: summarize(
            np.array([r["metrics"][key] for r in records]).reshape(shape)[:, :size], indices)
            for key in METRICS}
    return result


def update_state(path, state):
    if path.is_file() and state["stage"] == "qualified":
        old = json.loads(path.read_text())
        if old["stage"] in {"complete", "blocked"}:
            return
    write_json(path, state)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--qualify-only", action="store_true")
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--smoke", action="store_true", help="Solve and reload one production checkpoint")
    parser.add_argument("--output", type=Path, default=DATA / "qualified_sobol_work",
                        help="Run directory outside the published snapshot")
    parser.add_argument("--verify-archive", action="store_true")
    args = parser.parse_args()
    midpoint = (LOWER + UPPER) / 2
    radius = .5 * (UPPER - LOWER)
    designs = preflight(midpoint - radius, midpoint + radius)
    if args.verify_archive:
        verify_originals(json.loads((OUTPUT / "original_hashes.json").read_text()))
    if args.preflight_only:
        return
    if args.smoke:
        with TemporaryDirectory() as scratch:
            path = Path(scratch) / "production_smoke"
            rows = designs[SEEDS[0]][:, 0].tolist()
            with ProcessPoolExecutor(args.workers, initializer=init_worker) as pool:
                first = collect(pool, path, "production_smoke", rows)
            second = collect(None, path, "production_smoke", rows)
            if first != second or any(record["errors"] for record in second):
                raise ValueError("Production checkpoint smoke test failed")
        print("One production checkpoint passed and was reused.")
        return
    output = args.output.resolve()
    if output == OUTPUT or OUTPUT in output.parents:
        parser.error("Use a run directory outside the published snapshot")
    output.mkdir(parents=True, exist_ok=True)
    state_path = output / "active_run.json"
    provenance = dict(files=file_hashes(FILES), python=sys.version,
                      numpy=np.__version__, scipy=scipy.__version__, n_cells=40)
    signature = digest(provenance)
    version = output / signature
    version.mkdir(exist_ok=True)
    bins = output / ".checkpoints" / signature
    quantiles = np.random.default_rng(8149).random((1024, len(VARIABLES)))
    with ProcessPoolExecutor(args.workers, initializer=init_worker) as pool:
        for contraction in range(9):
            radius = .5 * (UPPER - LOWER) * .8 ** contraction
            lo, hi = midpoint - radius, midpoint + radius
            label = f"qualification_{contraction}"
            corners = list(product(*zip(lo.tolist(), hi.tolist(), strict=True)))
            rows = [list(c) for c in corners] + (lo + quantiles * (hi - lo)).tolist()
            records = collect(pool, bins / label, signature, rows)
            invalid = sum(bool(r["errors"]) for r in records)
            write_json(version / f"{label}.json", dict(corners=64, probes=1024, invalid=invalid,
                                                       lo=lo.tolist(), hi=hi.tolist(), records=records))
            print(f"{label}: {invalid} invalid", flush=True)
            if not invalid:
                break
        else:
            raise SystemExit("No qualified domain; production withheld")
        domain = dict(variables=VARIABLES, lo=lo.tolist(), hi=hi.tolist(), contraction=contraction,
                      qualification=label, provenance=provenance, signature=signature)
        frozen = version / "domain.json"
        if frozen.exists() and digest(json.loads(frozen.read_text())) != digest(domain):
            raise ValueError("Frozen domain differs from the qualified domain")
        write_json(frozen, domain)
        update_state(state_path, dict(signature=signature, stage="qualified"))
        if args.qualify_only:
            return
        if domain["contraction"]:
            designs = preflight(lo, hi)
        batches = {}
        for seed in SEEDS:
            blocks = designs[seed]
            name = f"production_{seed}"
            records = collect(pool, bins / name, signature, blocks.reshape(-1, len(VARIABLES)).tolist())
            write_json(version / f"{name}.json", dict(seed=seed, ordering="A,B,AB_1..AB_6",
                                                       shape=blocks.shape[:2], records=records))
            batches[seed] = records

    if args.verify_archive:
        verify_originals(json.loads((OUTPUT / "original_hashes.json").read_text()))
    invalid = {seed: sum(bool(r["errors"]) for r in records) for seed, records in batches.items()}
    status = dict(signature=signature, evaluations=sum(map(len, batches.values())), invalid=invalid)
    if any(invalid.values()):
        update_state(state_path, dict(**status, stage="blocked"))
        raise SystemExit("Invalid production evaluations; all rankings withheld")
    ladder = {seed: stats(records, blocks.shape[:2], seed) for seed, records in batches.items()}
    rank = {str(size): {
        f"{a}-{b}": {key: {order: compare_ranks(ladder[a][str(size)][key][order],
                                                 ladder[b][str(size)][key][order])
                            for order in ("S1_raw", "ST_raw")} for key in METRICS}
        for a, b in combinations(SEEDS, 2)} for size in SIZES}
    write_json(version / "statistics.json", dict(**status, domain=domain, ladder=ladder,
                                                  rank_spearman=rank, bootstrap_replicates=1000))
    update_state(state_path, dict(**status, stage="complete"))


if __name__ == "__main__":
    main()
