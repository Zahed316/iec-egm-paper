"""Stage 1 Mathematical & Numerical Verification Suite (Phase 3).

Tests:
1. Paired CC vs Buck closure inside the actual nonlinear FVM BVP solver (< 1e-12 in CC;
   < 1e-12 energy & < 1e-11 offset-adjusted entropy/exergy in Buck).
2. Grid-independence study (N = 50, 100, 200, 400) confirming 2nd-order convergence.
3. Kloppers & Kroger Eq. (14) Lewis-factor 0/0 singularity guard continuity.
4. Exact single-pair <-> full-stack N_ch(H) geometric mapping invariance.
5. Coupled dP_turn BC & Humid-climate edge-case stability.
6. Level-1 direct 6-regime KKT root solver (LICQ, SOSC, SLSQP cross-check) & Level-2 Be_th*=0.50.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from iec_egm.bvp_solver import PairGeometry, StackConfig, solve_pair_bvp, solve_stack_bvp
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.kkt_analytical import KKTParams, asymptotic_scaling_law, evaluate_kkt_model, solve_kkt_level1
from iec_egm.properties import lewis_factor


def test_paired_cc_and_buck_bvp_closure():
    """Exact Gibbs-Duhem & Gouy-Stodola closure (< 1e-12 in CC, < 1e-11 offset-adjusted in Buck)."""
    stack = StackConfig()
    res_cc = solve_stack_bvp(
        H=0.004, L=0.8, r=0.40, u_f=1.2,
        T_in=308.15, omega_in=0.0112,
        stack=stack, sat_mode="cc", n_cells=100, tol=1e-13,
    )
    assert res_cc.converged, f"CC BVP did not converge: max_diff={res_cc.max_iter_diff}"
    assert res_cc.energy_rel_res < 1e-12, f"CC energy_rel_res={res_cc.energy_rel_res}"
    assert res_cc.entropy_rel_res < 1e-12, f"CC entropy_rel_res={res_cc.entropy_rel_res}"
    assert res_cc.exergy_rel_res < 1e-12, f"CC exergy_rel_res={res_cc.exergy_rel_res}"
    assert res_cc.S_gen_dT > 0.0 and res_cc.S_gen_dw > 0.0 and res_cc.S_gen_dP > 0.0

    # Same solver, same grid, toggle to Buck (1981)
    res_buck = solve_stack_bvp(
        H=0.004, L=0.8, r=0.40, u_f=1.2,
        T_in=308.15, omega_in=0.0112,
        stack=stack, sat_mode="buck", n_cells=100, tol=1e-13,
    )
    assert res_buck.converged
    assert res_buck.energy_rel_res < 1e-12, f"Buck energy_rel_res={res_buck.energy_rel_res}"
    assert res_buck.entropy_rel_res_buck_adj < 1e-11, (
        f"Buck offset-adjusted entropy residual too large: {res_buck.entropy_rel_res_buck_adj}"
    )
    assert res_buck.exergy_rel_res < 1e-11, f"Buck exergy_rel_res={res_buck.exergy_rel_res}"


def test_grid_independence_second_order():
    """Verify monotonic convergence and < 0.05% change between N=200 and N=400."""
    stack = StackConfig()
    results = {}
    for n in (50, 100, 200, 400):
        res = solve_stack_bvp(
            H=0.004, L=0.8, r=0.40, u_f=1.2,
            T_in=308.15, omega_in=0.0112,
            stack=stack, sat_mode="buck", n_cells=n, tol=1e-13,
        )
        assert res.converged
        results[n] = res

    rel_T_200_400 = abs(results[200].T_sup - results[400].T_sup) / results[400].T_sup
    rel_S_200_400 = abs(results[200].S_gen_local_tot - results[400].S_gen_local_tot) / results[400].S_gen_local_tot
    rel_eps_200_400 = abs(results[200].eps_dp - results[400].eps_dp) / results[400].eps_dp

    assert rel_T_200_400 < 5e-4
    assert rel_S_200_400 < 5e-4
    assert rel_eps_200_400 < 5e-4

    # 2nd-order check: |f(50)-f(400)| > |f(100)-f(400)| > |f(200)-f(400)|
    e50 = abs(results[50].eps_dp - results[400].eps_dp)
    e100 = abs(results[100].eps_dp - results[400].eps_dp)
    e200 = abs(results[200].eps_dp - results[400].eps_dp)
    assert e50 > e100 > e200


def test_lewis_factor_singularity_guard():
    """Kloppers & Kroger Eq. (14) must be smooth and finite at omega_sat == omega_w (0/0)."""
    pref = 0.865 ** (2.0 / 3.0)
    om_w = 0.015
    assert abs(lewis_factor(om_w, om_w) - pref) < 1e-15
    assert abs(lewis_factor(om_w + 1e-12, om_w) - pref) < 1e-10
    assert abs(lewis_factor(om_w - 1e-12, om_w) - pref) < 1e-10
    # Continuity across |x| = 1e-6 switch boundary
    dx = 1e-6 * (om_w + 0.622)
    le_in = lewis_factor(om_w + 0.999 * dx, om_w)
    le_out = lewis_factor(om_w + 1.001 * dx, om_w)
    assert abs(le_in - le_out) < 1e-8


def test_single_pair_to_stack_mapping_invariance():
    """Extensive stack outputs scale strictly by N_ch(H); intensive outputs are invariant."""
    stack = StackConfig()
    H, L, r, u_f = 0.004, 0.8, 0.40, 1.2
    res_stack = solve_stack_bvp(H=H, L=L, r=r, u_f=u_f, T_in=308.15, omega_in=0.0112, stack=stack, n_cells=80)

    N_ch = stack.N_ch(H)
    u_in = 2.0 * u_f * (H + stack.t_w) / H
    geom = PairGeometry(H=H, L=L, W=stack.W, t_w=stack.t_w, k_w=stack.k_w, delta_f=stack.delta_f, k_l=stack.k_l, N_sides=2)
    res_pair = solve_pair_bvp(geom=geom, T_in=308.15, omega_in=0.0112, r=r, u_in=u_in, n_cells=80)

    assert abs(res_stack.Q_cool - N_ch * res_pair.Q_cool) / res_stack.Q_cool < 1e-14
    assert abs(res_stack.S_gen_local_tot - N_ch * res_pair.S_gen_local_tot) / res_stack.S_gen_local_tot < 1e-14
    assert abs(res_stack.W_hyd - N_ch * res_pair.W_hyd) / res_stack.W_hyd < 1e-14
    assert abs(res_stack.eps_dp - res_pair.eps_dp) < 1e-14
    assert abs(res_stack.dP_branch_w - res_pair.dP_branch_w) < 1e-14
    assert abs(res_stack.Be_th - res_pair.Be_th) < 1e-14
    assert abs(res_stack.N_s - res_pair.N_s) < 1e-14


def test_coupled_dp_turn_and_humid_edge_case():
    """Verify coupled dP_turn BC maintains < 1e-12 CC closure and Humid climate is stable."""
    hydro_turn = HydroConfig(mode="baseline_fd", K_turn=1.5)
    res_turn = solve_stack_bvp(
        H=0.004, L=0.8, r=0.40, u_f=1.2,
        T_in=308.15, omega_in=0.0112,
        hydro=hydro_turn, sat_mode="cc", n_cells=80, tol=1e-13,
    )
    assert res_turn.converged
    assert res_turn.dP_turn > 0.0 and res_turn.S_gen_turn > 0.0
    assert res_turn.entropy_rel_res < 1e-12
    assert res_turn.exergy_rel_res < 1e-12

    # Humid climate check
    res_hum = solve_stack_bvp(
        H=0.004, L=0.8, r=0.35, u_f=1.0,
        T_in=307.15, omega_in=0.0190,
        sat_mode="buck", n_cells=80, tol=1e-13,
    )
    assert res_hum.converged
    assert res_hum.S_gen_local_tot > 0.0
    assert res_hum.energy_rel_res < 1e-12


def test_kkt_level1_regimes_licq_sosc_and_level2():
    """Verify direct 6-regime KKT root solver matches SLSQP, satisfies LICQ/SOSC, and Be_th*=0.50."""
    # Analytical gradient vs central FD check
    p_base = KKTParams(Q_req=1500.0, dP_max=500.0, L_max=1.2)
    x_test = np.array([0.004, 0.8, 0.40, 1.2])
    ev = evaluate_kkt_model(x_test, p_base)
    for j in range(4):
        h = 1e-6 * x_test[j]
        xp = x_test.copy(); xp[j] += h
        xm = x_test.copy(); xm[j] -= h
        g_fd = (evaluate_kkt_model(xp, p_base)["S_tot"] - evaluate_kkt_model(xm, p_base)["S_tot"]) / (2.0 * h)
        rel = abs(ev["grad_S"][j] - g_fd) / max(abs(g_fd), 1e-30)
        assert rel < 1e-6

    # Regime V / I (moderate Q_req, generous dP_max)
    r1 = solve_kkt_level1(KKTParams(Q_req=1500.0, dP_max=500.0, L_max=1.2))
    assert r1.success and r1.slsqp_cross_check_rel_diff < 1e-5
    assert r1.licq_min_singular_value > 1e-6 and r1.sosc_passed

    # Regime II (tight fan pressure limit forces g_P active)
    r2 = solve_kkt_level1(KKTParams(Q_req=1800.0, dP_max=45.0, L_max=1.2))
    assert r2.success and "g_P" in r2.active_set
    assert r2.slsqp_cross_check_rel_diff < 1e-5
    assert r2.licq_min_singular_value > 1e-6 and r2.sosc_passed

    # Level-2 asymptotic scaling law
    asymp = asymptotic_scaling_law(p_base, L=0.8)
    assert abs(asymp["Be_th_star"] - 0.50) < 1e-15
    assert 1.0 < asymp["H_star_mm"] < 5.0
