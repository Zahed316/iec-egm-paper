#!/usr/bin/env python3
"""Tier 2: Post-Optimality 4E Assessment, Scenario Audit & Converged Global Sobol Sensitivity.

Implements Red Line #4, PHASE2_MATHEMATICAL_MODEL.md Section 8, and Review Issues #4, #9, #11:
1. Evaluates every point on the verified 2-objective Pareto front (data/phase3_pareto_front.csv)
   under Bare-Core Baseline (dP_ext=0 Pa, W_aux=0 W), Realistic Packaged Unit (dP_ext=80 Pa, W_aux=15 W),
   and High-Static Ducted Unit (dP_ext=150 Pa, W_aux=25 W).
2. Evaluates a 3x3 Water-Stressed / Arid Tariff & Vapor-Compression Chiller (COP_vc=3.0) comparison
   matrix at the Compromise/Knee optimum.
3. Univariate OAT sensitivity over (T_in, RH_in, H, L, r, u_f) and +/-50% economic/emission parameters.
4. Parallelized Global Sobol sensitivity (Saltelli/Jansen raw unclamped estimators + B=1000 95%
   bootstrap CIs) across convergence ladder N_base in (16, 64, 256, 512) plus 3-seed Spearman
   rank-stability check at N_base = 256 across seeds (42, 137, 2026).
5. Generates publication-ready vector figures (PDF + PNG 300 DPI) in figures/.
"""

from __future__ import annotations

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import argparse
import hashlib
import csv
import json
from multiprocessing import Pool
import sys
import time
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import qmc, spearmanr

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from iec_egm.bvp_solver import BVPResult, StackConfig, solve_stack_bvp
from iec_egm.sensitivity import checked_sample
from iec_egm.screening import failures, numerical_failures, dry_peak_rh
from iec_egm.kkt_analytical import KKTParams
from iec_egm.four_e import evaluate_common_service, FourEConfig, evaluate_four_e, evaluate_vc_chiller_reference
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.properties import omega_from_pv, p_v_sat

VAR_NAMES = ["T_in_C", "RH_in", "H_mm", "L_m", "r", "u_f"]
VAR_LABELS = [r"$T_{in}$", r"$\mathrm{RH}_{in}$", r"$H$", r"$L$", r"$r$", r"$u_f$"]
SOBOL_LO = np.array([28.0, 0.15, 1.5, 0.2, 0.15, 0.2], dtype=float)
SOBOL_HI = np.array([42.0, 0.50, 12.0, 1.2, 0.70, 4.0], dtype=float)

# Worker globals initialized once per Pool process
_W_STACK: StackConfig | None = None
_W_HYDRO: HydroConfig | None = None
_W_FOUR_E: FourEConfig | None = None


def _init_worker(stack: StackConfig, hydro: HydroConfig, four_e_cfg: FourEConfig) -> None:
    global _W_STACK, _W_HYDRO, _W_FOUR_E
    _W_STACK = stack
    _W_HYDRO = hydro
    _W_FOUR_E = four_e_cfg


def _pareto_worker(args: tuple[float, float, float, float, float, float]) -> tuple[BVPResult, float]:
    assert _W_STACK is not None and _W_HYDRO is not None
    H_m, L_m, r, u_f, T_in_K, om_in = args
    res = solve_stack_bvp(
        H=H_m,
        L=L_m,
        r=r,
        u_f=u_f,
        T_in=T_in_K,
        omega_in=om_in,
        stack=_W_STACK,
        hydro=_W_HYDRO,
        sat_mode="buck",
        n_cells=120,
        tol=1e-13,
    )
    return res, _W_STACK.A_s(H_m, L_m)


def _oat_worker(p: dict[str, float]) -> tuple[BVPResult, float]:
    assert _W_STACK is not None and _W_HYDRO is not None
    T_K = p["T_in_C"] + 273.15
    om = omega_from_pv(p["RH_in"] * p_v_sat(T_K, sat_mode="buck"), _W_STACK.P_in)
    H_m = p["H_mm"] / 1000.0
    res = solve_stack_bvp(
        H=H_m,
        L=p["L_m"],
        r=p["r"],
        u_f=p["u_f"],
        T_in=T_K,
        omega_in=om,
        stack=_W_STACK,
        hydro=_W_HYDRO,
        sat_mode="buck",
        n_cells=40,
        tol=1e-13,
    )
    return res, _W_STACK.A_s(H_m, p["L_m"])


def _clean(res):
    return not numerical_failures(res)


def _sobol_worker(row: np.ndarray) -> tuple[bool, bool, float, float, float, bool]:
    assert _W_STACK is not None and _W_HYDRO is not None and _W_FOUR_E is not None
    H_m, L_m = float(row[2])/1000, float(row[3])
    res = checked_sample(row, _W_STACK, _W_HYDRO)
    if not _clean(res):
        return False, bool(res.guards_active), float("nan"), float("nan"), float("nan"), False
    fe = evaluate_four_e(res, _W_STACK.A_s(H_m, L_m), _W_FOUR_E)
    inside = (0 <= max(res.Re_d_max, res.Re_w_max) <= KKTParams().Re_max
              and dry_peak_rh(res) <= 1)
    return True, False, float(fe["N_s"]), float(fe["Be_th"]), float(fe["UCC_USD_kWh"]), inside


def _evaluate_sobol_sample_pool(
    pool: Pool,
    N_base: int,
    seed: int,
    cache_dir: Path | None = None,
) -> dict[str, Any]:
    """Generate scrambled Sobol matrices (A, B, AB_0..d-1) and evaluate all N_base*(d+2) points."""
    d_dim = len(VAR_NAMES)
    cache_path = cache_dir / f"sobol_seed{seed}_N{N_base}.npz" if cache_dir is not None else None
    if cache_path is not None and cache_path.exists():
        z = np.load(cache_path)
        if (
            "domain" in z and int(z["seed"]) == seed
            and int(z["N_base"]) == N_base
            and np.allclose(z["lo"], SOBOL_LO)
            and np.allclose(z["hi"], SOBOL_HI)
        ):
            print(f"  [cache hit] Loaded {cache_path.name} ({N_base * (d_dim + 2)} BVP evals)", flush=True)
            return {
                "seed": seed,
                "N_base": N_base,
                "elapsed_s": float(z["elapsed_s"]),
                "conv": z["conv"],
                "guards": z["guards"],
                "domain": z["domain"],
                "N_s": z["N_s"],
                "Be_th": z["Be_th"],
                "UCC": z["UCC"],
            }

    sampler = qmc.Sobol(d=2 * d_dim, scramble=True, seed=seed)
    U = sampler.random(N_base)
    A = SOBOL_LO + U[:, :d_dim] * (SOBOL_HI - SOBOL_LO)
    B = SOBOL_LO + U[:, d_dim:] * (SOBOL_HI - SOBOL_LO)

    blocks = [A, B]
    for i in range(d_dim):
        AB_i = A.copy()
        AB_i[:, i] = B[:, i]
        blocks.append(AB_i)

    all_X = np.vstack(blocks)
    t0 = time.perf_counter()
    results = []
    for start in range(0, len(all_X), 32):
        part = cache_dir / f"{seed}_{N_base}_{start}.npy" if cache_dir else None
        if part and part.exists():
            batch = np.load(part, allow_pickle=False)
        else:
            batch = pool.map(_sobol_worker, all_X[start:start+32], chunksize=2)
            if part:
                part.parent.mkdir(parents=True, exist_ok=True)
                tmp = part.with_suffix(f".{os.getpid()}.tmp")
                with tmp.open("wb") as handle:
                    np.save(handle, np.asarray(batch, dtype=float))
                tmp.replace(part)
        results.extend(batch)
    elapsed = time.perf_counter() - t0

    n_blocks = d_dim + 2
    conv_mat = np.array([r[0] for r in results], dtype=bool).reshape(n_blocks, N_base)
    guard_mat = np.array([r[1] for r in results], dtype=bool).reshape(n_blocks, N_base)
    domain_mat = np.array([r[5] for r in results], dtype=bool).reshape(n_blocks, N_base)
    ns_mat = np.array([r[2] for r in results], dtype=float).reshape(n_blocks, N_base)
    be_mat = np.array([r[3] for r in results], dtype=float).reshape(n_blocks, N_base)
    ucc_mat = np.array([r[4] for r in results], dtype=float).reshape(n_blocks, N_base)

    if cache_path is not None:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_cache = cache_path.with_suffix(f".{os.getpid()}.npz")
        np.savez_compressed(
            tmp_cache,
            seed=np.array(seed),
            N_base=np.array(N_base),
            elapsed_s=np.array(elapsed),
            lo=SOBOL_LO,
            hi=SOBOL_HI,
            conv=conv_mat,
            guards=guard_mat,
            domain=domain_mat,
            N_s=ns_mat,
            Be_th=be_mat,
            UCC=ucc_mat,
        )
        tmp_cache.replace(cache_path)

    return {
        "seed": seed,
        "N_base": N_base,
        "elapsed_s": elapsed,
        "conv": conv_mat,
        "guards": guard_mat,
        "domain": domain_mat,
        "N_s": ns_mat,
        "Be_th": be_mat,
        "UCC": ucc_mat,
    }


def _compute_sobol_stats_for_slice(
    raw_eval: dict[str, Any],
    N_sub: int,
    n_boot: int = 1000,
    boot_seed: int = 12345,
) -> dict[str, Any]:
    """Compute unclamped Saltelli/Jansen Sobol indices & 95% bootstrap CIs on the first N_sub rows."""
    d_dim = len(VAR_NAMES)
    conv_sub = raw_eval["conv"][:, :N_sub]
    guard_sub = raw_eval["guards"][:, :N_sub]

    total_evals = int(conv_sub.size)
    n_unconverged = int(np.sum(~conv_sub))
    n_guards_active = int(np.sum(guard_sub))

    # Row-wise validity mask (exclude row only if any block failed or triggered guards)
    valid_rows = np.all(conv_sub & (~guard_sub), axis=0)
    n_valid_rows = int(np.sum(valid_rows))
    if n_valid_rows != N_sub:
        raise RuntimeError(f"Invalid Sobol blocks: {N_sub-n_valid_rows} of {N_sub}. No selective deletion.")
    domain = raw_eval.get("domain")
    if domain is None or domain[:, :N_sub].shape != conv_sub.shape or not domain[:, :N_sub].all():
        raise RuntimeError("Physical domain unverified or exceeded. Withholding Sobol rankings.")
    if n_valid_rows < 4:
        raise RuntimeError(f"Insufficient valid Sobol rows ({n_valid_rows}/{N_sub}) for seed={raw_eval['seed']}.")

    rng = np.random.default_rng(boot_seed)
    boot_idx = rng.integers(0, n_valid_rows, size=(n_boot, n_valid_rows))

    metrics_out: dict[str, Any] = {}
    for metric_key in ("N_s", "Be_th", "UCC"):
        mat = raw_eval[metric_key][:, :N_sub][:, valid_rows]
        fA = mat[0]
        fB = mat[1]
        fAB_list = [mat[2 + i] for i in range(d_dim)]

        var_y = float(np.var(np.concatenate([fA, fB]), ddof=1))
        var_y = max(var_y, 1e-30)

        # Vectorized bootstrap pooled variance across all B=1000 resamples
        fA_b = fA[boot_idx]  # (n_boot, n_valid_rows)
        fB_b = fB[boot_idx]
        var_b = np.var(np.concatenate([fA_b, fB_b], axis=1), axis=1, ddof=1)
        var_b = np.maximum(var_b, 1e-30)

        S1_raw = np.empty(d_dim, dtype=float)
        ST_raw = np.empty(d_dim, dtype=float)
        S1_ci = []
        ST_ci = []
        S1_hw = np.empty(d_dim, dtype=float)
        ST_hw = np.empty(d_dim, dtype=float)

        for i in range(d_dim):
            fAB = fAB_list[i]
            # Unclamped Saltelli (2010) / Jansen (1999) estimators
            S1_raw[i] = float(np.mean(fB * (fAB - fA))) / var_y
            ST_raw[i] = 0.5 * float(np.mean((fA - fAB) ** 2)) / var_y

            fAB_b = fAB[boot_idx]
            S1_samples = np.mean(fB_b * (fAB_b - fA_b), axis=1) / var_b
            ST_samples = 0.5 * np.mean((fA_b - fAB_b) ** 2, axis=1) / var_b

            s1_lo, s1_hi = float(np.percentile(S1_samples, 2.5)), float(np.percentile(S1_samples, 97.5))
            st_lo, st_hi = float(np.percentile(ST_samples, 2.5)), float(np.percentile(ST_samples, 97.5))
            S1_ci.append([s1_lo, s1_hi])
            ST_ci.append([st_lo, st_hi])
            S1_hw[i] = 0.5 * (s1_hi - s1_lo)
            ST_hw[i] = 0.5 * (st_hi - st_lo)

        metrics_out[metric_key] = {
            "var_y": var_y,
            "S1_raw": S1_raw.tolist(),
            "ST_raw": ST_raw.tolist(),
            "S1_ci_95": S1_ci,
            "ST_ci_95": ST_ci,
            "S1_ci_half_width": S1_hw.tolist(),
            "ST_ci_half_width": ST_hw.tolist(),
        }

    return {
        "N_base": N_sub,
        "total_bvp_evals": total_evals,
        "n_unconverged": n_unconverged,
        "n_guards_active": n_guards_active,
        "n_valid_rows": n_valid_rows,
        "n_bootstrap": n_boot,
        "bootstrap_seed": boot_seed,
        "metrics": metrics_out,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Tier-2 4E scenarios & global Sobol sensitivity.")
    parser.add_argument(
        "--only-seeds",
        type=int,
        nargs="+",
        default=None,
        help="Optional pre-compute mode: only evaluate & cache Sobol batches for the given seeds (e.g. 42 or 137 2026).",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable Sobol .npz cache and force fresh BVP evaluation.",
    )
    args = parser.parse_args()

    cache_dir = None if args.no_cache else (REPO_ROOT / "data" / ".sobol_cache")

    if cache_dir:
        signature = hashlib.sha256()
        for file in [Path(__file__), REPO_ROOT / "config/phase3_params.json",
                     *sorted((REPO_ROOT / "src/iec_egm").glob("*.py"))]:
            signature.update(file.read_bytes())
        signature.update(np.__version__.encode())
        cache_dir /= signature.hexdigest()[:20]

    with open(REPO_ROOT / "config" / "phase3_params.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)

    fig_dir = REPO_ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    stack = StackConfig()
    hydro = HydroConfig(mode=cfg["hydrodynamics"]["active_mode"])
    e_raw = cfg["tier2_4e_baseline"]
    pkg_scenarios = cfg["packaged_unit_parasitic_scenarios"]
    econ_scenarios = cfg["economic_water_energy_scenarios"]
    vc_ref_cfg = econ_scenarios["vc_chiller_reference"]

    base_four_e_kwargs = dict(
        eta_fan=e_raw["eta_fan"],
        eta_motor=e_raw["eta_motor"],
        COP_vc_ref=e_raw["COP_vc_ref"],
        tau_op_hr_yr=e_raw["tau_op_hr_yr"],
        EF_CO2_kg_kWh=e_raw["EF_CO2_kg_kWh"],
        discount_rate_i=e_raw["discount_rate_i"],
        lifetime_n_yr=e_raw["lifetime_n_yr"],
        CEPCI_base_2017=e_raw["CEPCI_base_2017"],
        CEPCI_target_2024=e_raw["CEPCI_target_2024"],
        c_hx_USD_m2_base=e_raw["c_hx_USD_m2_base"],
        c_fan_USD_W_base=e_raw["c_fan_USD_W_base"],
        c_fixed_USD_base=e_raw["c_fixed_USD_base"],
        om_fraction=e_raw["om_fraction"],
        tariff_elec_USD_kWh=e_raw["tariff_elec_USD_kWh"],
        tariff_water_USD_m3=e_raw["tariff_water_USD_m3"],
        c_vc_USD_kW_2024=vc_ref_cfg["c_vc_USD_kW_2024"],
        om_vc_fraction=vc_ref_cfg["om_vc_fraction"],
    )

    cfg_core = FourEConfig(
        **base_four_e_kwargs,
        dP_ext_Pa=pkg_scenarios["bare_core_baseline"]["dP_ext_Pa"],
        W_aux_W=pkg_scenarios["bare_core_baseline"]["W_aux_W"],
        K_minor_ext_sum=pkg_scenarios["bare_core_baseline"]["K_minor_ext_sum"],
    )
    cfg_pkg = FourEConfig(
        **base_four_e_kwargs,
        dP_ext_Pa=pkg_scenarios["realistic_packaged_unit"]["dP_ext_Pa"],
        W_aux_W=pkg_scenarios["realistic_packaged_unit"]["W_aux_W"],
        K_minor_ext_sum=pkg_scenarios["realistic_packaged_unit"]["K_minor_ext_sum"],
    )
    cfg_duct = FourEConfig(
        **base_four_e_kwargs,
        dP_ext_Pa=pkg_scenarios["high_static_ducted_unit"]["dP_ext_Pa"],
        W_aux_W=pkg_scenarios["high_static_ducted_unit"]["W_aux_W"],
        K_minor_ext_sum=pkg_scenarios["high_static_ducted_unit"]["K_minor_ext_sum"],
    )

    n_workers = max(1, min(4, int(os.getenv("IEC_WORKERS", "2")), os.cpu_count() or 1))

    if args.only_seeds is not None:
        with Pool(processes=n_workers, initializer=_init_worker, initargs=(stack, hydro, cfg_pkg)) as pool:
            for sd in args.only_seeds:
                n_b = 512 if sd == 42 else 256
                print(f"Pre-computing Sobol batch seed={sd}, N_base={n_b} ({n_b * 8} evals) on {n_workers} workers...", flush=True)
                raw = _evaluate_sobol_sample_pool(pool, N_base=n_b, seed=sd, cache_dir=cache_dir)
                print(f"  Finished seed={sd} in {raw['elapsed_s']:.1f}s (unconv={int(np.sum(~raw['conv']))}, guards={int(np.sum(raw['guards']))})", flush=True)
        return 0

    md = cfg["benchmark_climates"]["Moderate-Dry"]
    T_in_md = md["T_in_C"] + 273.15
    om_in_md = md["omega_in"]

    with Pool(processes=n_workers, initializer=_init_worker, initargs=(stack, hydro, cfg_pkg)) as pool:
        # ------------------------------------------------------------------
        # 1. Post-Optimality 4E Evaluation Along the Verified Pareto Front
        # ------------------------------------------------------------------
        with open(REPO_ROOT / "data" / "phase3_pareto_front.csv", "r", encoding="utf-8") as f:
            pareto_inputs = list(csv.DictReader(f))

        pareto_tasks = [
            (float(r["H_mm"]) / 1000.0, float(r["L_m"]), float(r["r"]), float(r["u_f"]), T_in_md, om_in_md)
            for r in pareto_inputs
        ]
        t_p0 = time.perf_counter()
        pareto_bvp_results = pool.map(_pareto_worker, pareto_tasks, chunksize=1)
        print(f"Evaluated {len(pareto_bvp_results)} Pareto points (n_cells=120) in {time.perf_counter() - t_p0:.1f}s", flush=True)

        pareto_4e_rows: list[dict[str, float]] = []
        for row, (res, A_s) in zip(pareto_inputs, pareto_bvp_results):
            x = [float(row["H_mm"])/1000, float(row["L_m"]), float(row["r"]), float(row["u_f"])]
            if failures(x, res, 1500):
                raise RuntimeError(
                    f"Pareto point failed clean convergence: H={row['H_mm']}, converged={res.converged}, guards={res.guards_active}"
                )
            fe_core = evaluate_four_e(res, A_s, cfg_core)
            fe_pkg = evaluate_four_e(res, A_s, cfg_pkg)
            fe_duct = evaluate_four_e(res, A_s, cfg_duct)

            combined = dict(fe_core)
            shared = evaluate_common_service(res, A_s, 1500., cfg_pkg)
            combined.update({"shared_" + k: v for k,v in shared.items()})
            combined.update({
                "H_mm": float(row["H_mm"]),
                "L_m": float(row["L_m"]),
                "r": float(row["r"]),
                "u_f": float(row["u_f"]),
                "dP_branch_Pa": res.dP_branch_w,
                # Realistic packaged-unit scenario (80 Pa, 15 W)
                "W_hyd_ext_pkg_W": fe_pkg["W_hyd_ext_W"],
                "W_elec_sys_pkg_W": fe_pkg["W_elec_sys_W"],
                "COP_e_sys_pkg": fe_pkg["COP_e_sys"],
                "eta_ex_pkg": fe_pkg["eta_ex"],
                "cv_sys_exergy_rel_res_pkg": fe_pkg["cv_sys_exergy_rel_res"],
                "dM_CO2_ann_pkg_kg_yr": fe_pkg["dM_CO2_ann_kg_yr"],
                "C_inv_2024_pkg_USD": fe_pkg["C_inv_2024_USD"],
                "C_tot_ann_pkg_USD_yr": fe_pkg["C_tot_ann_USD_yr"],
                "UCC_pkg_USD_kWh": fe_pkg["UCC_USD_kWh"],
                # High-static ducted scenario (150 Pa, 25 W)
                "W_hyd_ext_duct_W": fe_duct["W_hyd_ext_W"],
                "W_elec_sys_duct_W": fe_duct["W_elec_sys_W"],
                "COP_e_sys_duct": fe_duct["COP_e_sys"],
                "eta_ex_duct": fe_duct["eta_ex"],
                "cv_sys_exergy_rel_res_duct": fe_duct["cv_sys_exergy_rel_res"],
                "dM_CO2_ann_duct_kg_yr": fe_duct["dM_CO2_ann_kg_yr"],
                "C_inv_2024_duct_USD": fe_duct["C_inv_2024_USD"],
                "C_tot_ann_duct_USD_yr": fe_duct["C_tot_ann_USD_yr"],
                "UCC_duct_USD_kWh": fe_duct["UCC_USD_kWh"],
            })
            pareto_4e_rows.append(combined)

        csv_4e_path = REPO_ROOT / "data" / "phase3_pareto_4e.csv"
        with open(csv_4e_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(pareto_4e_rows[0].keys()))
            w.writeheader()
            w.writerows(pareto_4e_rows)

        # Identify knee index from phase3_kkt_vs_bvp.json
        with open(REPO_ROOT / "data" / "phase3_kkt_vs_bvp.json", "r", encoding="utf-8") as f:
            s3 = json.load(f)
        summary = s3["pareto_summary"]
        knee_idx = summary["max_curvature_knee_index"]
        if not 0 <= knee_idx < len(pareto_inputs) or any(
            float(pareto_inputs[knee_idx][k]) != float(summary["max_curvature_knee_point"][k])
            for k in ("H_mm", "L_m", "r", "u_f")
        ):
            raise ValueError("Front and knee metadata do not match")
        knee = pareto_4e_rows[knee_idx]
        knee_res, knee_As = pareto_bvp_results[knee_idx]

        # ------------------------------------------------------------------
        # 1b. Water-Stressed / Arid Tariff & Chiller Comparison Matrix at Knee
        # ------------------------------------------------------------------
        tariff_matrix = []
        for tw in econ_scenarios["tariff_water_USD_m3_grid"]:
            for te in econ_scenarios["tariff_elec_USD_kWh_grid"]:
                c_core_t = FourEConfig(**{**cfg_core.__dict__, "tariff_water_USD_m3": tw, "tariff_elec_USD_kWh": te})
                c_pkg_t = FourEConfig(**{**cfg_pkg.__dict__, "tariff_water_USD_m3": tw, "tariff_elec_USD_kWh": te})
                c_duct_t = FourEConfig(**{**cfg_duct.__dict__, "tariff_water_USD_m3": tw, "tariff_elec_USD_kWh": te})

                o_core_t = evaluate_common_service(knee_res, knee_As, 1500., c_core_t)
                o_pkg_t = evaluate_common_service(knee_res, knee_As, 1500., c_pkg_t)
                o_duct_t = evaluate_common_service(knee_res, knee_As, 1500., c_duct_t)
                vc_t = evaluate_vc_chiller_reference(1500., c_pkg_t)

                ucc_pkg = o_pkg_t["UCC_iec_USD_kWh"]
                ucc_vc_op = float(vc_t["UCC_vc_op_USD_kWh"])
                ucc_vc_tot = float(vc_t["UCC_vc_tot_USD_kWh"])
                tariff_matrix.append({
                    "tariff_water_USD_m3": float(tw),
                    "tariff_elec_USD_kWh": float(te),
                    "UCC_core_USD_kWh": o_core_t["UCC_iec_USD_kWh"],
                    "UCC_pkg_USD_kWh": ucc_pkg,
                    "UCC_duct_USD_kWh": o_duct_t["UCC_iec_USD_kWh"],
                    "UCC_vc_op_USD_kWh": ucc_vc_op,
                    "UCC_vc_tot_USD_kWh": ucc_vc_tot,
                    "pkg_minus_vc_op_USD_kWh": ucc_pkg - ucc_vc_op,
                    "pkg_minus_vc_tot_USD_kWh": ucc_pkg - ucc_vc_tot,
                    "pkg_vs_vc_op_ratio": ucc_pkg / max(ucc_vc_op, 1e-12),
                    "pkg_vs_vc_tot_ratio": ucc_pkg / max(ucc_vc_tot, 1e-12),
                })

        knee_vc_baseline = evaluate_vc_chiller_reference(knee_res.Q_cool, cfg_pkg)

        # ------------------------------------------------------------------
        # Figure 5: 4E Pillars Along the Pareto Front (Bare-Core vs Packaged)
        # ------------------------------------------------------------------
        eps_p = [r["eps_dp"] for r in pareto_4e_rows]
        fig, axes = plt.subplots(2, 2, figsize=(11.0, 7.8), dpi=300)

        axes[0, 0].plot(eps_p, [r["COP_e_core"] for r in pareto_4e_rows], "-o", ms=4.5, color="#1f77b4", lw=1.8, label=r"Bare Core $\mathrm{COP}_{e,core}$ (0 Pa, 0 W)")
        axes[0, 0].plot(eps_p, [r["COP_e_sys_pkg"] for r in pareto_4e_rows], "--s", ms=4.5, color="#ff7f0e", lw=1.8, label=r"Packaged Unit $\mathrm{COP}_{e,sys}$ (80 Pa, 15 W)")
        axes[0, 0].plot(eps_p, [r["COP_e_sys_duct"] for r in pareto_4e_rows], ":^", ms=4.0, color="#8c564b", lw=1.5, label=r"High-Static $\mathrm{COP}_{e,sys}$ (150 Pa, 25 W)")
        axes[0, 0].axvline(knee["eps_dp"], color="#2ca02c", ls="-.", lw=1.2)
        axes[0, 0].annotate(
            f"Knee:\nCore={knee['COP_e_core']:.1f}\nPkg={knee['COP_e_sys_pkg']:.1f}",
            xy=(knee["eps_dp"], knee["COP_e_sys_pkg"]),
            xytext=(0.845, 78.0),
            fontsize=7.5,
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#aaaaaa", alpha=0.9),
            arrowprops=dict(arrowstyle="->", color="#555555", lw=0.8),
        )
        axes[0, 0].set_ylabel(r"Electrical $\mathrm{COP}_e$ [-]")
        axes[0, 0].set_title(r"(a) Energy: Bare-Core vs. Packaged $\mathrm{COP}_e$ vs. $\varepsilon_{dp}$")
        axes[0, 0].legend(fontsize=7.3, loc="upper right")
        axes[0, 0].grid(alpha=0.3)

        axes[0, 1].plot(eps_p, [r["eta_ex"] * 100.0 for r in pareto_4e_rows], "-o", ms=4.5, color="#9467bd", lw=1.8, label="Bare Core")
        axes[0, 1].plot(eps_p, [r["eta_ex_pkg"] * 100.0 for r in pareto_4e_rows], "--s", ms=4.5, color="#ff7f0e", lw=1.6, label="Packaged Unit (80 Pa, 15 W)")
        axes[0, 1].axvline(knee["eps_dp"], color="#2ca02c", ls="-.", lw=1.2)
        axes[0, 1].set_ylabel(r"Exergy Efficiency $\eta_{ex}$ [%]")
        axes[0, 1].set_title(r"(b) Exergy: Second-Law Efficiency $\eta_{ex}$ vs. $\varepsilon_{dp}$")
        axes[0, 1].legend(fontsize=7.5)
        axes[0, 1].grid(alpha=0.3)

        axes[1, 0].plot(eps_p, [r["dM_CO2_ann_kg_yr"] for r in pareto_4e_rows], "-^", ms=4.5, color="#2ca02c", lw=1.8, label="Bare Core")
        axes[1, 0].plot(eps_p, [r["dM_CO2_ann_pkg_kg_yr"] for r in pareto_4e_rows], "--s", ms=4.5, color="#ff7f0e", lw=1.6, label="Packaged Unit (80 Pa, 15 W)")
        axes[1, 0].axvline(knee["eps_dp"], color="#2ca02c", ls="-.", lw=1.2)
        axes[1, 0].set_xlabel(r"Dew-Point Effectiveness $\varepsilon_{dp}$ [-]")
        axes[1, 0].set_ylabel(r"Annual $\mathrm{CO_2}$ Mitigation [kg/yr]")
        axes[1, 0].set_title(r"(c) Environmental: $\Delta\dot{m}_{\mathrm{CO_2},ann}$ vs. $\varepsilon_{dp}$")
        axes[1, 0].legend(fontsize=7.5)
        axes[1, 0].grid(alpha=0.3)

        axes[1, 1].plot(eps_p, [r["UCC_USD_kWh"] for r in pareto_4e_rows], "-d", ms=4.5, color="#d62728", lw=1.8, label="IEC Bare Core")
        axes[1, 1].plot(eps_p, [r["UCC_pkg_USD_kWh"] for r in pareto_4e_rows], "--s", ms=4.5, color="#ff7f0e", lw=1.6, label="IEC Packaged Unit (80 Pa, 15 W)")
        axes[1, 1].axhline(float(knee_vc_baseline["UCC_vc_tot_USD_kWh"]), color="#444444", ls=":", lw=1.3, label=f"Ref. VC Chiller Tot ({knee_vc_baseline['UCC_vc_tot_USD_kWh']:.3f})")
        axes[1, 1].axvline(knee["eps_dp"], color="#2ca02c", ls="-.", lw=1.2, label="Knee Optimum")
        axes[1, 1].set_xlabel(r"Dew-Point Effectiveness $\varepsilon_{dp}$ [-]")
        axes[1, 1].set_ylabel(r"Unit Cost of Cooling UCC [2024 USD/kWh]")
        axes[1, 1].set_title(r"(d) Economic: CEPCI-Normalized UCC vs. $\varepsilon_{dp}$")
        axes[1, 1].legend(fontsize=7.2, loc="upper left")
        axes[1, 1].grid(alpha=0.3)

        fig.tight_layout()
        fig.savefig(fig_dir / "fig5_4e_pareto_pillars.pdf")
        fig.savefig(fig_dir / "fig5_4e_pareto_pillars.png", dpi=300)
        plt.close(fig)

        # ------------------------------------------------------------------
        # 2. Univariate OAT Sensitivity Over (T_in, RH_in, H, L, r, u_f) + Economic +/-50%
        # ------------------------------------------------------------------
        base_phys = {
            "T_in_C": 35.0,
            "RH_in": 0.3185,
            "H_mm": knee["H_mm"],
            "L_m": knee["L_m"],
            "r": knee["r"],
            "u_f": knee["u_f"],
        }
        oat_perturb = {
            "T_in_C": (30.0, 40.0),
            "RH_in": (0.20, 0.45),
            "H_mm": (max(1.5, base_phys["H_mm"] * 0.8), base_phys["H_mm"] * 1.2),
            "L_m": (max(0.25, base_phys["L_m"] * 0.8), min(1.2, base_phys["L_m"] * 1.2)),
            "r": (max(0.18, base_phys["r"] * 0.8), min(0.65, base_phys["r"] * 1.2)),
            "u_f": (max(0.3, base_phys["u_f"] * 0.8), base_phys["u_f"] * 1.2),
        }
        oat_keys = list(oat_perturb.keys())
        oat_pts = []
        for k in oat_keys:
            v_lo, v_hi = oat_perturb[k]
            p_lo = dict(base_phys); p_lo[k] = v_lo
            p_hi = dict(base_phys); p_hi[k] = v_hi
            oat_pts.extend([p_lo, p_hi])

        oat_bvps = pool.map(_oat_worker, oat_pts, chunksize=1)
        oat_results: dict[str, Any] = {}
        for idx_k, k in enumerate(oat_keys):
            v_lo, v_hi = oat_perturb[k]
            res_lo, As_lo = oat_bvps[2 * idx_k]
            res_hi, As_hi = oat_bvps[2 * idx_k + 1]
            if not (_clean(res_lo) and _clean(res_hi)):
                raise RuntimeError(f"Invalid OAT pair for {k}")
            o_lo = evaluate_four_e(res_lo, As_lo, cfg_core)
            o_hi = evaluate_four_e(res_hi, As_hi, cfg_core)
            o_lo_pkg = evaluate_four_e(res_lo, As_lo, cfg_pkg)
            o_hi_pkg = evaluate_four_e(res_hi, As_hi, cfg_pkg)
            oat_results[k] = {
                "lo_val": v_lo,
                "hi_val": v_hi,
                "N_s_lo": o_lo["N_s"], "N_s_hi": o_hi["N_s"],
                "Be_th_lo": o_lo["Be_th"], "Be_th_hi": o_hi["Be_th"],
                "COP_e_core_lo": o_lo["COP_e_core"], "COP_e_core_hi": o_hi["COP_e_core"],
                "COP_e_sys_pkg_lo": o_lo_pkg["COP_e_sys"], "COP_e_sys_pkg_hi": o_hi_pkg["COP_e_sys"],
                "UCC_lo": o_lo["UCC_USD_kWh"], "UCC_hi": o_hi["UCC_USD_kWh"],
                "UCC_pkg_lo": o_lo_pkg["UCC_USD_kWh"], "UCC_pkg_hi": o_hi_pkg["UCC_USD_kWh"],
                "CO2_lo": o_lo["dM_CO2_ann_kg_yr"], "CO2_hi": o_hi["dM_CO2_ann_kg_yr"],
                "CO2_pkg_lo": o_lo_pkg["dM_CO2_ann_kg_yr"], "CO2_pkg_hi": o_hi_pkg["dM_CO2_ann_kg_yr"],
            }

        # Economic +/-50% sensitivity on UCC & CO2 (both bare-core and packaged-unit)
        econ_oat: dict[str, Any] = {}
        for field in ("tariff_elec_USD_kWh", "tariff_water_USD_m3", "EF_CO2_kg_kWh", "CEPCI_target_2024"):
            base_val = getattr(cfg_core, field)
            c_lo = FourEConfig(**{**cfg_core.__dict__, field: base_val * 0.5})
            c_hi = FourEConfig(**{**cfg_core.__dict__, field: base_val * 1.5})
            c_lo_pkg = FourEConfig(**{**cfg_pkg.__dict__, field: base_val * 0.5})
            c_hi_pkg = FourEConfig(**{**cfg_pkg.__dict__, field: base_val * 1.5})
            if not (_clean(res_lo) and _clean(res_hi)):
                raise RuntimeError(f"Invalid OAT pair for {k}")
            o_lo = evaluate_four_e(knee_res, knee_As, c_lo)
            o_hi = evaluate_four_e(knee_res, knee_As, c_hi)
            o_lo_pkg = evaluate_four_e(knee_res, knee_As, c_lo_pkg)
            o_hi_pkg = evaluate_four_e(knee_res, knee_As, c_hi_pkg)
            econ_oat[field] = {
                "UCC_lo": o_lo["UCC_USD_kWh"], "UCC_hi": o_hi["UCC_USD_kWh"],
                "UCC_pkg_lo": o_lo_pkg["UCC_USD_kWh"], "UCC_pkg_hi": o_hi_pkg["UCC_USD_kWh"],
                "CO2_lo": o_lo["dM_CO2_ann_kg_yr"], "CO2_hi": o_hi["dM_CO2_ann_kg_yr"],
                "CO2_pkg_lo": o_lo_pkg["dM_CO2_ann_kg_yr"], "CO2_pkg_hi": o_hi_pkg["dM_CO2_ann_kg_yr"],
            }

        # ------------------------------------------------------------------
        # 3. Parallelized Global Sobol Sensitivity: Convergence Ladder & Multi-Seed Stability
        # ------------------------------------------------------------------
        d_dim = len(VAR_NAMES)
        ladder_N = (16, 64, 256, 512)
        extra_seeds = (137, 2026)

        print(f"Processing Sobol convergence ladder N_base={ladder_N} + seeds (42, 137, 2026) on {n_workers} workers...", flush=True)
        raw_seed42 = _evaluate_sobol_sample_pool(pool, N_base=512, seed=42, cache_dir=cache_dir)
        print(f"  seed=42, N_base=512 (4096 evals) ready ({raw_seed42['elapsed_s']:.1f}s compute)", flush=True)

        convergence_ladder: dict[str, Any] = {}
        for N_sub in ladder_N:
            stats = _compute_sobol_stats_for_slice(raw_seed42, N_sub=N_sub, n_boot=1000, boot_seed=12345)
            convergence_ladder[str(N_sub)] = stats
            print(
                f"  Ladder N_base={N_sub:3d} ({stats['total_bvp_evals']:4d} evals): "
                f"unconv={stats['n_unconverged']}, guards={stats['n_guards_active']}, "
                f"max ST_hw(N_s)={max(stats['metrics']['N_s']['ST_ci_half_width']):.4f}",
                flush=True,
            )

        seed_evals_256: dict[int, dict[str, Any]] = {42: convergence_ladder["256"]}
        for sd in extra_seeds:
            raw_sd = _evaluate_sobol_sample_pool(pool, N_base=256, seed=sd, cache_dir=cache_dir)
            print(f"  seed={sd}, N_base=256 (2048 evals) ready ({raw_sd['elapsed_s']:.1f}s compute)", flush=True)
            seed_evals_256[sd] = _compute_sobol_stats_for_slice(raw_sd, N_sub=256, n_boot=1000, boot_seed=12345)

    # Multi-seed Spearman rank correlation on ST across seeds (42, 137, 2026) at N_base = 256
    seed_list = (42, 137, 2026)
    seed_pairs = ((42, 137), (42, 2026), (137, 2026))
    spearman_stability: dict[str, Any] = {}
    for metric_key in ("N_s", "Be_th", "UCC"):
        pair_rhos = {}
        rhos_vals = []
        for s_a, s_b in seed_pairs:
            st_a = seed_evals_256[s_a]["metrics"][metric_key]["ST_raw"]
            st_b = seed_evals_256[s_b]["metrics"][metric_key]["ST_raw"]
            rho, pval = spearmanr(st_a, st_b)
            pair_rhos[f"{s_a}_vs_{s_b}"] = {"spearman_rho": float(rho), "p_value": float(pval)}
            rhos_vals.append(float(rho))
        spearman_stability[metric_key] = {
            "pairwise": pair_rhos,
            "min_spearman_rho": min(rhos_vals),
            "mean_spearman_rho": float(np.mean(rhos_vals)),
        }

    # Converged N_base = 512 stats for Figure 6
    sobol_512 = convergence_ladder["512"]
    assert sobol_512["n_unconverged"] == 0, f"Unexpected unconverged Sobol points: {sobol_512['n_unconverged']}"

    # ------------------------------------------------------------------
    # Figure 6: Converged N_base = 512 Raw Sobol Indices with 95% Bootstrap CIs
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.4), dpi=300)
    xpos = np.arange(d_dim)
    w_bar = 0.36

    for ax, metric_key, title in [
        (axes[0], "N_s", r"(a) Sobol Indices for $N_s$"),
        (axes[1], "Be_th", r"(b) Sobol Indices for $\mathrm{Be}_{th}$"),
        (axes[2], "UCC", r"(c) Sobol Indices for $\mathrm{UCC}$"),
    ]:
        m = sobol_512["metrics"][metric_key]
        S1 = np.array(m["S1_raw"], dtype=float)
        ST = np.array(m["ST_raw"], dtype=float)
        S1_ci = np.array(m["S1_ci_95"], dtype=float)
        ST_ci = np.array(m["ST_ci_95"], dtype=float)

        S1_err = np.vstack([np.maximum(0.0, S1 - S1_ci[:, 0]), np.maximum(0.0, S1_ci[:, 1] - S1)])
        ST_err = np.vstack([np.maximum(0.0, ST - ST_ci[:, 0]), np.maximum(0.0, ST_ci[:, 1] - ST)])

        ax.bar(
            xpos - w_bar / 2, S1, width=w_bar, yerr=S1_err, capsize=3.0,
            error_kw={"elinewidth": 1.0, "ecolor": "#0d3b66"},
            label=r"First-Order $S_i$ (raw)", color="#1f77b4", alpha=0.9,
        )
        ax.bar(
            xpos + w_bar / 2, ST, width=w_bar, yerr=ST_err, capsize=3.0,
            error_kw={"elinewidth": 1.0, "ecolor": "#8f3b00"},
            label=r"Total-Order $S_{Ti}$ (raw)", color="#ff7f0e", alpha=0.9,
        )
        ax.axhline(0.0, color="black", lw=0.8)
        ax.set_xticks(xpos)
        ax.set_xticklabels(VAR_LABELS, fontsize=9)

        y_lo = min(0.0, float(np.min(S1_ci[:, 0])), float(np.min(ST_ci[:, 0])))
        y_hi = max(1.0, float(np.max(S1_ci[:, 1])), float(np.max(ST_ci[:, 1])))
        ax.set_ylim(y_lo - 0.04 if y_lo < -1e-4 else -0.03, y_hi + 0.06)
        ax.set_title(title, fontsize=10.5)
        ax.grid(axis="y", alpha=0.3)
        ax.legend(fontsize=7.5, loc="upper right")

    axes[0].set_ylabel("Unclamped Sobol Index [-]")
    fig.suptitle(
        r"Global Sobol Sensitivity ($N_{base}=512$, $4{,}096$ BVP runs, 95% Bootstrap CI, $B=1{,}000$)",
        fontsize=11,
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(fig_dir / "fig6_sobol_sensitivity_4e.pdf", bbox_inches="tight")
    fig.savefig(fig_dir / "fig6_sobol_sensitivity_4e.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # Save Structured JSON & Bilingual Report
    # ------------------------------------------------------------------
    out_json = {
        "stage": "Tier 2 — Post-Optimality 4E Scenarios, Chiller/Tariff Audit & Converged Global Sobol Sensitivity",
        "region_baseline": e_raw["region"],
        "knee_index": knee_idx,
        "knee_4e": knee,
        "knee_vc_chiller_reference": knee_vc_baseline,
        "water_energy_tariff_matrix": tariff_matrix,
        "oat_physical": oat_results,
        "oat_economic_pm50pct": econ_oat,
        "sobol_global": {
            "N_base": 512,
            "total_bvp_evals": sobol_512["total_bvp_evals"],
            "n_unconverged": sobol_512["n_unconverged"],
            "n_guards_active": sobol_512["n_guards_active"],
            "n_valid_rows": sobol_512["n_valid_rows"],
            "n_bootstrap": 1000,
            "bootstrap_seed": 12345,
            "variables": VAR_NAMES,
            "UCC_scenario": "packaged",
            "domain": "input box, not feasibility-conditioned",
            "bounds_lo": SOBOL_LO.tolist(),
            "bounds_hi": SOBOL_HI.tolist(),
            "N_s": {
                "S1": sobol_512["metrics"]["N_s"]["S1_raw"],
                "ST": sobol_512["metrics"]["N_s"]["ST_raw"],
                **sobol_512["metrics"]["N_s"],
            },
            "Be_th": {
                "S1": sobol_512["metrics"]["Be_th"]["S1_raw"],
                "ST": sobol_512["metrics"]["Be_th"]["ST_raw"],
                **sobol_512["metrics"]["Be_th"],
            },
            "UCC": {
                "S1": sobol_512["metrics"]["UCC"]["S1_raw"],
                "ST": sobol_512["metrics"]["UCC"]["ST_raw"],
                **sobol_512["metrics"]["UCC"],
            },
            "convergence_ladder": convergence_ladder,
            "multi_seed_N256": {
                "seeds": list(seed_list),
                "per_seed": {str(sd): seed_evals_256[sd] for sd in seed_list},
                "spearman_rank_stability": spearman_stability,
            },
        },
    }
    with open(REPO_ROOT / "data" / "phase3_4e_sensitivity.json", "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2)

    lines = [
        "# گزارش لایه ۲: ارزیابی چندهدفه 4E (هسته ناب در برابر واحد پکیج‌شده)، ماتریس تعرفه آب/برق و همگرایی آماری سوبول",
        "# Tier-2 Report: Scenario-Based 4E Assessment, Chiller/Tariff Matrix & Converged Sobol Sensitivity",
        "",
        f"- **مبنای اقتصادی/زیست‌محیطی:** `{e_raw['region']}` (`ASSUMED_BASELINE_SENSITIVITY_SWEPT` با جاروب `±50%`؛ همگن‌سازی `CEPCI` به `2024 USD`).",
        f"- **سناریوهای تلفات پارازیتیک (`ASSUMED_SCENARIO_BASELINE`):** هسته ناب (`0 Pa, 0 W`)؛ واحد پکیج‌شده واقع‌گرایانه (`80 Pa, 15 W`)؛ واحد کانالی با استاتیک بالا (`150 Pa, 25 W`).",
        "",
        f"## ۱. مقایسه شاخص‌های 4E در نقطه زانویی جبهه پارتو (`knee_index = {knee_idx}` — `Moderate-Dry`, $Q_{{cool}}={knee['Q_cool_W']:.1f}\\,\\mathrm{{W}}$)",
        "",
        "| سناریو | $\\dot{W}_{elec}$ [W] | $\\mathrm{COP}_e$ [-] | $\\eta_{ex}$ [%] | $\\Delta\\dot{m}_{\\mathrm{CO_2},ann}$ [kg/yr] | $\\mathrm{UCC}$ [2024 USD/kWh] |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
        f"| **Bare Core (`0 Pa, 0 W`)** | `{knee['W_fan_elec_core_W']:.2f}` | `{knee['COP_e_core']:.1f}` | `{knee['eta_ex']*100:.2f}%` | `{knee['dM_CO2_ann_kg_yr']:.1f}` | `{knee['UCC_USD_kWh']:.4f}` |",
        f"| **Packaged Unit (`80 Pa, 15 W`)** | `{knee['W_elec_sys_pkg_W']:.2f}` | `{knee['COP_e_sys_pkg']:.1f}` | `{knee['eta_ex_pkg']*100:.2f}%` | `{knee['dM_CO2_ann_pkg_kg_yr']:.1f}` | `{knee['UCC_pkg_USD_kWh']:.4f}` |",
        f"| **High-Static Ducted (`150 Pa, 25 W`)** | `{knee['W_elec_sys_duct_W']:.2f}` | `{knee['COP_e_sys_duct']:.1f}` | `{knee['eta_ex_duct']*100:.2f}%` | `{knee['dM_CO2_ann_duct_kg_yr']:.1f}` | `{knee['UCC_duct_USD_kWh']:.4f}` |",
        f"| **Ref. VC Chiller (`COP_vc=3.0`)** | `{knee_vc_baseline['W_vc_elec_W']:.2f}` | `{knee_vc_baseline['COP_vc_ref']:.1f}` | `—` | `0.0 (baseline)` | `{knee_vc_baseline['UCC_vc_op_USD_kWh']:.4f}` (op) / `{knee_vc_baseline['UCC_vc_tot_USD_kWh']:.4f}` (tot) |",
        "",
        "## ۲. ماتریس تعرفه آب تنش‌دار / برق در نقطه زانویی و مقایسه مستقیم با چیلر تراکمی مرجع",
        "",
        "| `tariff_water` [USD/m³] | `tariff_elec` [USD/kWh] | `UCC_core` | `UCC_pkg (80Pa,15W)` | `UCC_duct (150Pa,25W)` | `UCC_vc,op` | `UCC_vc,tot` | `UCC_pkg / UCC_vc,tot` |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for row in tariff_matrix:
        lines.append(
            f"| `{row['tariff_water_USD_m3']:.2f}` | `{row['tariff_elec_USD_kWh']:.2f}` | "
            f"`{row['UCC_core_USD_kWh']:.4f}` | `{row['UCC_pkg_USD_kWh']:.4f}` | "
            f"`{row['UCC_duct_USD_kWh']:.4f}` | `{row['UCC_vc_op_USD_kWh']:.4f}` | "
            f"`{row['UCC_vc_tot_USD_kWh']:.4f}` | `{row['pkg_vs_vc_tot_ratio']:.2f}×` |"
        )

    lines.extend([
        "",
        "## ۳. نردبان همگرایی سوبول (`N_base = 16, 64, 256, 512`) و بازه‌های اطمینان ۹۵٪ بوت‌استرپ (`B = 1,000`)",
        "",
        "| $N_{base}$ | کل اجراهای BVP | `n_unconverged` | `n_guards_active` | بیشینه نیم‌پهنای CI 95% ($S_{Ti}(N_s)$) | بیشینه نیم‌پهنای CI 95% ($S_{Ti}(\\mathrm{Be}_{th})$) | بیشینه نیم‌پهنای CI 95% ($S_{Ti}(\\mathrm{UCC})$) |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for N_sub in ladder_N:
        st = convergence_ladder[str(N_sub)]
        lines.append(
            f"| `{N_sub}` | `{st['total_bvp_evals']}` | `{st['n_unconverged']}` | `{st['n_guards_active']}` | "
            f"`{max(st['metrics']['N_s']['ST_ci_half_width']):.4f}` | "
            f"`{max(st['metrics']['Be_th']['ST_ci_half_width']):.4f}` | "
            f"`{max(st['metrics']['UCC']['ST_ci_half_width']):.4f}` |"
        )

    lines.extend([
        "",
        "## ۴. شاخص‌های همگراشده سوبول بدون برش (`N_base = 512`, `4,096` اجرای BVP، بازه اطمینان ۹۵٪)",
        "",
        "| متغیر | $S_i(N_s)$ [95% CI] | $S_{Ti}(N_s)$ [95% CI] | $S_{Ti}(\\mathrm{Be}_{th})$ [95% CI] | $S_{Ti}(\\mathrm{UCC})$ [95% CI] |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for i, vn in enumerate(VAR_NAMES):
        m_ns = sobol_512["metrics"]["N_s"]
        m_be = sobol_512["metrics"]["Be_th"]
        m_uc = sobol_512["metrics"]["UCC"]
        lines.append(
            f"| `{vn}` | `{m_ns['S1_raw'][i]:.3f}` `[{m_ns['S1_ci_95'][i][0]:.3f}, {m_ns['S1_ci_95'][i][1]:.3f}]` | "
            f"`{m_ns['ST_raw'][i]:.3f}` `[{m_ns['ST_ci_95'][i][0]:.3f}, {m_ns['ST_ci_95'][i][1]:.3f}]` | "
            f"`{m_be['ST_raw'][i]:.3f}` `[{m_be['ST_ci_95'][i][0]:.3f}, {m_be['ST_ci_95'][i][1]:.3f}]` | "
            f"`{m_uc['ST_raw'][i]:.3f}` `[{m_uc['ST_ci_95'][i][0]:.3f}, {m_uc['ST_ci_95'][i][1]:.3f}]` |"
        )

    lines.extend([
        "",
        "## ۵. پایداری رتبه‌بندی چندبذره (`seeds = 42, 137, 2026` در `N_base = 256` — ضریب همبستگی رتبه‌ای اسپیرمن)",
        "",
        "| خروجی | جفت `42 vs 137` | جفت `42 vs 2026` | جفت `137 vs 2026` | کمینه $\\rho_s$ | میانگین $\\rho_s$ |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for mk in ("N_s", "Be_th", "UCC"):
        sp = spearman_stability[mk]
        pw = sp["pairwise"]
        lines.append(
            f"| `{mk}` | `{pw['42_vs_137']['spearman_rho']:.4f}` | "
            f"`{pw['42_vs_2026']['spearman_rho']:.4f}` | "
            f"`{pw['137_vs_2026']['spearman_rho']:.4f}` | "
            f"`{sp['min_spearman_rho']:.4f}` | `{sp['mean_spearman_rho']:.4f}` |"
        )

    lines.extend([
        "",
        "## ۶. حساسیت اقتصادی `±50%` روی $\\mathrm{UCC}$ و $\\mathrm{CO_2}$ (هسته ناب در برابر واحد پکیج‌شده)",
        "",
        "| پارامتر اقتصادی/زیست‌محیطی | `UCC_core (-50% / +50%)` | `UCC_pkg (-50% / +50%)` | `dM_CO2_pkg (-50% / +50%)` |",
        "| :--- | :---: | :---: | :---: |",
    ])
    for k, v in econ_oat.items():
        lines.append(
            f"| `{k}` | `{v['UCC_lo']:.4f}` / `{v['UCC_hi']:.4f}` | "
            f"`{v['UCC_pkg_lo']:.4f}` / `{v['UCC_pkg_hi']:.4f}` | "
            f"`{v['CO2_pkg_lo']:.1f}` / `{v['CO2_pkg_hi']:.1f}` |"
        )

    lines.extend([
        "",
        "- داده‌های کامل: `data/phase3_pareto_4e.csv` و `data/phase3_4e_sensitivity.json`.",
        "- شکل‌های برداری تراز Q1: `figures/fig5_4e_pareto_pillars.{pdf,png}` و `figures/fig6_sobol_sensitivity_4e.{pdf,png}`.",
        "",
    ])
    with open(REPO_ROOT / "data" / "phase3_4e_sensitivity_report.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(
        f"Tier 2 4E & Sobol complete! Knee: COP_e_core={knee['COP_e_core']:.1f}, "
        f"COP_e_sys_pkg={knee['COP_e_sys_pkg']:.1f}, COP_e_sys_duct={knee['COP_e_sys_duct']:.1f}, "
        f"UCC_core={knee['UCC_USD_kWh']:.4f}, UCC_pkg={knee['UCC_pkg_USD_kWh']:.4f}, "
        f"Spearman min rho(N_s/Be_th/UCC)=({spearman_stability['N_s']['min_spearman_rho']:.3f}, "
        f"{spearman_stability['Be_th']['min_spearman_rho']:.3f}, "
        f"{spearman_stability['UCC']['min_spearman_rho']:.3f})",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
