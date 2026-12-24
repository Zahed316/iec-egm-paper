#!/usr/bin/env python3
"""Compare reduced KKT and direct nonlinear entropy minimization at fixed duty."""
import argparse
from dataclasses import asdict
from fcntl import LOCK_EX, LOCK_NB, flock
from hashlib import sha256
from importlib import import_module
from itertools import product
import json
from pathlib import Path
from time import perf_counter
import sys

import numpy as np
import scipy
from scipy.optimize import minimize
from scipy.stats import qmc

review = import_module("26_review_cooling_capacity")
from iec_egm.kkt_analytical import KKTParams, evaluate_kkt_model, solve_kkt_level1
from iec_egm.sobol_study import digest, write_json


def analytical(p):
    start = perf_counter()
    kkt = solve_kkt_level1(p)
    kkt_time = perf_counter() - start
    x = list(map(float, kkt.x_opt))
    reduced = evaluate_kkt_model(x, p)
    start = perf_counter()
    b, check = review.stack_result(x, p, 240)
    check["S_W_K"] = b.S_gen_local_tot
    return dict(x=x, direct=not kkt.is_slsqp_fallback, sosc=kkt.sosc_passed,
                predicted_Q_W=reduced["Q_cool"], predicted_S_W_K=reduced["S_tot"],
                predicted_T_C=reduced["T_sup_C"], replay=check, solve_s=kkt_time,
                replay_s=perf_counter() - start)


def compare(name, climate, duty):
    p = KKTParams(**{key: climate[key] for key in ("T_in_C", "omega_in", "alpha_C", "beta_C")},
                  Q_req=duty)
    keys = ("H", "L", "r", "u_f")
    lo = np.array([getattr(p, key + "_min") for key in keys])
    hi = np.array([getattr(p, key + "_max") for key in keys])
    kkt = analytical(p)

    cache = {}

    def inspect(z):
        key = tuple(z)
        if key not in cache:
            x = lo + z * (hi - lo)
            result, record = review.stack_result(x, p, 60)
            valid = not (set(record["issues"]) - {"capacity", "pressure", "laminar", "stream_limits", "box"})
            limits = [1 - v if k.startswith("RH") else 1 - v / p.Re_max
                      for k, v in record.items() if k.startswith(("RH", "Re"))]
            # Reserve 1 W and 0.0001 RH on the search grid. The final gate is exact.
            slack = np.array([(record["Q_W"] - duty - 1) / duty,
                              1 - record["dP_Pa"] / p.dP_max,
                              min(limits) - 0.0001, float(valid) * 2 - 1])
            cache[key] = (result.S_gen_local_tot if valid else 100., slack, record)
        return cache[key]

    start = perf_counter()
    sample = qmc.Sobol(4, scramble=True, seed=398).random_base2(6)
    ranked = []
    for z in sample:
        obj, slack, _ = inspect(z)
        ranked.append((max(0., -slack.min()), obj, z))
    ranked.sort(key=lambda item: item[:2])
    sample_pass = sum(bool(row[0] == 0) for row in ranked)
    exits = []
    for _, _, z in ranked[:3]:
        result = minimize(lambda v: inspect(v)[0], z, method="COBYLA",
                          bounds=[(0., 1.)] * 4,
                          constraints=[{"type": "ineq", "fun": lambda v: inspect(v)[1]}],
                          options={"maxiter": 110, "rhobeg": .12, "tol": .00025})
        exits.append(dict(success=bool(result.success), evaluations=int(result.nfev),
                          message=str(result.message)))

    pool = sorted((obj, z) for z, (obj, _, record) in cache.items() if not record["issues"])
    selected = None
    fine_evaluations = 0
    for _, z in pool:
        x = list(map(float, lo + np.array(z) * (hi - lo)))
        grids = []
        for n in (120, 240):
            result, record = review.stack_result(x, p, n)
            fine_evaluations += 1
            if record["issues"]:
                break
            grids.append(dict(record, S_W_K=result.S_gen_local_tot))
        if len(grids) == 2:
            selected = dict(x=x, grids=grids)
            break

    return dict(climate=name, params=asdict(p), kkt=kkt,
                nonlinear=dict(sample_count=len(sample), sample_pass=sample_pass, exits=exits,
                coarse_pass=len(pool), coarse_evaluations=len(cache),
                fine_evaluations=fine_evaluations, elapsed_s=perf_counter() - start,
                selected=selected))


def run_search(output, identity, selected, calculate, *, resume):
    checkpoint = output.with_name(output.name + ".checkpoint.json")
    lock = output.with_name(output.name + ".lock")
    with lock.open("a") as handle:
        flock(handle, LOCK_EX | LOCK_NB)
        if resume:
            envelope = json.loads(checkpoint.read_text())
            state = envelope["state"]
            rows = state["rows"]
            if (envelope["sha256"] != digest(state) or state["identity"] != identity
                    or [row["climate"] for row in rows] != selected[:len(rows)]):
                raise ValueError(f"Incompatible or damaged checkpoint: {checkpoint}")
        else:
            if output.exists() or checkpoint.exists():
                raise FileExistsError(f"Run already exists: {output}. Use --resume to continue it.")
            rows = []
            state = dict(identity=identity, rows=rows)
            write_json(checkpoint, dict(state=state, sha256=digest(state)))

        for name in selected[len(rows):]:
            result = calculate(name)
            rows.append(json.loads(json.dumps(result, allow_nan=False, default=numpy_scalar)))
            write_json(checkpoint, dict(state=state, sha256=digest(state)))
            print(name, flush=True)

        content = "".join(json.dumps(row, sort_keys=True, allow_nan=False) + "\n" for row in rows)
        if output.exists():
            if output.read_text() != content:
                raise FileExistsError(f"Existing result differs from checkpoint: {output}")
            return
        temporary = output.with_name(output.name + ".partial")
        temporary.write_text(content)
        temporary.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--climate", action="append", help="Limit the run to named climates.")
    parser.add_argument("--resume", action="store_true", help="Resume completed climates from the checkpoint.")
    parser.add_argument("--cool-dry-probe", action="store_true",
                        help="Replay the separate cool-dry feasibility scan.")
    args = parser.parse_args()
    frozen = review.inputs(review.ROOT)
    cfg_path = frozen / "phase3_params.json"
    archive_path = frozen / "phase3_kkt_vs_bvp.json"
    cfg = json.loads(cfg_path.read_text())
    archive = json.loads(archive_path.read_text())
    climates = {row["climate"]: row["Q_req_W"] for row in archive["climate_comparisons"]}
    selected = ["Cool-Dry"] if args.cool_dry_probe else (args.climate or list(climates))
    if (set(selected) - climates.keys() or len(set(selected)) != len(selected)
            or (args.cool_dry_probe and args.climate)):
        parser.error(f"Choose distinct climates from {', '.join(climates)}, or use --cool-dry-probe.")
    sources = [Path(__file__).resolve(), Path(review.__file__).resolve(), cfg_path, archive_path]
    sources.extend(sorted((review.ROOT / "src/iec_egm").glob("*.py")))
    identity = dict(climates=selected, probe=args.cool_dry_probe,
                    versions=[sys.version, np.__version__, scipy.__version__],
                    files={str(p.relative_to(review.ROOT)): sha256(p.read_bytes()).hexdigest()
                           for p in sources})

    def calculate(name):
        climate = cfg["benchmark_climates"][name]
        if args.cool_dry_probe:
            return cool_dry_probe(climate, climates[name])
        return compare(name, climate, climates[name])

    run_search(args.output, identity, selected, calculate, resume=args.resume)


def cool_dry_probe(climate, duty):
    p = KKTParams(**{k: climate[k] for k in ("T_in_C", "omega_in", "alpha_C", "beta_C")},
                  Q_req=duty)
    tried = []
    selected = None
    for x in product((.005, .007, .009), (.25, .55), (.40, .58), (.9, 1.3)):
        _, coarse = review.stack_result(x, p, 60)
        tried.append(dict(x=x, coarse=coarse))
        if not coarse["issues"]:
            grids = []
            for n in (120, 240, 360):
                result, record = review.stack_result(x, p, n)
                grids.append(dict(record, S_W_K=result.S_gen_local_tot))
            if all(not record["issues"] for record in grids):
                selected = dict(x=x, grids=grids)
                break
    return dict(climate="Cool-Dry", params=asdict(p), tried=tried, selected=selected)


def numpy_scalar(value):
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f"Unexpected result type {type(value)}")


if __name__ == "__main__":
    main()
