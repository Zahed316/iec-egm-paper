#!/usr/bin/env python3
"""Stage 3: Linearization & Optimization Validation (KKT vs BVP), 6-Regime Map & 2-Obj Pareto Front.

Implements the audited Phase 3 v2 plan:
- Part A: Direct comparison of Level-1 Analytical KKT (v2.1) vs Full Nonlinear Stack BVP
  across all 4 climates (explicitly quantifying Hot-Dry 3.39 g/kg linearization error on
  T_sup, Q_cool, S_gen_total, H*, r*, and Be_th*).
- Part B: 2D KKT Active-Set Regime Map over (Q_req, dP_max) showing Regimes I-VI & Be_th.
- Part C: Locked 2-Objective Nonlinear Pareto Front (max eps_dp vs min N_s, with
  dP_branch <= dP_max and Re_Dh <= 2300 as hard constraints — per DECISIONS.md).
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import hashlib
import os
import scipy
import csv
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from iec_egm.bvp_solver import StackConfig, solve_stack_bvp as _solve_stack
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.kkt_analytical import KKTParams, asymptotic_scaling_law, solve_kkt_level1


from iec_egm.screening import failures, numerical_failures
from collections import Counter

_CALLS = Counter()
_COST = Counter()


def solve_stack_bvp(**params):
    _CALLS[str(params["n_cells"])] += 1
    return _solve_stack(**params)


def _counted(worker, task):
    _CALLS.clear()
    result = worker(task)
    return {"value": result, "calls": dict(_CALLS)}


WORKERS = max(1, min(4, int(os.getenv("IEC_WORKERS", "4"))))
DOMAIN = KKTParams()
LOW = np.array([DOMAIN.H_min, DOMAIN.L_min, DOMAIN.r_min, DOMAIN.u_f_min])
HIGH = np.array([DOMAIN.H_max, DOMAIN.L_max, DOMAIN.r_max, DOMAIN.u_f_max])
TRAIN_SEED = 2026
TEST_SEEDS = (42, 137, 31415)





def _peak_re(r):
    return max(r.Re_d_max, r.Re_w_max)


def _quality(r):
    return not numerical_failures(r)


def _eligible(x, r, load, pressure):
    from iec_egm.screening import dry_peak_rh
    return not failures(x, r, load, pressure) and dry_peak_rh(r) <= 1.


def _encode(v):
    if isinstance(v, np.ndarray):
        return v.tolist()
    return v.item()


def _resume(ex, worker, tasks):
    """Atomic per-task JSON checkpoints. Never deserialize executable objects."""
    fingerprint = hashlib.sha256(str((sys.version, scipy.__version__, np.__version__)).encode())
    for file in [Path(__file__), *sorted((REPO_ROOT / "src/iec_egm").glob("*.py"))]:
        fingerprint.update(file.read_bytes())
    folder = REPO_ROOT / "data/.sobol_cache/pareto" / fingerprint.hexdigest() / worker.__name__
    folder.mkdir(parents=True, exist_ok=True)
    jobs = []
    for task in tasks:
        key = json.dumps(task, default=lambda v: vars(v) if hasattr(v, "__dict__") else _encode(v), sort_keys=True)
        path = folder / (hashlib.sha256(key.encode()).hexdigest() + ".json")
        jobs.append((path, None if path.exists() else ex.submit(_counted, worker, task)))
    for path, job in jobs:
        if job is None:
            payload = json.loads(path.read_text())
        else:
            payload = job.result()
            tmp = path.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_text(json.dumps(payload, default=_encode))
            tmp.replace(path)
        # Count each task once even on resume. This is the cold-run solver budget.
        _COST.update(payload["calls"])
        result = payload["value"]
        if job is None and result is not None:
            if worker == _solve_anchor_worker:
                result = np.array(result)
            elif worker == _run_eps_chain_worker:
                result = [(np.array(x),et) for x,et in result]
            elif worker == _eval_sobol_worker:
                result[0] = np.array(result[0])
        yield result


def optimize_bvp_min_S(
    T_in_K: float,
    omega_in: float,
    Q_req: float,
    dP_max: float,
    x_warm: np.ndarray,
    stack: StackConfig,
    hydro: HydroConfig,
    n_cells_opt: int = 20,
    n_cells_ver: int = 120,
) -> dict | None:
    """Warm-started derivative-free (COBYLA) nonlinear BVP minimizer with exact n_cells=120 constraint verification."""
    scales = np.array([0.004, 0.8, 0.35, 1.0])
    lo_phys = LOW
    hi_phys = HIGH
    lo = lo_phys / scales
    hi = hi_phys / scales

    cache: dict[tuple, object] = {}

    def eval_u(u: np.ndarray):
        u_clip = np.clip(u, lo, hi)
        key = tuple(np.round(u_clip, 6))
        if key not in cache:
            x = u_clip * scales
            cache[key] = solve_stack_bvp(
                H=float(x[0]), L=float(x[1]), r=float(x[2]), u_f=float(x[3]),
                T_in=T_in_K, omega_in=omega_in,
                stack=stack, hydro=hydro, sat_mode="buck",
                n_cells=n_cells_opt, tol=1e-6, max_iter=140,
            )
        return cache[key]

    def _run_cobyla(starts: list[np.ndarray], q_margin: float, dp_margin: float, re_lim: float, maxiter: int) -> list[tuple[np.ndarray, float]]:
        q_tgt = Q_req * q_margin
        dp_tgt = dP_max * dp_margin
        cons = [
            {"type": "ineq", "fun": lambda u: (eval_u(u).Q_cool - q_tgt) / max(Q_req, 100.0) if eval_u(u).converged else -1.0},
            {"type": "ineq", "fun": lambda u: (dp_tgt - eval_u(u).dP_branch_w) / max(dP_max, 50.0) if eval_u(u).converged else -1.0},
            {"type": "ineq", "fun": lambda u: (re_lim - _peak_re(eval_u(u))) / 2300.0 if eval_u(u).converged else -1.0},
            {"type": "ineq", "fun": lambda u: u[0] - lo[0]},
            {"type": "ineq", "fun": lambda u: hi[0] - u[0]},
            {"type": "ineq", "fun": lambda u: u[1] - lo[1]},
            {"type": "ineq", "fun": lambda u: hi[1] - u[1]},
            {"type": "ineq", "fun": lambda u: u[2] - lo[2]},
            {"type": "ineq", "fun": lambda u: hi[2] - u[2]},
            {"type": "ineq", "fun": lambda u: u[3] - lo[3]},
            {"type": "ineq", "fun": lambda u: hi[3] - u[3]},
        ]
        cands: list[tuple[np.ndarray, float]] = []
        for u0 in starts:
            u0_c = np.clip(u0, lo + 1e-3, hi - 1e-3)
            res = minimize(
                lambda u: eval_u(u).S_gen_local_tot if (eval_u(u).converged and not eval_u(u).guards_active) else 1e6,
                u0_c,
                method="COBYLA",
                constraints=cons,
                options={"maxiter": maxiter, "rhobeg": 0.10, "tol": 1e-3},
            )
            r_ev = eval_u(res.x)
            if r_ev.converged and not r_ev.guards_active:
                cands.append((np.clip(res.x, lo, hi) * scales, r_ev.S_gen_local_tot))
        return cands

    def _verify(x: np.ndarray):
        r_v = solve_stack_bvp(
            H=float(x[0]), L=float(x[1]), r=float(x[2]), u_f=float(x[3]),
            T_in=T_in_K, omega_in=omega_in,
            stack=stack, hydro=hydro, sat_mode="buck",
            n_cells=n_cells_ver, tol=1e-13, max_iter=800,
        )
        ok = _eligible(x, r_v, Q_req, dP_max)
        return ok, r_v

    best_x: np.ndarray | None = None
    best_r = None

    cands = _run_cobyla([x_warm / scales], q_margin=1.003, dp_margin=0.997, re_lim=2295.0, maxiter=50)
    for x_cand, _ in cands:
        ok, r_v = _verify(x_cand)
        if ok and (best_r is None or r_v.S_gen_local_tot < best_r.S_gen_local_tot):
            best_x = x_cand.copy()
            best_r = r_v

    cands_int = _run_cobyla([np.array([0.0032, 1.15, 0.25, 0.7]) / scales], q_margin=1.003, dp_margin=0.997, re_lim=2295.0, maxiter=50)
    for x_cand, _ in cands_int:
        ok, r_v = _verify(x_cand)
        if ok and (best_r is None or r_v.S_gen_local_tot < best_r.S_gen_local_tot):
            best_x = x_cand.copy()
            best_r = r_v

    if best_r is None:
        all_c = cands + cands_int
        polish_starts = [c[0] / scales for c in all_c[:2]] + [np.array([0.0030, 1.20, 0.25, 1.2]) / scales]
        cands2 = _run_cobyla(polish_starts, q_margin=1.008, dp_margin=0.992, re_lim=2290.0, maxiter=80)
        cands2.sort(key=lambda item: item[1])
        for x_cand, _ in cands2:
            ok, r_v = _verify(x_cand)
            if ok and (best_r is None or r_v.S_gen_local_tot < best_r.S_gen_local_tot):
                best_x = x_cand.copy()
                best_r = r_v

    if best_r is None or best_x is None:
        return None  # Failed search is not proof of infeasibility.

    return {
        "x_opt": best_x.tolist(),
        "H_mm": float(best_x[0] * 1000.0),
        "L_m": float(best_x[1]),
        "r": float(best_x[2]),
        "u_f": float(best_x[3]),
        "T_sup_C": best_r.T_sup - 273.15,
        "Q_cool_W": best_r.Q_cool,
        "S_tot_W_K": best_r.S_gen_local_tot,
        "S_dT_W_K": best_r.S_gen_dT,
        "S_dw_W_K": best_r.S_gen_dw,
        "S_dP_W_K": best_r.S_gen_dP,
        "Be_th": best_r.Be_th,
        "phi_m": best_r.phi_m,
        "N_s": best_r.N_s,
        "eps_dp": best_r.eps_dp,
        "dP_branch_Pa": best_r.dP_branch_w,
        "Re_Dh": _peak_re(best_r),
        "converged": best_r.converged,
        "guards_active": best_r.guards_active,
        "energy_rel_res": best_r.energy_rel_res,
        "entropy_rel_res_raw": best_r.entropy_rel_res_raw,
        "entropy_rel_res_buck_adj": best_r.entropy_rel_res_buck_adj,
        "max_local_res": max(best_r.local_residuals.values()),
        "feasible_exact": True,
    }


def _solve_climate_worker(args: tuple[str, dict, float, StackConfig, HydroConfig]) -> dict:
    cname, cdata, Q_req, stack, hydro = args
    kp = KKTParams(
        T_in_C=cdata["T_in_C"],
        omega_in=cdata["omega_in"],
        alpha_C=cdata["alpha_C"],
        beta_C=cdata["beta_C"],
        Q_req=Q_req,
        dP_max=300.0,
        L_max=1.2,
    )
    kkt_res = solve_kkt_level1(kp)
    asymp = asymptotic_scaling_law(kp, L=float(kkt_res.x_opt[1]))
    bvp_at_kkt = solve_stack_bvp(
        H=float(kkt_res.x_opt[0]),
        L=float(kkt_res.x_opt[1]),
        r=float(kkt_res.x_opt[2]),
        u_f=float(kkt_res.x_opt[3]),
        T_in=cdata["T_in_C"] + 273.15,
        omega_in=cdata["omega_in"],
        stack=stack,
        hydro=hydro,
        sat_mode="buck",
        n_cells=120,
        tol=1e-13,
        max_iter=800,
    )
    valid = _eligible(kkt_res.x_opt, bvp_at_kkt, Q_req, 300.0)
    bvp_opt = optimize_bvp_min_S(
        T_in_K=cdata["T_in_C"] + 273.15,
        omega_in=cdata["omega_in"],
        Q_req=Q_req,
        dP_max=300.0,
        x_warm=kkt_res.x_opt,
        stack=stack,
        hydro=hydro,
    )
    return {
        "climate": cname,
        "Q_req_W": Q_req,
        "kkt_regime": kkt_res.regime,
        "kkt_active_set": kkt_res.active_set,
        "kkt_is_slsqp_fallback": kkt_res.is_slsqp_fallback,
        "kkt_licq_sv": kkt_res.licq_min_singular_value,
        "kkt_sosc_passed": kkt_res.sosc_passed,
        "kkt_H_mm": float(kkt_res.x_opt[0] * 1000.0),
        "kkt_L_m": float(kkt_res.x_opt[1]),
        "kkt_r": float(kkt_res.x_opt[2]),
        "kkt_u_f": float(kkt_res.x_opt[3]),
        "kkt_T_sup_C": kkt_res.T_sup_C,
        "kkt_S_tot": kkt_res.S_tot,
        "kkt_Be_th": kkt_res.Be_th,
        "asymp_H_mm": asymp["H_star_mm"],
        "bvp_at_kkt_T_sup_C": bvp_at_kkt.T_sup - 273.15,
        "bvp_at_kkt_Q_cool_W": bvp_at_kkt.Q_cool,
        "bvp_at_kkt_S_tot": bvp_at_kkt.S_gen_local_tot,
        "bvp_at_kkt_Be_th": bvp_at_kkt.Be_th,
        "bvp_at_kkt_guards_active": bvp_at_kkt.guards_active,
        "bvp_at_kkt_energy_rel_res": bvp_at_kkt.energy_rel_res,
        "bvp_at_kkt_entropy_rel_res_raw": bvp_at_kkt.entropy_rel_res_raw,
        "bvp_at_kkt_entropy_rel_res_buck_adj": bvp_at_kkt.entropy_rel_res_buck_adj,
        "bvp_at_kkt_max_local_res": max(bvp_at_kkt.local_residuals.values()),
        "lin_err_T_sup_K": abs(kkt_res.T_sup_C - (bvp_at_kkt.T_sup - 273.15)),
        "lin_err_Q_pct": abs(kkt_res.Q_cool - bvp_at_kkt.Q_cool) / max(bvp_at_kkt.Q_cool, 1e-6) * 100.0,
        "lin_err_S_pct": abs(kkt_res.S_tot - bvp_at_kkt.S_gen_local_tot) / max(bvp_at_kkt.S_gen_local_tot, 1e-6) * 100.0,
        "bvp_opt": bvp_opt,
        "opt_diff_H_pct": None if bvp_opt is None else abs(kkt_res.x_opt[0] * 1000.0 - bvp_opt["H_mm"]) / bvp_opt["H_mm"] * 100.0,
        "opt_diff_r_pct": None if bvp_opt is None else abs(kkt_res.x_opt[2] - bvp_opt["r"]) / bvp_opt["r"] * 100.0,
        "bvp_at_kkt_numeric_valid": _quality(bvp_at_kkt),
        "bvp_at_kkt_feasible": valid,
        "capacity_shortfall_pct": 100 * max(0., 1 - bvp_at_kkt.Q_cool / Q_req) if _quality(bvp_at_kkt) else None,
        "opt_diff_S_pct": None if bvp_opt is None or not valid else abs(bvp_at_kkt.S_gen_local_tot - bvp_opt["S_tot_W_K"]) / bvp_opt["S_tot_W_K"] * 100.0,
    }


def _eval_sobol_worker(args: tuple[np.ndarray, float, float, StackConfig, HydroConfig]):
    row, T_in_md, om_in_md, stack, hydro = args
    r_c = solve_stack_bvp(
        H=float(row[0]), L=float(row[1]), r=float(row[2]), u_f=float(row[3]),
        T_in=T_in_md, omega_in=om_in_md,
        stack=stack, hydro=hydro, sat_mode="buck",
        n_cells=25, tol=1e-8, max_iter=250,
    )
    if (
        r_c.converged and (not r_c.guards_active)
        and r_c.Q_cool >= 1500.0
        and r_c.dP_branch_w <= 300.0
        and _peak_re(r_c) <= 2300.0
    ):
        return (row, r_c.eps_dp, r_c.N_s)
    return None


def _verify_pareto_worker(args: tuple[np.ndarray, float, float, StackConfig, HydroConfig]) -> dict | None:
    x, T_in_md, om_in_md, stack, hydro = args
    r_v = solve_stack_bvp(
        H=float(x[0]), L=float(x[1]), r=float(x[2]), u_f=float(x[3]),
        T_in=T_in_md, omega_in=om_in_md,
        stack=stack, hydro=hydro, sat_mode="buck",
        n_cells=120, tol=1e-13, max_iter=800,
    )
    ok = _eligible(x, r_v, 1500.0, 300.0)
    return _bvp_to_pareto_dict(x, r_v, stack) if ok else None


def _solve_anchor_worker(args: tuple[str, np.ndarray, float, float, StackConfig, HydroConfig]) -> np.ndarray | None:
    mode, u0, T_in_md, om_in_md, stack, hydro = args
    scales_p = np.array([0.004, 0.8, 0.35, 1.0])
    lo_p = LOW / scales_p
    hi_p = HIGH / scales_p
    opt_cache: dict[tuple, object] = {}

    def eval_opt(u: np.ndarray):
        u_clip = np.clip(u, lo_p, hi_p)
        key = tuple(np.round(u_clip, 6))
        if key not in opt_cache:
            x = u_clip * scales_p
            opt_cache[key] = solve_stack_bvp(
                H=float(x[0]), L=float(x[1]), r=float(x[2]), u_f=float(x[3]),
                T_in=T_in_md, omega_in=om_in_md,
                stack=stack, hydro=hydro, sat_mode="buck",
                n_cells=25, tol=1e-7, max_iter=150,
            )
        return opt_cache[key]

    q_tgt = 1500.0 * 1.003
    dp_tgt = 300.0 * 0.997
    re_tgt = 2295.0
    cons = [
        {"type": "ineq", "fun": lambda u: (eval_opt(u).Q_cool - q_tgt) / 1500.0 if eval_opt(u).converged else -1.0},
        {"type": "ineq", "fun": lambda u: (dp_tgt - eval_opt(u).dP_branch_w) / 300.0 if eval_opt(u).converged else -1.0},
        {"type": "ineq", "fun": lambda u: (re_tgt - _peak_re(eval_opt(u))) / 2300.0 if eval_opt(u).converged else -1.0},
        {"type": "ineq", "fun": lambda u: u[0] - lo_p[0]},
        {"type": "ineq", "fun": lambda u: hi_p[0] - u[0]},
        {"type": "ineq", "fun": lambda u: u[1] - lo_p[1]},
        {"type": "ineq", "fun": lambda u: hi_p[1] - u[1]},
        {"type": "ineq", "fun": lambda u: u[2] - lo_p[2]},
        {"type": "ineq", "fun": lambda u: hi_p[2] - u[2]},
        {"type": "ineq", "fun": lambda u: u[3] - lo_p[3]},
        {"type": "ineq", "fun": lambda u: hi_p[3] - u[3]},
    ]
    u0_c = np.clip(u0, lo_p + 1e-3, hi_p - 1e-3)
    obj = (lambda u: eval_opt(u).N_s * 1e4 if (eval_opt(u).converged and not eval_opt(u).guards_active) else 1e6) if mode == "min_ns" else (
        lambda u: -eval_opt(u).eps_dp if (eval_opt(u).converged and not eval_opt(u).guards_active) else 1e6
    )
    res = minimize(
        obj, u0_c, method="COBYLA", constraints=cons,
        options={"maxiter": 55, "rhobeg": 0.12, "tol": 5e-4},
    )
    r_ev = eval_opt(res.x)
    if (
        r_ev.converged and (not r_ev.guards_active)
        and r_ev.Q_cool >= 1500.0 * 1.001
        and r_ev.dP_branch_w <= 300.0 * 0.999
        and _peak_re(r_ev) <= 2299.0
    ):
        return np.clip(res.x, lo_p, hi_p) * scales_p
    return None


def _run_eps_chain_worker(args: tuple[list[tuple[float, float, np.ndarray]], float, float, StackConfig, HydroConfig]) -> list[tuple[np.ndarray, float]]:
    levels_and_seeds, T_in_md, om_in_md, stack, hydro = args
    scales_p = np.array([0.004, 0.8, 0.35, 1.0])
    lo_p = LOW / scales_p
    hi_p = HIGH / scales_p
    opt_cache: dict[tuple, object] = {}

    def eval_opt(u: np.ndarray):
        u_clip = np.clip(u, lo_p, hi_p)
        key = tuple(np.round(u_clip, 6))
        if key not in opt_cache:
            x = u_clip * scales_p
            opt_cache[key] = solve_stack_bvp(
                H=float(x[0]), L=float(x[1]), r=float(x[2]), u_f=float(x[3]),
                T_in=T_in_md, omega_in=om_in_md,
                stack=stack, hydro=hydro, sat_mode="buck",
                n_cells=25, tol=1e-7, max_iter=150,
            )
        return opt_cache[key]

    x_prev = None
    out_xs: list[tuple[np.ndarray, float]] = []
    for et, margin, seed_x in levels_and_seeds:
        eps_min_target = et + margin
        q_tgt = 1500.0 * 1.003
        dp_tgt = 300.0 * 0.997
        re_tgt = 2295.0
        cons = [
            {"type": "ineq", "fun": lambda u: (eval_opt(u).Q_cool - q_tgt) / 1500.0 if eval_opt(u).converged else -1.0},
            {"type": "ineq", "fun": lambda u: (dp_tgt - eval_opt(u).dP_branch_w) / 300.0 if eval_opt(u).converged else -1.0},
            {"type": "ineq", "fun": lambda u: (re_tgt - _peak_re(eval_opt(u))) / 2300.0 if eval_opt(u).converged else -1.0},
            {"type": "ineq", "fun": lambda u: u[0] - lo_p[0]},
            {"type": "ineq", "fun": lambda u: hi_p[0] - u[0]},
            {"type": "ineq", "fun": lambda u: u[1] - lo_p[1]},
            {"type": "ineq", "fun": lambda u: hi_p[1] - u[1]},
            {"type": "ineq", "fun": lambda u: u[2] - lo_p[2]},
            {"type": "ineq", "fun": lambda u: hi_p[2] - u[2]},
            {"type": "ineq", "fun": lambda u: u[3] - lo_p[3]},
            {"type": "ineq", "fun": lambda u: hi_p[3] - u[3]},
            {"type": "ineq", "fun": lambda u, tgt=eps_min_target: (eval_opt(u).eps_dp - tgt) if eval_opt(u).converged else -1.0},
        ]
        u_start = (x_prev if x_prev is not None else seed_x) / scales_p
        if x_prev is not None:
            r_p = eval_opt(x_prev / scales_p)
            r_s = eval_opt(seed_x / scales_p)
            if (r_p.eps_dp < eps_min_target) or (r_s.eps_dp >= eps_min_target and r_s.N_s < r_p.N_s):
                u_start = seed_x / scales_p

        u_start = np.clip(u_start, lo_p + 1e-3, hi_p - 1e-3)
        res = minimize(
            lambda u: eval_opt(u).N_s * 1e4 if (eval_opt(u).converged and not eval_opt(u).guards_active) else 1e6,
            u_start,
            method="COBYLA",
            constraints=cons,
            options={"maxiter": 45, "rhobeg": 0.08, "tol": 5e-4},
        )
        r_ev = eval_opt(res.x)
        if (
            r_ev.converged and (not r_ev.guards_active)
            and r_ev.Q_cool >= 1500.0 * 1.001
            and r_ev.dP_branch_w <= 300.0 * 0.999
            and _peak_re(r_ev) <= 2299.0
            and r_ev.eps_dp >= eps_min_target - 1e-4
        ):
            x_sol = np.clip(res.x, lo_p, hi_p) * scales_p
            out_xs.append((x_sol, et))
            x_prev = x_sol.copy()
    return out_xs


def _bvp_to_pareto_dict(x: np.ndarray, r_ver, stack: StackConfig) -> dict:
    return {
        "eps_dp": r_ver.eps_dp,
        "eps_wb": r_ver.eps_wb,
        "N_s": r_ver.N_s,
        "S_tot_W_K": r_ver.S_gen_local_tot,
        "S_dT_W_K": r_ver.S_gen_dT,
        "S_dw_W_K": r_ver.S_gen_dw,
        "S_dP_W_K": r_ver.S_gen_dP,
        "Be_th": r_ver.Be_th,
        "phi_m": r_ver.phi_m,
        "Q_cool_W": r_ver.Q_cool,
        "dP_branch_Pa": r_ver.dP_branch_w,
        "W_hyd_W": r_ver.W_hyd,
        "Re_Dh": _peak_re(r_ver),
        "H_mm": float(x[0] * 1000.0),
        "L_m": float(x[1]),
        "r": float(x[2]),
        "u_f": float(x[3]),
        "A_s_m2": stack.A_s(float(x[0]), float(x[1])),
        "max_local_res": max(r_ver.local_residuals.values()),
        "exergy_rel_res_buck_adj": r_ver.exergy_rel_res_buck_adj,
        "guards_active": r_ver.guards_active,
        "energy_rel_res": r_ver.energy_rel_res,
        "entropy_rel_res_raw": r_ver.entropy_rel_res_raw,
        "entropy_rel_res_buck_adj": r_ver.entropy_rel_res_buck_adj,
    }


def _nondominated_sort(pts: list[dict]) -> list[dict]:
    nd = [
        p for p in pts
        if not any(
            (q["eps_dp"] >= p["eps_dp"] and q["N_s"] <= p["N_s"] and (q["eps_dp"] > p["eps_dp"] or q["N_s"] < p["N_s"]))
            for q in pts
        )
    ]
    nd.sort(key=lambda p: p["eps_dp"])
    return list({(p["eps_dp"], p["N_s"]): p for p in nd}.values())


def _hypervolume_2d(pts: list[dict], ref_eps: float, ref_ns: float) -> float:
    """2D hypervolume in (max eps_dp, min N_s) relative to shared worst-corner reference (ref_eps, ref_ns)."""
    if not pts:
        return 0.0
    pts_sorted = sorted(pts, key=lambda p: p["eps_dp"])
    hv = 0.0
    prev_eps = ref_eps
    for p in pts_sorted:
        w = max(0.0, p["eps_dp"] - prev_eps)
        h = max(0.0, ref_ns - p["N_s"])
        hv += w * h
        prev_eps = max(prev_eps, p["eps_dp"])
    return float(hv)


def main() -> int:
    with open(REPO_ROOT / "config" / "phase3_params.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)

    fig_dir = REPO_ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    stack = StackConfig()
    hydro = HydroConfig(mode=cfg["hydrodynamics"]["active_mode"])

    # ------------------------------------------------------------------
    # PART A: 4-Climate Linearization & Optimization Validation (KKT vs BVP)
    # ------------------------------------------------------------------
    Q_reqs = {
        "Hot-Dry": 1800.0,
        "Moderate-Dry": 1500.0,
        "Humid": 800.0,
        "Cool-Dry": 1100.0,
    }
    tasks_a = [
        (cname, cdata, Q_reqs[cname], stack, hydro)
        for cname, cdata in cfg["benchmark_climates"].items()
    ]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        climate_comparisons = list(_resume(ex, _solve_climate_worker, tasks_a))

    for rec in climate_comparisons:
        bvp_opt = rec["bvp_opt"]
        if bvp_opt is None:
            print(f"[Part A] {rec['climate']} no verified BVP candidate")
            continue
        print(
            f"[Part A] {rec['climate']:12s} | KKT H*={rec['kkt_H_mm']:.2f}mm, r*={rec['kkt_r']:.3f}, Be*={rec['kkt_Be_th']:.3f} "
            f"| BVP H*={bvp_opt['H_mm']:.2f}mm, r*={bvp_opt['r']:.3f}, Be*={bvp_opt['Be_th']:.3f}, Q={bvp_opt['Q_cool_W']:.1f}W "
            f"| dT_lin={rec['lin_err_T_sup_K']:.2f}K | S_gap={rec['opt_diff_S_pct']}"
        )

    # ------------------------------------------------------------------
    # PART B: 2D KKT Active-Set Regime Map over (Q_req, dP_max) [Moderate-Dry]
    # ------------------------------------------------------------------
    md = cfg["benchmark_climates"]["Moderate-Dry"]
    Q_map = np.linspace(800.0, 2800.0, 9)
    dP_map = np.linspace(25.0, 265.0, 9)
    regime_code_map = {
        "Regime I (Unconstrained Interior Balance)": 1,
        "Regime II (Fan-Pressure Limited)": 2,
        "Regime III (Laminar-Transition Limited)": 3,
        "Regime IV (Simultaneous Fan + Laminar Corner)": 4,
        "Regime V (Core-Length / Volume Limited)": 5,
        "Regime VI (Box/Geometric Bound Active)": 6,
    }
    Z_reg = np.zeros((len(dP_map), len(Q_map)))
    Z_Be = np.full((len(dP_map), len(Q_map)), np.nan)
    n_map_fallbacks = 0
    map_failures = []
    for j, dPm in enumerate(dP_map):
        for i, Qr in enumerate(Q_map):
            try:
                kr = solve_kkt_level1(
                    KKTParams(
                        T_in_C=md["T_in_C"], omega_in=md["omega_in"],
                        alpha_C=md["alpha_C"], beta_C=md["beta_C"],
                        Q_req=float(Qr), dP_max=float(dPm), L_max=1.2,
                    )
                )
                Z_reg[j, i] = regime_code_map.get(kr.regime, 0)
                Z_Be[j, i] = kr.Be_th
                if kr.is_slsqp_fallback:
                    n_map_fallbacks += 1
            except (RuntimeError, ValueError, ArithmeticError, np.linalg.LinAlgError) as error:
                map_failures.append({"Q_W":float(Qr),"pressure_Pa":float(dPm),"error":str(error)})
                Z_reg[j, i] = 0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)
    im1 = ax1.imshow(
        Z_reg, origin="lower", aspect="auto",
        extent=[Q_map[0], Q_map[-1], dP_map[0], dP_map[-1]],
        cmap="tab10", vmin=0, vmax=6,
    )
    ax1.set_xlabel(r"Required Cooling Capacity $\dot{Q}_{req}$ [W]")
    ax1.set_ylabel(r"Max Branch Pressure Drop $\Delta P_{max}$ [Pa]")
    ax1.set_title("(a) KKT Active-Set Operating Regimes (I–VI)")
    cbar1 = fig.colorbar(im1, ax=ax1, ticks=[0, 1, 2, 3, 4, 5, 6])
    cbar1.ax.set_yticklabels(["Infeas", "I", "II (dP)", "III (Re)", "IV", "V (L)", "VI (Box)"])

    im2 = ax2.imshow(
        Z_Be, origin="lower", aspect="auto",
        extent=[Q_map[0], Q_map[-1], dP_map[0], dP_map[-1]],
        cmap="viridis", vmin=0.4, vmax=0.98,
    )
    ax2.set_xlabel(r"Required Cooling Capacity $\dot{Q}_{req}$ [W]")
    ax2.set_ylabel(r"Max Branch Pressure Drop $\Delta P_{max}$ [Pa]")
    ax2.set_title(r"(b) Optimal Bejan Number $\mathrm{Be}_{th}^*$ Across Design Space")
    fig.colorbar(im2, ax=ax2, label=r"$\mathrm{Be}_{th}^*$ [-]")

    fig.tight_layout()
    fig.savefig(fig_dir / "fig3_kkt_regime_map.pdf")
    fig.savefig(fig_dir / "fig3_kkt_regime_map.png", dpi=300)
    plt.close(fig)

    # ------------------------------------------------------------------
    # PART C: Locked 2-Objective Nonlinear Pareto Front (max eps_dp vs min N_s)
    #         True constrained epsilon-constraint optimizer vs 128-pt Sobol baseline
    #         verified at n_cells=120, tol=1e-13 under EXACT hard constraints
    # ------------------------------------------------------------------
    from scipy.stats import qmc

    T_in_md = md["T_in_C"] + 273.15
    om_in_md = md["omega_in"]
    Q_req_pareto = 1500.0
    dP_max_pareto = 300.0
    Re_max_pareto = 2300.0

    _COST.clear()
    # 1. Baseline 128-point Sobol feasible cloud (parallel)
    sampler = qmc.Sobol(d=4, scramble=True, seed=TRAIN_SEED)
    U_cloud = sampler.random(128)
    lo_c = LOW
    hi_c = HIGH
    X_cloud = lo_c + U_cloud * (hi_c - lo_c)

    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        sobol_raw_res = list(_resume(ex,
            _eval_sobol_worker,
            [(row, T_in_md, om_in_md, stack, hydro) for row in X_cloud],
        ))
    feas_cloud = [r for r in sobol_raw_res if r is not None]

    sobol_nondom_raw = [
        row for row, ep, ns in feas_cloud
        if not any((ep2 >= ep and ns2 <= ns and (ep2 > ep or ns2 < ns)) for _, ep2, ns2 in feas_cloud)
    ]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        sobol_ver_res = list(_resume(ex,
            _verify_pareto_worker,
            [(row, T_in_md, om_in_md, stack, hydro) for row in sobol_nondom_raw],
        ))
    sobol_nondom = _nondominated_sort([r for r in sobol_ver_res if r is not None])
    print(f"[Part C] Sobol initialization: {len(feas_cloud)} feasible / 128, {len(sobol_nondom)} non-dominated (n=120)")

    # 2. Extreme feasible anchors (min N_s, max eps_dp) in parallel across 4 workers
    scales_p = np.array([0.004, 0.8, 0.35, 1.0])
    sobol_min_ns_x = np.array([
        sobol_nondom[0]["H_mm"] / 1000.0, sobol_nondom[0]["L_m"],
        sobol_nondom[0]["r"], sobol_nondom[0]["u_f"],
    ]) if sobol_nondom else np.array([0.005, 0.7, 0.20, 1.4])
    sobol_max_ep_x = np.array([
        sobol_nondom[-1]["H_mm"] / 1000.0, sobol_nondom[-1]["L_m"],
        sobol_nondom[-1]["r"], sobol_nondom[-1]["u_f"],
    ]) if sobol_nondom else np.array([0.0022, 1.20, 0.50, 0.85])

    anchor_tasks = [
        ("min_ns", sobol_min_ns_x / scales_p, T_in_md, om_in_md, stack, hydro),
        ("min_ns", np.array([0.0055, 0.65, 0.16, 1.2]) / scales_p, T_in_md, om_in_md, stack, hydro),
        ("max_ep", sobol_max_ep_x / scales_p, T_in_md, om_in_md, stack, hydro),
        ("max_ep", np.array([0.0018, 1.20, 0.55, 0.65]) / scales_p, T_in_md, om_in_md, stack, hydro),
    ]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        anchor_xs = list(_resume(ex, _solve_anchor_worker, anchor_tasks))

    anchor_ns_cands = [x for x in anchor_xs[:2] if x is not None]
    anchor_ep_cands = [x for x in anchor_xs[2:] if x is not None]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        anchor_vers = list(_resume(ex,
            _verify_pareto_worker,
            [(x, T_in_md, om_in_md, stack, hydro) for x in (anchor_ns_cands + anchor_ep_cands)],
        ))

    verified_candidates: list[dict] = []
    anchor_ns_ver = None
    anchor_ep_ver = None
    for d_v in anchor_vers:
        if d_v is not None:
            verified_candidates.append(d_v)
            if anchor_ns_ver is None or d_v["N_s"] < anchor_ns_ver["N_s"]:
                anchor_ns_ver = d_v
            if anchor_ep_ver is None or d_v["eps_dp"] > anchor_ep_ver["eps_dp"]:
                anchor_ep_ver = d_v

    if anchor_ns_ver is None or anchor_ep_ver is None:
        raise RuntimeError("Failed to find verified Pareto anchor points.")

    print(f"[Part C] Anchors: min_Ns=({anchor_ns_ver['eps_dp']:.3f}, {anchor_ns_ver['N_s']:.5f}) | max_eps=({anchor_ep_ver['eps_dp']:.3f}, {anchor_ep_ver['N_s']:.5f})")

    # 3. 16 evenly spaced epsilon-constraint levels across [eps_dp_min, eps_dp_max] (4 parallel continuation chains)
    eps_targets = np.linspace(anchor_ns_ver["eps_dp"], anchor_ep_ver["eps_dp"], 16)
    x_anchor_ep = np.array([anchor_ep_ver["H_mm"] / 1000.0, anchor_ep_ver["L_m"], anchor_ep_ver["r"], anchor_ep_ver["u_f"]])
    level_entries: list[tuple[float, float, np.ndarray]] = []
    for idx_t in range(len(eps_targets) - 1, -1, -1):
        et = float(eps_targets[idx_t])
        margin = 0.0 if idx_t == len(eps_targets) - 1 else 0.0005
        sobol_elig = [c for c in feas_cloud if c[1] >= et + margin]
        if sobol_elig:
            sobol_elig.sort(key=lambda c: c[2])
            seed_x = sobol_elig[0][0]
        else:
            seed_x = x_anchor_ep
        if idx_t == len(eps_targets) - 1:
            seed_x = x_anchor_ep
        level_entries.append((et, margin, seed_x))

    # Split into 4 contiguous blocks so each worker does warm-start continuation across adjacent levels
    block_size = 4
    chains = [level_entries[i:i + block_size] for i in range(0, len(level_entries), block_size)]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        chain_results = list(_resume(ex,
            _run_eps_chain_worker,
            [(ch, T_in_md, om_in_md, stack, hydro) for ch in chains if ch],
        ))
    all_opt_xs = [x for ch_xs in chain_results for x in ch_xs]
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        ver_results = list(_resume(ex,
            _verify_pareto_worker,
            [(x, T_in_md, om_in_md, stack, hydro) for x, et in all_opt_xs],
        ))
    for d_v, (_, target) in zip(ver_results, all_opt_xs):
        if d_v is not None and d_v["eps_dp"] >= target:
            verified_candidates.append(d_v)

    pareto_pts = _nondominated_sort(verified_candidates)

    if len(pareto_pts) < 3:
        raise RuntimeError("Insufficient certified points for knee selection")
    search_budget = dict(_COST)
    _COST.clear()
    # Fix the reference rule before seeing any independent sample.
    # The zero-effectiveness baseline and the worst training and search N_s
    # define a rectangular region. Clipped points outside it add zero area.
    ref_eps = 0.
    ref_ns = 1.05 * max([p["N_s"] for p in pareto_pts + sobol_nondom])
    # Holdouts are evaluated only after the optimized front is frozen.
    test_fronts = []
    feas_cloud = []
    stats = []
    with ProcessPoolExecutor(max_workers=WORKERS) as ex:
        for seed in TEST_SEEDS:
            rows = LOW + qmc.Sobol(4, scramble=True, seed=seed).random_base2(7) * (HIGH - LOW)
            tasks = [(row, T_in_md, om_in_md, stack, hydro) for row in rows]
            accepted = [r for r in _resume(ex, _verify_pareto_worker, tasks) if r is not None]
            if not accepted:
                raise RuntimeError(f"No eligible designs for holdout {seed}")
            feas_cloud.extend((None, r["eps_dp"], r["N_s"]) for r in accepted)
            test_fronts.append(_nondominated_sort(accepted))
            stats.append({"seed": seed, "draws": len(rows), "accepted": len(accepted)})
    all_test = [p for front in test_fronts for p in front]
    sobol_nondom = _nondominated_sort(all_test)
    hv_eps = _hypervolume_2d(pareto_pts, ref_eps, ref_ns)
    hv_sobol = _hypervolume_2d(sobol_nondom, ref_eps, ref_ns)
    if hv_sobol <= 0:
        raise RuntimeError("Zero reference coverage. No relative hypervolume gain defined.")
    for item, front in zip(stats, test_fronts):
        item["hv"] = _hypervolume_2d(front, ref_eps, ref_ns)
    n_sobol_dom = sum(
        1 for s in sobol_nondom
        if any((p["eps_dp"] >= s["eps_dp"] and p["N_s"] <= s["N_s"] and (p["eps_dp"] > s["eps_dp"] or p["N_s"] < s["N_s"])) for p in pareto_pts)
    )

    # Issue #6: Compute BOTH Utopia-Distance Compromise AND Chord-Distance Knee in normalized [0,1] space
    eps_arr = np.array([p["eps_dp"] for p in pareto_pts])
    ns_arr = np.array([p["N_s"] for p in pareto_pts])
    eps_n = (eps_arr - eps_arr.min()) / max(eps_arr.max() - eps_arr.min(), 1e-12)
    ns_n = (ns_arr - ns_arr.min()) / max(ns_arr.max() - ns_arr.min(), 1e-12)

    utopia_dists = np.sqrt((1.0 - eps_n) ** 2 + ns_n ** 2)
    utopia_idx = int(np.argmin(utopia_dists))

    # Chord perpendicular distance (signed toward utopia (1, 0): eps_n - ns_n)
    vx = eps_n[-1] - eps_n[0]
    vy = ns_n[-1] - ns_n[0]
    chord_len = max(math.hypot(vx, vy), 1e-12)
    chord_perp_dists = np.array([
        (vx * (ns_n[0] - ns_n[i]) - vy * (eps_n[0] - eps_n[i])) / chord_len
        for i in range(len(pareto_pts))
    ])
    # Fallback to abs if curve lies above chord
    if np.max(chord_perp_dists) <= 0.0:
        chord_perp_dists = np.abs(chord_perp_dists)
    max_curv_idx = int(np.argmax(chord_perp_dists))

    # Discrete Menger curvature at interior points
    menger_curv = [0.0] * len(pareto_pts)
    for i in range(1, len(pareto_pts) - 1):
        ax, ay = eps_n[i - 1], ns_n[i - 1]
        bx, by = eps_n[i], ns_n[i]
        cx, cy = eps_n[i + 1], ns_n[i + 1]
        area2 = abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax))
        d1 = math.hypot(bx - ax, by - ay)
        d2 = math.hypot(cx - bx, cy - by)
        d3 = math.hypot(cx - ax, cy - ay)
        denom = d1 * d2 * d3
        menger_curv[i] = float(2.0 * area2 / denom) if denom > 1e-15 else 0.0

    # Save Pareto CSV (keep all original columns + verification columns)
    csv_path = REPO_ROOT / "data" / "phase3_pareto_front.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(pareto_pts[0].keys()))
        writer.writeheader()
        writer.writerows(pareto_pts)

    # Plot Figure 4: 2-Objective Pareto Front (eps_dp vs N_s) + Sobol baseline + Utopia & Max-Curv markers
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.4), dpi=300)
    ax1.scatter(
        [c[1] for c in feas_cloud], [c[2] for c in feas_cloud],
        s=14, color="#d0d0d0", alpha=0.75, zorder=1, label=f"Sobol Feasible Cloud ({len(feas_cloud)} pts)",
    )
    if sobol_nondom:
        ax1.plot(
            [p["eps_dp"] for p in sobol_nondom], [p["N_s"] for p in sobol_nondom],
            "--", color="#7f7f7f", lw=1.4, zorder=2, label=f"Sobol-Only Front ({len(sobol_nondom)} pts)",
        )
    sc = ax1.scatter(
        eps_arr, ns_arr, c=[p["dP_branch_Pa"] for p in pareto_pts],
        cmap="plasma", s=55, zorder=4, label=rf"$\varepsilon$-Constraint Pareto ({len(pareto_pts)} pts)",
    )
    ax1.plot(eps_arr, ns_arr, "-", color="#111111", lw=1.6, zorder=3)
    ax1.scatter(
        [eps_arr[utopia_idx]], [ns_arr[utopia_idx]],
        marker="*", s=240, color="#2ca02c", edgecolor="black", zorder=6,
        label="Utopia-Distance Compromise",
    )
    if max_curv_idx != utopia_idx:
        ax1.scatter(
            [eps_arr[max_curv_idx]], [ns_arr[max_curv_idx]],
            marker="D", s=85, color="#17becf", edgecolor="black", zorder=6,
            label="Chord-Distance Knee",
        )
    ax1.set_xlabel(r"Dew-Point Effectiveness $\varepsilon_{dp}$ [-]")
    ax1.set_ylabel(r"Entropy Generation Number $N_s$ [-]")
    ax1.set_title(r"(a) Constrained $\varepsilon$-Constraint Pareto Front ($\varepsilon_{dp}$ vs. $N_s$)")
    fig.colorbar(sc, ax=ax1, label=r"$\Delta P_{branch,w}$ [Pa]")
    ax1.legend(fontsize=7.2, frameon=True, loc="upper left")
    ax1.grid(alpha=0.3)

    ax2.plot(eps_arr, [p["Be_th"] for p in pareto_pts], "-o", ms=4.5, lw=1.8, color="#1f77b4", label=r"$\mathrm{Be}_{th}$")
    ax2.plot(eps_arr, [p["phi_m"] for p in pareto_pts], "--s", ms=4.5, lw=1.8, color="#ff7f0e", label=r"$\phi_m$")
    ax2.axvline(eps_arr[utopia_idx], color="#2ca02c", ls="-.", lw=1.3, label="Utopia Compromise")
    if max_curv_idx != utopia_idx:
        ax2.axvline(eps_arr[max_curv_idx], color="#17becf", ls=":", lw=1.4, label="Chord-Distance Knee")
    ax2.set_xlabel(r"Dew-Point Effectiveness $\varepsilon_{dp}$ [-]")
    ax2.set_ylabel(r"Dimensionless Second-Law Ratio [-]")
    ax2.set_ylim(0.0, 1.05)
    ax2.set_title(r"(b) Evolution of $(\mathrm{Be}_{th}, \phi_m)$ Along Pareto Front")
    ax2.legend(fontsize=7.5, frameon=True)
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(fig_dir / "fig4_pareto_2obj_epsdp_Ns.pdf")
    fig.savefig(fig_dir / "fig4_pareto_2obj_epsdp_Ns.png", dpi=300)
    plt.close(fig)

    out_json = {
        "stage": "Stage 3 — KKT vs BVP Linearization Audit, 6-Regime Map & Constrained Epsilon-Constraint Pareto Front",
        "level2_be_th_conditional_note": (
            "Be_th* = 0.50 is strictly a Level-2 interior asymptotic theorem under 5 assumptions "
            "(laminar f_F*Re=24 & Nu=7.54, t_w<<H & R_cond<<h_d^-1, C*=1 & (1-psi)N>>1, linearized saturation, "
            "inactive dP_max/Re_max/H bounds). Finite resistance, Buck curvature, C*!=1, and active constraints "
            "can change the transport fraction in either direction."
        ),
        "climate_comparisons": climate_comparisons,
        "regime_map_summary": {
            "grid_shape": [len(dP_map), len(Q_map)],
            "n_slsqp_fallbacks": n_map_fallbacks,
            "failures": map_failures,
        },
        "pareto_summary": {
            "method": "constrained_epsilon_constraint_with_exact_n120_verification",
            "n_nondominated": len(pareto_pts),
            "training_seed": TRAIN_SEED,
            "search_solver_calls_by_cells": search_budget,
            "holdout_solver_calls_by_cells": dict(_COST),
            "hv_reference_rule": "zero effectiveness, 1.05 times maximum Ns over verified training and search fronts",
            "budget_note": "Coverage only. Do not infer solver superiority under unequal budgets.",
            "holdout_stats": stats,
            "holdout_hv_mean": float(np.mean([i["hv"] for i in stats])),
            "holdout_hv_sd": float(np.std([i["hv"] for i in stats], ddof=1)),
            "n_sobol_feasible": len(feas_cloud),
            "n_sobol_nondominated": len(sobol_nondom),
            "sobol_fraction_dominated_by_eps_constraint": float(n_sobol_dom / max(len(sobol_nondom), 1)),
            "hypervolume_ref_point": {"eps_dp_ref": ref_eps, "N_s_ref": ref_ns},
            "hypervolume_eps_constraint": hv_eps,
            "hypervolume_sobol_only": hv_sobol,
            "hypervolume_gain_pct": (100*(hv_eps/hv_sobol-1) if hv_sobol > 0 else None),
            "utopia_compromise_index": utopia_idx,
            "utopia_compromise_point": pareto_pts[utopia_idx],
            "chord_knee_index": max_curv_idx,
            "menger_index": int(np.argmax(menger_curv)),
            "max_curvature_knee_index": max_curv_idx,
            "max_curvature_knee_point": pareto_pts[max_curv_idx],
            "chord_perp_distances": chord_perp_dists.tolist(),
            "menger_curvatures": menger_curv,
            "knee_alias_note": "knee_index and knee_point are backward-compatible aliases for utopia_compromise_index/point.",
            "knee_index": utopia_idx,
            "knee_point": pareto_pts[utopia_idx],
            "min_Ns_point": pareto_pts[0],
            "max_eps_dp_point": pareto_pts[-1],
        },
    }
    with open(REPO_ROOT / "data" / "phase3_kkt_vs_bvp.json", "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2)

    kp_pt = pareto_pts[utopia_idx]
    mc_pt = pareto_pts[max_curv_idx]
    lines = [
        "# گزارش مرحله ۳: اعتبارسنجی بهینه‌سازی KKT در برابر BVP غیرخطی و جبهه پارتوی دوهدفه",
        "# Stage 3 Report: KKT vs. Nonlinear BVP Optimization Audit & Constrained $\\varepsilon$-Constraint Pareto Front",
        "",
        "> **چارچوب شرطی $\\mathrm{Be}_{th}^* = 0.50$ (قضیه سطح ۲):** مقدار $\\mathrm{Be}_{th}^* = 0.50$ منحصراً یک **قضیه مجانبی داخلی سطح ۲** تحت ۵ فرض صریح است (جریان آرام کاملاً توسعه‌یافته $f_F\\mathrm{Re}=24, \\mathrm{Nu}=7.54$؛ دیواره نازک و مقاومت رسانشی ناچیز $t_w\\ll H, R''_{cond}\\ll h_d^{-1}$؛ حد متعادل و NTU بالا $C^*=1, N\\gg 1$؛ خطی‌سازی اشباع؛ و طول ثابت با غیرفعال بودن قیدهای $\\Delta P_{max}, \\mathrm{Re}_{max}$ و کران‌های $H$). در حلگر غیرخطی BVP، مقاومت محدود دیواره، انحنای Buck، عدم تعادل $C^*\\ne 1$ و قیدهای فعال به‌صورت فیزیکی $\\mathrm{Be}_{th}^*$ را تغییر می‌دهند.",
        "",
        "## ۱. ممیزی خطای خطی‌سازی و مقایسه بهینه KKT (`v2.1`) در برابر BVP غیرخطی روی ۴ اقلیم (قیدهای دقیق در `n_cells=120`)",
        "",
        "| اقلیم | $\\dot{Q}_{req}$ (W) | رژیم KKT | $H^*_{KKT}$ (mm) | $H^*_{BVP}$ (mm) | $r^*_{KKT}$ | $r^*_{BVP}$ | $\\mathrm{Be}_{th,BVP}^*$ | $\\dot{Q}_{BVP}$ (W) | خطای خطی‌سازی $T_{sup}$ (K) | شکاف هدف $\\dot{S}_{tot}$ (%) | پسماند انرژی BVP |",
        "| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in climate_comparisons:
        bo = r["bvp_opt"]
        if bo is None:
            lines.append(f"| {r['climate']} | {r['Q_req_W']} | {r['kkt_regime']} | {r['kkt_H_mm']:.2f} | یافت نشد | — | — | — | — | — | — | — |")
            continue
        lines.append(
            f"| **{r['climate']}** | `{r['Q_req_W']:.0f}` | {r['kkt_regime']} | `{r['kkt_H_mm']:.2f}` | `{bo['H_mm']:.2f}` | "
            f"`{r['kkt_r']:.3f}` | `{bo['r']:.3f}` | `{bo['Be_th']:.3f}` | `{bo['Q_cool_W']:.1f}` | `{r['lin_err_T_sup_K']:.2f}` | `{r['opt_diff_S_pct']}` | `{bo['energy_rel_res']:.2e}` |"
        )

    lines.extend([
        "",
        f"## ۲. نقشه ۶ رژیم KKT (`9x9` روی `Moderate-Dry`): تعداد fallback SLSQP = `{n_map_fallbacks}/81`",
        "",
        "## ۳. جبهه پارتوی دوهدفه قفل‌شده با روش مقید $\\varepsilon$-Constraint ($\\max\\,\\varepsilon_{dp}$ در برابر $\\min\\,N_s$؛ اقلیم `Moderate-Dry`)",
        "",
        f"- **تعداد نقاط نامغلوب تاییدشده در `n_cells=120, tol=1e-13`:** `{len(pareto_pts)}` (ذخیره‌شده در `data/phase3_pareto_front.csv` با قیدهای سخت دقیق $\\dot{{Q}}_{{cool}} \\ge 1500\\,\\mathrm{{W}},\\; \\Delta P_{{branch,w}} \\le 300\\,\\mathrm{{Pa}},\\; \\mathrm{{Re}}_{{D_h}} \\le 2300$).",
        f"- **مقایسه ابر پایه سوبول (`3 × 128` نقطه):** جبهه سوبول `{len(sobol_nondom)}` نقطه داشت که `{n_sobol_dom}/{len(sobol_nondom)}` (`{100.0*n_sobol_dom/max(len(sobol_nondom),1):.1f}%`) از آن‌ها توسط جبهه $\\varepsilon$-Constraint مغلوب شد؛ ابرحجم (Hypervolume): `HV_eps = {hv_eps:.4e}` در برابر `HV_Sobol = {hv_sobol:.4e}` (`{out_json['pareto_summary']['hypervolume_gain_pct']:.2f}%`).",
        f"- **راه‌حل مصالحه کمترین فاصله تا اتوپیا (Normalized Utopia-Distance Compromise, `idx={utopia_idx}`):** $\\varepsilon_{{dp}} = {kp_pt['eps_dp']:.3f}$، $N_s = {kp_pt['N_s']:.5f}$، $\\mathrm{{Be}}_{{th}} = {kp_pt['Be_th']:.3f}$، $\\phi_m = {kp_pt['phi_m']:.3f}$، $H = {kp_pt['H_mm']:.2f}\\,\\mathrm{{mm}}$، $L = {kp_pt['L_m']:.2f}\\,\\mathrm{{m}}$، $r = {kp_pt['r']:.3f}$، $u_f = {kp_pt['u_f']:.2f}\\,\\mathrm{{m/s}}$، $\\Delta P_{{branch,w}} = {kp_pt['dP_branch_Pa']:.1f}\\,\\mathrm{{Pa}}$.",
        f"- **نقطه زانویی بیشینه فاصله عمودی از وتر (Chord-Distance Knee, `idx={max_curv_idx}`):** $\\varepsilon_{{dp}} = {mc_pt['eps_dp']:.3f}$، $N_s = {mc_pt['N_s']:.5f}$، $\\mathrm{{Be}}_{{th}} = {mc_pt['Be_th']:.3f}$، $H = {mc_pt['H_mm']:.2f}\\,\\mathrm{{mm}}$، $L = {mc_pt['L_m']:.2f}\\,\\mathrm{{m}}$، $r = {mc_pt['r']:.3f}$، $u_f = {mc_pt['u_f']:.2f}\\,\\mathrm{{m/s}}$.",
        "- شکل‌های برداری تولیدشده: `figures/fig3_kkt_regime_map.{pdf,png}` و `figures/fig4_pareto_2obj_epsdp_Ns.{pdf,png}`.",
        "",
    ])
    with open(REPO_ROOT / "data" / "phase3_kkt_vs_bvp.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(
        f"Stage 3 complete! {len(pareto_pts)} epsilon-constraint Pareto pts "
        f"(HV gain={out_json['pareto_summary']['hypervolume_gain_pct']:+.2f}%, "
        f"Sobol dominated={n_sobol_dom}/{len(sobol_nondom)}); "
        f"Utopia Compromise: eps_dp={kp_pt['eps_dp']:.3f}, N_s={kp_pt['N_s']:.5f}, Be_th={kp_pt['Be_th']:.3f}; "
        f"Chord-Distance Knee: eps_dp={mc_pt['eps_dp']:.3f}, N_s={mc_pt['N_s']:.5f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
