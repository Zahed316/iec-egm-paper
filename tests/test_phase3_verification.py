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

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from iec_egm import run_grid_convergence_study as exported_grid_study
from iec_egm.bvp_solver import (
    PairGeometry,
    StackConfig,
    run_grid_convergence_study,
    solve_pair_bvp,
    solve_stack_bvp,
)
from iec_egm.four_e import FourEConfig, evaluate_four_e, evaluate_vc_chiller_reference
from iec_egm.hydrodynamics import HydroConfig
from iec_egm.kkt_analytical import KKTParams, asymptotic_scaling_law, evaluate_kkt_model, solve_kkt_level1
from iec_egm.properties import DeadState, ex_stream_l, lewis_factor, moist_air_transport, p_v_sat, pv_pa_from_omega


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
    assert res_cc.entropy_rel_res_raw < 1e-12, f"CC entropy_rel_res_raw={res_cc.entropy_rel_res_raw}"
    assert res_cc.exergy_rel_res < 1e-12, f"CC exergy_rel_res={res_cc.exergy_rel_res}"
    assert res_cc.exergy_rel_res_raw < 1e-12, f"CC exergy_rel_res_raw={res_cc.exergy_rel_res_raw}"
    assert res_cc.S_gen_dT > 0.0 and res_cc.S_gen_dw > 0.0 and res_cc.S_gen_dP > 0.0
    assert not res_cc.guards_active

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
    assert res_buck.exergy_rel_res_buck_adj < 1e-11, (
        f"Buck offset-adjusted exergy residual too large: {res_buck.exergy_rel_res_buck_adj}"
    )
    assert res_buck.exergy_rel_res < 1e-11, f"Buck exergy_rel_res={res_buck.exergy_rel_res}"
    # Physically, Buck (1981) differs slightly from constant-cp Clausius-Clapeyron,
    # so raw (unadjusted) entropy/exergy residuals must exceed the offset-adjusted residuals.
    assert res_buck.entropy_rel_res_raw > res_buck.entropy_rel_res_buck_adj
    assert res_buck.exergy_rel_res_raw > res_buck.exergy_rel_res_buck_adj
    assert res_buck.entropy_rel_res == res_buck.entropy_rel_res_raw


def test_grid_independence_second_order():
    """Verify monotonic convergence, formal Richardson p_obs ~ 2, and GCI < 0.05%."""
    assert exported_grid_study is run_grid_convergence_study
    study = run_grid_convergence_study(
        H=0.004, L=0.8, r=0.40, u_f=1.2,
        T_in=308.15, omega_in=0.0112,
        stack=StackConfig(), sat_mode="buck", tol=1e-13,
    )
    assert study["converged_all"]
    for metric in ("T_sup", "eps_dp", "dP_branch_w", "S_gen_local_tot"):
        m = study[metric]
        vals = m["values"]
        assert abs(vals[200] - vals[400]) / abs(vals[400]) < 5e-4
        if not m["exact_or_roundoff_dominated"]:
            assert 1.85 <= m["p_obs_fine"] <= 2.15, f"{metric} p_obs_fine={m['p_obs_fine']}"
            assert m["GCI_fine_pct"] < 0.05, f"{metric} GCI_fine_pct={m['GCI_fine_pct']}"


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


def test_all_six_kkt_regimes_independently():
    """Verify 6 distinct KKTParams instances realizing every one of Regimes I-VI independently."""
    regime_cases = [
        (
            "Regime I (Unconstrained Interior Balance)",
            KKTParams(Q_req=1500.0, dP_max=500.0, L_max=1.2, fixed_L=0.8),
        ),
        (
            "Regime II (Fan-Pressure Limited)",
            KKTParams(Q_req=1800.0, dP_max=45.0, L_max=1.2),
        ),
        (
            "Regime III (Laminar-Transition Limited)",
            KKTParams(Q_req=3500.0, dP_max=2000.0, L_max=5.0, Re_max=1200.0),
        ),
        (
            "Regime IV (Simultaneous Fan + Laminar Corner)",
            KKTParams(Q_req=3500.0, dP_max=80.0, L_max=3.0, Re_max=1200.0),
        ),
        (
            "Regime V (Core-Length / Volume Limited)",
            KKTParams(Q_req=1500.0, dP_max=500.0, L_max=1.2),
        ),
        (
            "Regime VI (Box/Geometric Bound Active)",
            KKTParams(Q_req=1500.0, dP_max=500.0, L_max=1.2, H_min=0.0035),
        ),
    ]
    for expected_regime, kp in regime_cases:
        res = solve_kkt_level1(kp)
        assert res.success and not res.is_slsqp_fallback, (
            f"{expected_regime}: failed or hit SLSQP fallback"
        )
        assert res.regime == expected_regime, (
            f"Expected {expected_regime}, got {res.regime} (active={res.active_set})"
        )
        assert res.stationarity_norm < 1e-7, f"{expected_regime}: stationarity_norm={res.stationarity_norm}"
        assert res.primal_max_violation < 1e-6, f"{expected_regime}: primal_max_violation={res.primal_max_violation}"
        assert res.dual_min_multiplier >= -1e-7, f"{expected_regime}: dual_min_multiplier={res.dual_min_multiplier}"
        assert res.complementary_slackness_max < 1e-8, (
            f"{expected_regime}: complementary_slackness_max={res.complementary_slackness_max}"
        )
        assert res.licq_min_singular_value > 1e-6, f"{expected_regime}: licq_sv={res.licq_min_singular_value}"
        assert res.sosc_passed, f"{expected_regime}: sosc failed (min_eig={res.sosc_min_eigenvalue})"
        assert res.slsqp_cross_check_rel_diff < 1e-5, (
            f"{expected_regime}: slsqp_cross_check_rel_diff={res.slsqp_cross_check_rel_diff}"
        )


def test_r015_all_climates_convergence_and_local_residuals():
    """Verify r=0.15 converges across all 4 benchmark climates with < 1e-8 local discrete residuals."""
    with open(REPO_ROOT / "config" / "phase3_params.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)
    stack = StackConfig()
    for cname, cl in cfg["benchmark_climates"].items():
        res = solve_stack_bvp(
            H=0.004, L=0.8, r=0.15, u_f=1.2,
            T_in=cl["T_in_C"] + 273.15, omega_in=cl["omega_in"],
            stack=stack, sat_mode="buck", n_cells=100, tol=1e-13,
        )
        assert res.converged, f"{cname} r=0.15 failed to converge (max_diff={res.max_iter_diff})"
        assert res.energy_rel_res < 1e-12, f"{cname} energy_rel_res={res.energy_rel_res}"
        assert res.entropy_rel_res_buck_adj < 1e-11
        assert not res.guards_active, f"{cname} triggered guards unexpectedly: {res.guard_counts}"
        assert len(res.local_residuals) == 5
        for rname, rval in res.local_residuals.items():
            assert rval < 1e-8, f"{cname} {rname}={rval}"
        assert res.extra["bc_rel_res"] < 1e-12


def test_two_cv_exergy_closure_and_t_makeup_consistency():
    """Verify CV-Core vs CV-System exergy closure in CC & Buck and T_makeup != T_in consistency."""
    # Use Hot-Dry T_in = 318.15 K while T_makeup = 298.15 K (T_makeup != T_in)
    stack = StackConfig(T_makeup=298.15)
    H, L, r, u_f = 0.004, 0.8, 0.35, 1.2
    T_in, omega_in = 318.15, 0.0069
    fe_cfg = FourEConfig()

    res_cc = solve_stack_bvp(
        H=H, L=L, r=r, u_f=u_f, T_in=T_in, omega_in=omega_in,
        stack=stack, sat_mode="cc", n_cells=100, tol=1e-13,
    )
    assert res_cc.converged and res_cc.T_makeup == 298.15 and res_cc.T_makeup != res_cc.T_in
    fe_cc = evaluate_four_e(res_cc, stack.A_s(H, L), fe_cfg)
    assert fe_cc["T_makeup_K"] == 298.15
    assert fe_cc["cv_core_exergy_rel_res_amb"] < 1e-12
    assert fe_cc["cv_sys_exergy_rel_res"] < 1e-12

    # Confirm T_makeup was actually used instead of T_in in Ex_mu_W
    pv_amb, _ = pv_pa_from_omega(omega_in, res_cc.P_in)
    rh_amb = pv_amb / p_v_sat(T_in, sat_mode="cc")
    dead_amb = DeadState(T_0=T_in, P_0=res_cc.P_in, RH_0=rh_amb, sat_mode="cc")
    ex_mu_at_tin = res_cc.m_makeup * ex_stream_l(T_in, dead_amb)
    assert abs(fe_cc["Ex_mu_W"] - ex_mu_at_tin) / abs(fe_cc["Ex_mu_W"]) > 1e-3

    # Paired Buck mode check (< 1e-11 offset-adjusted)
    res_buck = solve_stack_bvp(
        H=H, L=L, r=r, u_f=u_f, T_in=T_in, omega_in=omega_in,
        stack=stack, sat_mode="buck", n_cells=100, tol=1e-13,
    )
    assert res_buck.converged
    fe_buck = evaluate_four_e(res_buck, stack.A_s(H, L), fe_cfg)
    assert fe_buck["cv_core_exergy_rel_res_amb"] < 1e-11
    assert fe_buck["cv_sys_exergy_rel_res"] < 1e-11


def test_guard_telemetry_nominal_and_extreme():
    """Verify guard telemetry is inactive on nominal points and triggers on near-clamp low pressure."""
    res_nom = solve_stack_bvp(
        H=0.004, L=0.8, r=0.40, u_f=1.2,
        T_in=308.15, omega_in=0.0112,
        sat_mode="buck", n_cells=80, tol=1e-13,
    )
    assert not res_nom.guards_active
    assert res_nom.guard_counts["clamp_P_min_count"] == 0
    assert res_nom.guard_counts["clamp_omega_min_count"] == 0
    assert res_nom.guard_counts["clamp_T_film_bounds_count"] == 0

    # Force extreme frictional pressure drop so P_d and P_w hit the 5000 Pa floor cleanly
    geom_ext = PairGeometry(H=0.0003, L=1.2, W=0.5, N_sides=2)
    res_ext = solve_pair_bvp(
        geom=geom_ext, T_in=308.15, omega_in=0.0112, r=0.40, u_in=32.0,
        P_in=101325.0, sat_mode="buck", n_cells=60, tol=1e-11,
    )
    assert res_ext.guards_active
    assert res_ext.guard_counts["clamp_P_min_count"] > 0


def test_packaged_unit_parasitic_cop_and_vc_chiller_reference():
    """Verify COP_e_core vs COP_e_sys parasitic power, CV-System closure, and VC chiller reference."""
    stack = StackConfig()
    H, L, r, u_f = 0.00213667, 1.2, 0.336275, 0.416321  # Knee-like geometry in Moderate-Dry
    res_cc = solve_stack_bvp(
        H=H, L=L, r=r, u_f=u_f,
        T_in=308.15, omega_in=0.0112,
        stack=stack, sat_mode="cc", n_cells=80, tol=1e-13,
    )
    assert res_cc.converged
    A_s = stack.A_s(H, L)

    # 1. Bare-core baseline (defaults = 0.0)
    cfg_core = FourEConfig()
    fe_core = evaluate_four_e(res_cc, A_s, cfg_core)
    assert fe_core["W_hyd_ext_W"] == 0.0
    assert fe_core["W_aux_W"] == 0.0
    assert fe_core["W_fan_elec_W"] == pytest.approx(fe_core["W_fan_elec_core_W"], rel=1e-14)
    assert fe_core["W_elec_sys_W"] == pytest.approx(fe_core["W_fan_elec_core_W"], rel=1e-14)
    assert fe_core["COP_e"] == pytest.approx(fe_core["COP_e_core"], rel=1e-14)
    assert fe_core["COP_e_sys"] == pytest.approx(fe_core["COP_e_core"], rel=1e-14)
    assert fe_core["cv_core_exergy_rel_res_amb"] < 1e-12
    assert fe_core["cv_sys_exergy_rel_res"] < 1e-12

    # 2. Realistic packaged unit (dP_ext = 80 Pa, W_aux = 15 W)
    cfg_pkg = FourEConfig(dP_ext_Pa=80.0, W_aux_W=15.0)
    fe_pkg = evaluate_four_e(res_cc, A_s, cfg_pkg)
    tr_in = moist_air_transport(res_cc.T_in, res_cc.omega_in, float(res_cc.P_d[0]))
    vdot_in = res_cc.m_da_in / tr_in["rho_da"]
    expected_w_ext = vdot_in * 80.0
    expected_w_sys = (res_cc.W_hyd + expected_w_ext) / (cfg_pkg.eta_fan * cfg_pkg.eta_motor) + 15.0

    assert fe_pkg["W_hyd_ext_W"] == pytest.approx(expected_w_ext, rel=1e-14)
    assert fe_pkg["W_elec_sys_W"] == pytest.approx(expected_w_sys, rel=1e-14)
    assert fe_pkg["COP_e_core"] == pytest.approx(fe_core["COP_e_core"], rel=1e-14)
    assert fe_pkg["COP_e_sys"] == pytest.approx(res_cc.Q_cool / expected_w_sys, rel=1e-14)
    assert fe_pkg["COP_e_sys"] < 0.5 * fe_pkg["COP_e_core"]
    assert fe_pkg["cv_core_exergy_rel_res_amb"] < 1e-12
    assert fe_pkg["cv_sys_exergy_rel_res"] < 1e-12
    assert fe_pkg["UCC_USD_kWh"] > fe_core["UCC_USD_kWh"]

    # 3. Optional K_minor_ext_sum adds dynamic-pressure loss cleanly
    cfg_minor = FourEConfig(dP_ext_Pa=80.0, W_aux_W=15.0, K_minor_ext_sum=2.0)
    fe_minor = evaluate_four_e(res_cc, A_s, cfg_minor)
    assert fe_minor["W_hyd_ext_W"] > fe_pkg["W_hyd_ext_W"]
    assert fe_minor["COP_e_sys"] < fe_pkg["COP_e_sys"]

    # 4. Reference vapor-compression chiller comparison
    vc = evaluate_vc_chiller_reference(res_cc.Q_cool, cfg_pkg, c_vc_USD_kW=350.0)
    assert vc["verification_status"] == "ASSUMED_SCENARIO_BASELINE"
    assert vc["UCC_vc_op_USD_kWh"] == pytest.approx(cfg_pkg.tariff_elec_USD_kWh / cfg_pkg.COP_vc_ref, rel=1e-14)
    assert vc["UCC_vc_tot_USD_kWh"] > vc["UCC_vc_op_USD_kWh"]
    # Exact CO2 mitigation consistency: dM_CO2_ann == M_CO2_vc - M_CO2_iec
    m_co2_iec = cfg_pkg.tau_op_hr_yr * (fe_pkg["W_elec_sys_W"] / 1000.0) * cfg_pkg.EF_CO2_kg_kWh
    assert float(vc["M_CO2_vc_ann_kg_yr"]) - m_co2_iec == pytest.approx(fe_pkg["dM_CO2_ann_kg_yr"], rel=1e-12)

