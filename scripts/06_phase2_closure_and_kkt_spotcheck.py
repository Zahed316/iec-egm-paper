#!/usr/bin/env python3
"""Genuine numerical closure & analytical KKT spot-check verification script (Phase 2).

Follows AGENTS.md strictly:
- Python 3 standard library only (math, json, os, sys). No third-party dependencies.
- NO hardcoded residuals: every test computes exact physics/calculus from scratch.
- High-order composite 16-point x 64-panel Gauss-Legendre quadrature (error < 1e-14).

Verifies all 4 mandatory Phase 2 gates + Test 5 (Onsager % error):
1. Energy & Entropy Gibbs-Duhem Closure Residual < 1e-12
2. Gouy-Stodola Exergy Closure Residual < 1e-12
3. C* = 1 L'Hopital & 2nd-Order Taylor Continuity Error < 1e-10 (eps, deps/dN, deps/dC*)
4. Analytical KKT Gradients vs Central Finite Differences < 1e-6 (interior & near C*=1)
5. Onsager Linearized Diffusive Entropy Error vs Exact Logarithmic Across 4 Climates
"""

import json
import math
import os
import sys

# ======================================================================
# 1. THERMODYNAMIC CONSTANTS (exact match with PHASE2_MATHEMATICAL_MODEL.md Eq. 5)
# ======================================================================
CP_A = 1006.0        # J/(kg·K) dry air
CP_V = 1860.0        # J/(kg·K) water vapor
CP_L = 4186.0        # J/(kg·K) liquid water
H_FG_0 = 2501000.0   # J/kg reference enthalpy of vaporization at T_REF_0
R_A = 287.058        # J/(kg·K) dry air gas constant
R_V = 461.5          # J/(kg·K) water vapor gas constant
# Use exact R_A / R_V internally so d(s) matches dh/T - R_ma*dP/P identically (< 1e-14)
M_RATIO = R_A / R_V

T_REF_0 = 273.15     # K
P_REF_0 = 101325.0   # Pa
P_SAT_0 = 611.21     # Pa at T_REF_0 (Buck 1981 anchor)

# Standard dead state for Gouy-Stodola exergy closure
T_0 = 298.15         # K
P_0 = 101325.0       # Pa
RH_0 = 0.35          # Dead-state relative humidity

# Reference vapor entropy anchored so g_v(T_REF_0, P_SAT_0) == g_l(T_REF_0)
S_V_REF = H_FG_0 / T_REF_0 + R_V * math.log(P_SAT_0 / P_REF_0)


def p_v_sat_cc(T_K: float) -> float:
    """Exact Clausius-Clapeyron saturation pressure consistent with constant (CP_V, CP_L, H_FG_0).

    Integrating d(ln p_sat)/dT = (h_v(T) - h_l(T)) / (R_V * T^2) from (T_REF_0, P_SAT_0)
    ensures exact phase-change equilibrium mu_v(T, p_sat(T)) == mu_l(T) to machine precision.
    """
    a = H_FG_0 - (CP_V - CP_L) * T_REF_0
    b = CP_V - CP_L
    return P_SAT_0 * math.exp((a / R_V) * (1.0 / T_REF_0 - 1.0 / T_K) + (b / R_V) * math.log(T_K / T_REF_0))


def p_v_sat_buck(T_C: float) -> float:
    """Buck (1981) saturation vapor pressure over liquid water (Pa)."""
    return 611.21 * math.exp((18.678 - T_C / 234.5) * (T_C / (257.14 + T_C)))


def omega_from_pv(p_v: float, P: float) -> float:
    return M_RATIO * p_v / (P - p_v)


def pv_pa_from_omega(omega: float, P: float):
    denom = M_RATIO + omega
    p_v = P * omega / denom
    p_a = P * M_RATIO / denom
    return p_v, p_a


def h_a(T: float) -> float:
    return CP_A * (T - T_REF_0)


def h_v(T: float) -> float:
    return H_FG_0 + CP_V * (T - T_REF_0)


def h_l(T: float) -> float:
    return CP_L * (T - T_REF_0)


def h_ma(T: float, omega: float) -> float:
    return h_a(T) + omega * h_v(T)


def s_a(T: float, p_a: float) -> float:
    return CP_A * math.log(T / T_REF_0) - R_A * math.log(p_a / P_REF_0)


def s_v(T: float, p_v: float) -> float:
    return CP_V * math.log(T / T_REF_0) - R_V * math.log(p_v / P_REF_0) + S_V_REF


def s_l(T: float) -> float:
    return CP_L * math.log(T / T_REF_0)


def s_ma(T: float, omega: float, P: float) -> float:
    p_v, p_a = pv_pa_from_omega(omega, P)
    return s_a(T, p_a) + omega * s_v(T, p_v)


def g_a(T: float, p_a: float) -> float:
    return h_a(T) - T * s_a(T, p_a)


def g_v(T: float, p_v: float) -> float:
    return h_v(T) - T * s_v(T, p_v)


def g_l(T: float) -> float:
    return h_l(T) - T * s_l(T)


# ======================================================================
# 2. COMPOSITE 16-POINT x 64-PANEL GAUSS-LEGENDRE QUADRATURE (stdlib only)
# ======================================================================
def legendre_p_and_dp(n: int, x: float):
    p0, p1 = 1.0, x
    for k in range(1, n):
        p2 = ((2.0 * k + 1.0) * x * p1 - k * p0) / (k + 1.0)
        p0, p1 = p1, p2
    dp = n * (x * p1 - p0) / (x * x - 1.0)
    return p1, dp


def gauss_legendre_16():
    nodes_pos = []
    weights_pos = []
    n = 16
    for i in range(1, n // 2 + 1):
        # High-accuracy initial guess (symmetric positive roots)
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(100):
            p, dp = legendre_p_and_dp(n, x)
            dx = -p / dp
            x += dx
            if abs(dx) < 1e-16:
                break
        _, dp = legendre_p_and_dp(n, x)
        w = 2.0 / ((1.0 - x * x) * dp * dp)
        nodes_pos.append(x)
        weights_pos.append(w)
    nodes = [-x for x in nodes_pos] + list(reversed(nodes_pos))
    weights = list(weights_pos) + list(reversed(weights_pos))
    return nodes, weights


GL16_NODES, GL16_WEIGHTS = gauss_legendre_16()


def integrate_gl16_64(func, a: float, b: float, n_panels: int = 64) -> float:
    dx = (b - a) / n_panels
    half = 0.5 * dx
    total = 0.0
    for p in range(n_panels):
        mid = a + (p + 0.5) * dx
        s = 0.0
        for xi, wi in zip(GL16_NODES, GL16_WEIGHTS):
            s += wi * func(mid + half * xi)
        total += half * s
    return total


# ======================================================================
# 3. ANALYTICAL SMOOTH COUNTER-FLOW PROFILES (EXACT CONSERVATION)
# ======================================================================
def make_test_system():
    L = 0.8              # m
    m_da_in = 0.15       # kg_da/s
    r = 0.5              # split ratio
    m_da_d = m_da_in
    m_da_sup = (1.0 - r) * m_da_in
    m_da_w = r * m_da_in
    omega_in = 0.0112    # kg_v/kg_da
    T_in = 308.15        # K (35°C)
    P_in = 101325.0      # Pa
    T_makeup = 298.15    # K (25°C)
    dP_d = 120.0         # Pa dry channel friction drop
    dP_turn = 20.0       # Pa 180° turning loss at x = L
    dP_w = 60.0          # Pa wet channel friction drop

    # Smooth dry-channel temperature profile and wet-channel humidity profile
    dT_d_tot = 12.0      # K drop from x=0 to x=L
    d_om_w_tot = 0.0088  # kg_v/kg_da increase from x=L to x=0

    def T_d(x):
        return T_in - dT_d_tot * (x / L)

    def dTd_dx(_x):
        return -dT_d_tot / L

    def omega_w(x):
        return omega_in + d_om_w_tot * (1.0 - x / L)

    def domw_dx(_x):
        return -d_om_w_tot / L

    def P_d(x):
        return P_in - dP_d * (x / L)

    def dPd_dx(_x):
        return -dP_d / L

    def P_w(x):
        return (P_in - dP_d - dP_turn) - dP_w * (1.0 - x / L)

    def dPw_dx(_x):
        return dP_w / L

    # Exact enthalpy conservation of CV-1 + CV-2 + CV-3:
    # m_da_w * dh_w/dx = m_da_d * dh_d/dx - m_evap_prime * h_l(T_makeup)
    # Since m_evap_prime = -m_da_w * domw_dx, integrating from x to L with h_w(L) = h_d(L):
    def h_w(x):
        dh_d_from_x_to_L = h_ma(T_d(L), omega_in) - h_ma(T_d(x), omega_in)
        d_om_from_x_to_L = omega_w(L) - omega_w(x)  # negative
        return h_ma(T_d(L), omega_in) - (m_da_d / m_da_w) * dh_d_from_x_to_L - d_om_from_x_to_L * h_l(T_makeup)

    def T_w(x):
        om = omega_w(x)
        hw = h_w(x)
        return T_REF_0 + (hw - om * H_FG_0) / (CP_A + om * CP_V)

    def q_d_prime(x):
        return -m_da_d * (CP_A + omega_in * CP_V) * dTd_dx(x)

    def m_evap_prime(x):
        return -m_da_w * domw_dx(x)

    def T_film(x):
        # Smooth physical film temperature between T_w(x) and T_d(x)
        return 0.5 * (T_w(x) + T_d(x))

    def q_sens_w_prime(x):
        Tf = T_film(x)
        me = m_evap_prime(x)
        return q_d_prime(x) + me * h_l(T_makeup) - me * h_v(Tf)

    return {
        "L": L, "m_da_in": m_da_in, "m_da_d": m_da_d, "m_da_sup": m_da_sup,
        "m_da_w": m_da_w, "r": r, "omega_in": omega_in, "T_in": T_in,
        "P_in": P_in, "T_makeup": T_makeup,
        "T_d": T_d, "T_w": T_w, "T_film": T_film, "omega_w": omega_w,
        "P_d": P_d, "P_w": P_w, "dPd_dx": dPd_dx, "dPw_dx": dPw_dx,
        "q_d_prime": q_d_prime, "q_sens_w_prime": q_sens_w_prime,
        "m_evap_prime": m_evap_prime,
    }


def run_test_1_and_2():
    sys_cfg = make_test_system()
    L = sys_cfg["L"]
    m_in = sys_cfg["m_da_in"]
    m_d = sys_cfg["m_da_d"]
    m_sup = sys_cfg["m_da_sup"]
    m_w = sys_cfg["m_da_w"]
    om_in = sys_cfg["omega_in"]
    T_mu = sys_cfg["T_makeup"]

    T_d, T_w, T_f = sys_cfg["T_d"], sys_cfg["T_w"], sys_cfg["T_film"]
    om_w, P_d, P_w = sys_cfg["omega_w"], sys_cfg["P_d"], sys_cfg["P_w"]
    dPd_dx, dPw_dx = sys_cfg["dPd_dx"], sys_cfg["dPw_dx"]
    qd_p, qsw_p, me_p = sys_cfg["q_d_prime"], sys_cfg["q_sens_w_prime"], sys_cfg["m_evap_prime"]

    # Sanity check: exact phase equilibrium g_v(T, p_sat_cc(T)) == g_l(T)
    max_chem_eq_err = max(
        abs(g_v(T, p_v_sat_cc(T)) - g_l(T)) / abs(H_FG_0)
        for T in (280.15, 293.15, 303.15, 313.15)
    )
    # Diagnostic difference between CC and Buck(1981) at 25°C
    buck_vs_cc_pct = abs(p_v_sat_cc(298.15) - p_v_sat_buck(25.0)) / p_v_sat_buck(25.0) * 100.0

    # --- TEST 1A: GLOBAL ENERGY BALANCE ---
    m_makeup_tot = integrate_gl16_64(me_p, 0.0, L)
    H_in = m_in * h_ma(T_d(0.0), om_in)
    H_makeup = m_makeup_tot * h_l(T_mu)
    H_sup = m_sup * h_ma(T_d(L), om_in)
    H_exh = m_w * h_ma(T_w(0.0), om_w(0.0))
    energy_res_W = (H_in + H_makeup) - (H_sup + H_exh)
    rel_energy_res = abs(energy_res_W) / max(abs(H_in), abs(H_makeup), 1.0)

    # Also check integrated local energy balance residual vs global
    q_d_tot = integrate_gl16_64(qd_p, 0.0, L)
    cv1_res = abs(q_d_tot - m_d * (h_ma(T_d(0.0), om_in) - h_ma(T_d(L), om_in))) / abs(q_d_tot)
    rel_energy_res = max(rel_energy_res, cv1_res)

    # --- TEST 1B: LOCAL vs GLOBAL ENTROPY (GIBBS-DUHEM) CLOSURE ---
    def s_gen_dT_local(x):
        Td, Tw, Tf = T_d(x), T_w(x), T_f(x)
        me = me_p(x)
        # Thermal conduction across wall/dry film + wet sensible film + Jensen diffusing vapor + makeup-water thermal mixing
        s_dry = qd_p(x) * (1.0 / Tf - 1.0 / Td)
        s_wet_sens = qsw_p(x) * (1.0 / Tw - 1.0 / Tf)
        s_jensen = me * CP_V * (math.log(Tw / Tf) + (Tf - Tw) / Tw)
        s_mu_mix = me * (s_l(Tf) - s_l(T_mu) - (h_l(Tf) - h_l(T_mu)) / Tf)
        return s_dry + s_wet_sens + s_jensen + s_mu_mix

    def s_gen_dw_local(x):
        Tf = T_f(x)
        om = om_w(x)
        Pw = P_w(x)
        pv_w, _ = pv_pa_from_omega(om, Pw)
        pv_sat_f = p_v_sat_cc(Tf)
        return me_p(x) * R_V * math.log(pv_sat_f / pv_w)

    def s_gen_dP_local(x):
        Td, Tw = T_d(x), T_w(x)
        Pd, Pw = P_d(x), P_w(x)
        om = om_w(x)
        R_ma_d = R_A + om_in * R_V
        R_ma_w = R_A + om * R_V
        s_d = (m_d * R_ma_d / Pd) * abs(dPd_dx(x))
        s_w = (m_w * R_ma_w / Pw) * abs(dPw_dx(x))
        return s_d + s_w

    S_dT = integrate_gl16_64(s_gen_dT_local, 0.0, L)
    S_dw = integrate_gl16_64(s_gen_dw_local, 0.0, L)
    S_dP = integrate_gl16_64(s_gen_dP_local, 0.0, L)
    # Adiabatic 180° turning loss at x=L (m_da_w throttles from P_d(L) to P_w(L) at constant T_d(L), omega_in)
    S_turn = m_w * (s_ma(T_d(L), om_in, P_w(L)) - s_ma(T_d(L), om_in, P_d(L)))
    S_gen_local_tot = S_dT + S_dw + S_dP + S_turn

    # Global boundary entropy balance (independent of local decomposition!)
    S_gen_global_tot = (
        m_sup * s_ma(T_d(L), om_in, P_d(L))
        + m_w * s_ma(T_w(0.0), om_w(0.0), P_w(0.0))
        - m_in * s_ma(T_d(0.0), om_in, P_d(0.0))
        - m_makeup_tot * s_l(T_mu)
    )
    rel_entropy_res = abs(S_gen_local_tot - S_gen_global_tot) / abs(S_gen_global_tot)

    # --- TEST 2: GOUY-STODOLA EXERGY CLOSURE ---
    pv_0 = RH_0 * p_v_sat_cc(T_0)
    pa_0 = P_0 - pv_0
    ga_0 = g_a(T_0, pa_0)
    gv_0 = g_v(T_0, pv_0)

    def ex_stream_ma(T, omega, P):
        return (h_ma(T, omega) - T_0 * s_ma(T, omega, P)) - (ga_0 + omega * gv_0)

    def ex_stream_l(T):
        # Identically equals (h_l(T) - h_l(T_0)) - T_0*(s_l(T) - s_l(T_0)) - R_V*T_0*log(RH_0)
        return (h_l(T) - T_0 * s_l(T)) - gv_0

    # Verify liquid chemical exergy identity explicitly
    ex_ch_l_formula = (h_l(T_mu) - h_l(T_0)) - T_0 * (s_l(T_mu) - s_l(T_0)) - R_V * T_0 * math.log(RH_0)
    ex_ch_l_direct = ex_stream_l(T_mu)
    ex_ch_id_err = abs(ex_ch_l_formula - ex_ch_l_direct) / abs(ex_ch_l_direct)

    Ex_in = m_in * ex_stream_ma(T_d(0.0), om_in, P_d(0.0))
    Ex_makeup = m_makeup_tot * ex_stream_l(T_mu)
    Ex_sup = m_sup * ex_stream_ma(T_d(L), om_in, P_d(L))
    Ex_exh = m_w * ex_stream_ma(T_w(0.0), om_w(0.0), P_w(0.0))
    # Actual stream pressures are used in Ex_sup, Ex_exh -> W_hyd = 0 across CV boundary
    Ex_dest_balance = (Ex_in + Ex_makeup) - (Ex_sup + Ex_exh)
    Ex_dest_gs = T_0 * S_gen_local_tot
    rel_exergy_res = abs(Ex_dest_balance - Ex_dest_gs) / max(abs(Ex_dest_gs), 1.0)

    pass_1 = (rel_energy_res < 1e-12) and (rel_entropy_res < 1e-12) and (max_chem_eq_err < 1e-12)
    pass_2 = (rel_exergy_res < 1e-12) and (ex_ch_id_err < 1e-12)

    return {
        "pass_1": pass_1,
        "pass_2": pass_2,
        "rel_energy_res": rel_energy_res,
        "rel_entropy_res": rel_entropy_res,
        "max_chem_eq_err": max_chem_eq_err,
        "buck_vs_cc_pct": buck_vs_cc_pct,
        "S_dT": S_dT,
        "S_dw": S_dw,
        "S_dP": S_dP,
        "S_turn": S_turn,
        "S_gen_local_tot": S_gen_local_tot,
        "S_gen_global_tot": S_gen_global_tot,
        "Ex_dest_balance": Ex_dest_balance,
        "Ex_dest_gs": Ex_dest_gs,
        "rel_exergy_res": rel_exergy_res,
        "ex_ch_l_J_kg": -R_V * T_0 * math.log(RH_0),
        "ex_ch_id_err": ex_ch_id_err,
    }


# ======================================================================
# 4. EFFECTIVENESS eps(C*, N) & REGENERATIVE eps_dp(C*, N) WITH C*=1 TAYLOR BAND
#    (exact match with PHASE2_KKT_DERIVATION.md v2.1 Eq. K11a-K15)
# ======================================================================
def eps_exact_formula(C: float, N: float):
    d = 1.0 - C
    if d >= 0.0:
        # C < 1: exponent -d*N <= 0 (overflow-safe)
        em1 = math.expm1(-d * N)
        e = 1.0 + em1
        den = d - C * em1
        eps = -em1 / den
        deps_dN = (d * d * e) / (den * den)
        deps_dC = e * (-em1 - d * N) / (den * den)
        return eps, deps_dN, deps_dC
    # C > 1: use e_neg = exp(-(C-1)*N) < 1 (overflow-safe for large N)
    p = C - 1.0
    em1 = math.expm1(-p * N)       # e_neg - 1 < 0
    e_neg = 1.0 + em1
    den = p - em1                  # C - e_neg
    eps = -em1 / den
    deps_dN = (p * p * e_neg) / (den * den)
    deps_dC = (em1 + p * N * e_neg) / (den * den)
    return eps, deps_dN, deps_dC


def eps_exact_decimal(C_float: float, N_float: float):
    from decimal import Decimal, getcontext
    getcontext().prec = 50
    C = Decimal(str(C_float))
    N = Decimal(str(N_float))
    d = Decimal(1) - C
    e = (-d * N).exp()
    den = Decimal(1) - C * e
    eps = (Decimal(1) - e) / den
    dN = (d * d * e) / (den * den)
    dC = e * (Decimal(1) - e - d * N) / (den * den)
    return float(eps), float(dN), float(dC)


def eps_taylor_band(C: float, N: float):
    d = 1.0 - C
    u = 1.0 + N
    c0 = N / u
    c1 = (N * N) / (2.0 * u * u)
    c2 = (N * N * N * (2.0 - N)) / (12.0 * u * u * u)
    c3 = -(N ** 4) * (2.0 * N - 1.0) / (24.0 * u ** 4)
    eps = c0 + c1 * d + c2 * d * d + c3 * (d ** 3)

    dc0_dN = 1.0 / (u * u)
    dc1_dN = N / (u * u * u)
    dc2_dN = (N * N * (6.0 - 4.0 * N - N * N)) / (12.0 * u ** 4)
    dc3_dN = -(N ** 3) * (N * N + 5.0 * N - 2.0) / (12.0 * u ** 5)
    deps_dN = dc0_dN + dc1_dN * d + dc2_dN * d * d + dc3_dN * (d ** 3)

    # deps/dC = -deps/ddelta
    deps_dC = -(c1 + 2.0 * c2 * d + 3.0 * c3 * d * d)
    return eps, deps_dN, deps_dC


def eps_and_derivs(C: float, N: float, band: float = 5e-4):
    # Switching at |delta| = 5e-4 balances float64 cancellation and Taylor truncation (< 1e-10)
    if abs(1.0 - C) < band:
        return eps_taylor_band(C, N)
    return eps_exact_formula(C, N)


def eps_dp_and_derivs(C: float, N: float, psi_sens: float, band: float = 5e-4):
    """Regenerative M-cycle dew-point effectiveness Eq. (K11b) and its (N, C*) derivatives."""
    psi_diff = 1.0 - psi_sens
    eps, deps_dN, deps_dC = eps_and_derivs(C, N, band=band)
    u = C * eps
    den = 1.0 - psi_sens * u
    eps_dp = (psi_diff * u) / den
    deps_dp_du = psi_diff / (den * den)
    deps_dp_dN = deps_dp_du * (C * deps_dN)
    deps_dp_dC = deps_dp_du * (eps + C * deps_dC)
    return eps_dp, deps_dp_dN, deps_dp_dC


def run_test_3():
    N_vals = [0.5, 1.5, 3.0, 5.0]
    deltas = [1e-4, -1e-4, 1e-6, -1e-6, 1e-8, -1e-8]
    psi_sens_ref = 1026.832 / (1026.832 + H_FG_0 * 0.00145)
    max_err_eps = 0.0
    max_err_dN = 0.0
    max_err_dC = 0.0
    max_err_eps_dp = 0.0

    # Compare 3rd-order Taylor (float64) against 50-digit exact Decimal reference
    for N in N_vals:
        for d in deltas:
            C = 1.0 - d
            et, dNt, dCt = eps_taylor_band(C, N)
            ex, dNx, dCx = eps_exact_decimal(C, N)
            max_err_eps = max(max_err_eps, abs(et - ex))
            max_err_dN = max(max_err_dN, abs(dNt - dNx))
            max_err_dC = max(max_err_dC, abs(dCt - dCx))

            edp_t, _, _ = eps_dp_and_derivs(C, N, psi_sens_ref)
            edp_x = ((1.0 - psi_sens_ref) * C * ex) / (1.0 - psi_sens_ref * C * ex)
            max_err_eps_dp = max(max_err_eps_dp, abs(edp_t - edp_x))

    # Also verify IEEE-754 float64 switch-boundary jump at |delta| = 5e-4 +/- 1e-10
    max_boundary_jump = 0.0
    for N in N_vals:
        for sgn in (1.0, -1.0):
            et, dNt, dCt = eps_taylor_band(1.0 - sgn * (5e-4 - 1e-10), N)
            ex, dNx, dCx = eps_exact_formula(1.0 - sgn * (5e-4 + 1e-10), N)
            max_boundary_jump = max(max_boundary_jump, abs(et - ex), abs(dNt - dNx), abs(dCt - dCx))

    max_err_all = max(max_err_eps, max_err_dN, max_err_dC, max_err_eps_dp, max_boundary_jump)
    pass_3 = max_err_all < 1e-10
    return {
        "pass_3": pass_3,
        "max_err_eps": max_err_eps,
        "max_err_dN": max_err_dN,
        "max_err_dC": max_err_dC,
        "max_err_eps_dp": max_err_eps_dp,
        "max_boundary_jump": max_boundary_jump,
        "max_err_all": max_err_all,
    }


# ======================================================================
# 5. ANALYTICAL KKT GRADIENTS, EXACT K17 INTEGRAL & ASYMPTOTIC Be_th*=0.50
#    (exact match with PHASE2_KKT_DERIVATION.md v2.1 Eq. K1-K21)
# ======================================================================
def kkt_Sgen_Qcool_and_grad(H: float, L: float, r: float, u_f: float, c_sat_override=None):
    # Reference parameterization from PHASE2_KKT_DERIVATION.md Section 7
    A_f = 0.25
    t_w = 1.0e-4
    k_w = 0.2
    delta_f = 5.0e-5
    k_l = 0.6
    R_cond = t_w / k_w + delta_f / k_l

    rho_da = 1.1455       # kg/m^3 at ~35°C, 1 atm
    mu = 1.88e-5          # Pa·s
    k_air = 0.0268        # W/(m·K)
    Nu_fd = 7.54
    cp_ma = CP_A + 0.0112 * CP_V
    beta_w = 0.00145      # kg/(kg·K) representative Moderate-Dry slope
    c_sat = c_sat_override if c_sat_override is not None else (cp_ma + H_FG_0 * beta_w)
    T_ref = 300.0         # K
    dT_dp = 19.22         # K (35.0 - 15.78)

    psi_sens = cp_ma / c_sat
    psi_diff = 1.0 - psi_sens

    C_ratio = c_sat / cp_ma
    C_star = r * C_ratio

    # Thermal conductance: 1/U_eff = R_cond + (2H/(Nu_fd*k_air))*(1 + psi_sens)
    alpha_h = (2.0 / (Nu_fd * k_air)) * (1.0 + psi_sens)
    inv_U_eff = R_cond + alpha_h * H
    U_eff = 1.0 / inv_U_eff
    dUeff_dH = -U_eff * U_eff * alpha_h

    N = U_eff * L / (r * rho_da * c_sat * u_f * (H + t_w))

    eps, deps_dN, deps_dC = eps_and_derivs(C_star, N)
    eps_dp, deps_dp_dN, deps_dp_dC = eps_dp_and_derivs(C_star, N, psi_sens)

    # Exact closed-form Onsager-Bejan transfer entropy Eq. (K17)
    K_tr = rho_da * A_f * cp_ma * (dT_dp * dT_dp) / (T_ref * T_ref)
    D = 1.0 - psi_sens * C_star * eps
    Phi_tr = (psi_diff * psi_diff * C_star * eps * (2.0 - (1.0 + C_star) * eps)) / (2.0 * D * D)
    S_trans = K_tr * u_f * Phi_tr

    # Exact Fanning laminar frictional entropy Eq. (K4b) & (K16b): K_P = 24*mu*A_f/T_ref, factor (1+r^2)
    K_P = 24.0 * mu * A_f / T_ref
    S_dP = K_P * (u_f * u_f) * L * ((H + t_w) / (H * H * H)) * (1.0 + r * r)
    S_tot = S_trans + S_dP

    # Cooling capacity Eq. (K6) with regenerative eps_dp Eq. (K11b)
    K_Q = rho_da * A_f * cp_ma * dT_dp
    Q_cool = K_Q * (1.0 - r) * u_f * eps_dp

    # Exact partial derivatives of Phi_tr(C*, eps) Eq. (K18)
    dPhi_deps = (psi_diff * psi_diff * C_star * (1.0 - (1.0 + psi_diff * C_star) * eps)) / (D * D * D)
    dPhi_dC_exp = (
        psi_diff * psi_diff * eps * ((2.0 - eps) - C_star * eps * (2.0 * psi_diff + psi_sens * eps))
    ) / (2.0 * D * D * D)

    dC_dr = C_ratio
    dN_dH = N * (dUeff_dH / U_eff - 1.0 / (H + t_w))
    dN_dL = N / L
    dN_dr = -N / r
    dN_duf = -N / u_f

    dSdP_dH = -K_P * (u_f * u_f) * L * (1.0 + r * r) * (2.0 * H + 3.0 * t_w) / (H ** 4)
    dSdP_dL = S_dP / L
    dSdP_dr = S_dP * (2.0 * r) / (1.0 + r * r)
    dSdP_duf = 2.0 * S_dP / u_f

    grad_S_H = K_tr * u_f * (dPhi_deps * deps_dN * dN_dH) + dSdP_dH
    grad_S_L = K_tr * u_f * (dPhi_deps * deps_dN * dN_dL) + dSdP_dL
    grad_S_r = K_tr * u_f * (dPhi_deps * (deps_dC * dC_dr + deps_dN * dN_dr) + dPhi_dC_exp * dC_dr) + dSdP_dr
    grad_S_uf = K_tr * u_f * (dPhi_deps * deps_dN * dN_duf) + K_tr * Phi_tr + dSdP_duf

    grad_Q_H = K_Q * (1.0 - r) * u_f * (deps_dp_dN * dN_dH)
    grad_Q_L = K_Q * (1.0 - r) * u_f * (deps_dp_dN * dN_dL)
    grad_Q_r = K_Q * u_f * (-eps_dp + (1.0 - r) * (deps_dp_dC * dC_dr + deps_dp_dN * dN_dr))
    grad_Q_uf = K_Q * (1.0 - r) * (eps_dp + u_f * deps_dp_dN * dN_duf)

    return S_tot, [grad_S_H, grad_S_L, grad_S_r, grad_S_uf], Q_cool, [grad_Q_H, grad_Q_L, grad_Q_r, grad_Q_uf], C_star, N


def run_test_4():
    names = ["H", "L", "r", "u_f"]
    # Point 1: reference interior point (Section 7)
    x_int = [0.005, 0.8, 0.5, 1.2]
    # Point 2: inside Taylor singularity band (C* = 1 - 5e-5)
    beta_w = 0.00145
    cp_ma = CP_A + 0.0112 * CP_V
    c_sat = cp_ma + H_FG_0 * beta_w
    psi_sens = cp_ma / c_sat
    psi_diff = 1.0 - psi_sens
    r_sing = (1.0 - 5.0e-5) * (cp_ma / c_sat)
    x_sing = [0.005, 0.8, r_sing, 1.2]

    max_rel_err = 0.0
    details = []

    for label, x0 in [("Interior (Section 7)", x_int), ("Near C*=1 Taylor band", x_sing)]:
        _, gS_ana, _, gQ_ana, C_star, N = kkt_Sgen_Qcool_and_grad(*x0)
        for j, name in enumerate(names):
            h = 1e-6 * x0[j]
            xp = list(x0); xp[j] += h
            xm = list(x0); xm[j] -= h
            Sp, _, Qp, _, _, _ = kkt_Sgen_Qcool_and_grad(*xp)
            Sm, _, Qm, _, _, _ = kkt_Sgen_Qcool_and_grad(*xm)
            gS_fd = (Sp - Sm) / (2.0 * h)
            gQ_fd = (Qp - Qm) / (2.0 * h)
            err_S = abs(gS_ana[j] - gS_fd) / max(abs(gS_ana[j]), abs(gS_fd), 1e-30)
            err_Q = abs(gQ_ana[j] - gQ_fd) / max(abs(gQ_ana[j]), abs(gQ_fd), 1e-30)
            max_rel_err = max(max_rel_err, err_S, err_Q)
            details.append((label, f"dS/d{name}", C_star, N, gS_ana[j], gS_fd, err_S))
            details.append((label, f"dQ/d{name}", C_star, N, gQ_ana[j], gQ_fd, err_Q))

    # Verify Eq. (K17) closed-form integral vs 16x64 Gauss-Legendre integration of (U_eff*P_w/T_ref^2)*Delta(x)^2
    max_k17_integ_err = 0.0
    L_ref = 0.8
    m_da_ref = 0.15
    T_ref = 300.0
    dT_dp = 19.22
    for C_test in (0.45, 0.99999, 1.0, 1.00001, 1.65):
        for N_test in (0.5, 2.0, 10.0):
            eps_v, _, _ = eps_and_derivs(C_test, N_test)
            eps_dp_v, _, _ = eps_dp_and_derivs(C_test, N_test, psi_sens)
            Delta_L = psi_diff * (1.0 - eps_dp_v) * dT_dp
            Ueff_Pw = N_test * C_test * m_da_ref * cp_ma / L_ref
            integ = integrate_gl16_64(
                lambda x: (Ueff_Pw / (T_ref * T_ref)) * (Delta_L * math.exp(-(1.0 - C_test) * N_test * (L_ref - x) / L_ref)) ** 2,
                0.0,
                L_ref,
            )
            D = 1.0 - psi_sens * C_test * eps_v
            closed = (m_da_ref * cp_ma * dT_dp * dT_dp / (T_ref * T_ref)) * (
                psi_diff * psi_diff * C_test * eps_v * (2.0 - (1.0 + C_test) * eps_v)
            ) / (2.0 * D * D)
            max_k17_integ_err = max(max_k17_integ_err, abs(integ - closed) / abs(closed))

    # Verify Eq. (K20)-(K21) asymptotic optimum H* = (B/A)^(1/4) and Be_th* = 0.50 at C*=1, t_w=0, R_cond=0
    rho_da, mu, k_air, Nu_fd = 1.1455, 1.88e-5, 0.0268, 7.54
    r_bal = cp_ma / c_sat  # C* = 1
    H_star_asymp = (
        (12.0 * mu * Nu_fd * k_air * L_ref * L_ref * T_ref * (1.0 + r_bal * r_bal))
        / ((1.0 + psi_sens) * rho_da * rho_da * cp_ma * cp_ma * dT_dp * dT_dp)
    ) ** 0.25
    A_asymp = (2.0 * (1.0 + psi_sens) * rho_da * rho_da * 0.25 * 1.44 * cp_ma * cp_ma * dT_dp * dT_dp) / (
        Nu_fd * k_air * L_ref * T_ref * T_ref
    )
    B_asymp = 24.0 * mu * 0.25 * 1.44 * L_ref * (1.0 + r_bal * r_bal) / T_ref
    S_tr_star = A_asymp * (H_star_asymp ** 2)
    S_dP_star = B_asymp * (H_star_asymp ** -2)
    Be_th_star = S_tr_star / (S_tr_star + S_dP_star)
    asymp_be_err = abs(Be_th_star - 0.5)

    pass_4 = (max_rel_err < 1e-6) and (max_k17_integ_err < 1e-11) and (asymp_be_err < 1e-14)
    return {
        "pass_4": pass_4,
        "max_rel_err": max_rel_err,
        "max_k17_integ_err": max_k17_integ_err,
        "H_star_asymp_mm": H_star_asymp * 1000.0,
        "Be_th_star": Be_th_star,
        "asymp_be_err": asymp_be_err,
        "details": details,
    }


# ======================================================================
# 6. TEST 5: ONSAGER QUADRATIC APPROXIMATION ERROR ACROSS 4 CLIMATES
# ======================================================================
def run_test_5():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    audit_path = os.path.join(repo_root, "data", "linearization_audit.json")
    with open(audit_path, "r", encoding="utf-8") as f:
        climates = json.load(f)["benchmark_climates_audit"]

    rows = []
    max_rel_err_pct = 0.0
    for name, info in climates.items():
        om_in = info["omega_in"]
        T_wb = info["T_wb_C"]
        T_dp = info["T_dp_C"]
        T_film_C = 0.5 * (T_wb + T_dp) + 3.0
        pv_sat_f = p_v_sat_buck(T_film_C)
        om_sat_f = omega_from_pv(pv_sat_f, P_0)
        om_w = om_in + 0.35 * (om_sat_f - om_in)
        pv_w, _ = pv_pa_from_omega(om_w, P_0)

        s_exact = R_V * math.log(pv_sat_f / pv_w)
        om_bar = 0.5 * (om_sat_f + om_w)
        s_onsager = (R_V / om_bar) * (om_sat_f - om_w)
        rel_err_pct = abs(s_onsager - s_exact) / abs(s_exact) * 100.0
        max_rel_err_pct = max(max_rel_err_pct, rel_err_pct)
        rows.append((name, T_film_C, om_sat_f * 1000.0, om_w * 1000.0, s_exact, s_onsager, rel_err_pct))

    return {"rows": rows, "max_rel_err_pct": max_rel_err_pct}


def main() -> int:
    t12 = run_test_1_and_2()
    t3 = run_test_3()
    t4 = run_test_4()
    t5 = run_test_5()

    all_pass = t12["pass_1"] and t12["pass_2"] and t3["pass_3"] and t4["pass_4"]

    print("=== Phase 2 Closure & Analytical KKT Spot-Check (GENUINE — Audited v2.1) ===")
    print(f"Test 1 (Energy & Gibbs-Duhem < 1e-12): {'PASS' if t12['pass_1'] else 'FAIL'} "
          f"| energy_res={t12['rel_energy_res']:.3e} | entropy_res={t12['rel_entropy_res']:.3e} | chem_eq={t12['max_chem_eq_err']:.3e}")
    print(f"Test 2 (Gouy-Stodola < 1e-12):         {'PASS' if t12['pass_2'] else 'FAIL'} "
          f"| exergy_res={t12['rel_exergy_res']:.3e} | ex_ch_id_err={t12['ex_ch_id_err']:.3e}")
    print(f"Test 3 (C*=1 Continuity < 1e-10):      {'PASS' if t3['pass_3'] else 'FAIL'} "
          f"| max_err={t3['max_err_all']:.3e} | eps_dp_err={t3['max_err_eps_dp']:.3e} | bdry_jump={t3['max_boundary_jump']:.3e}")
    print(f"Test 4 (KKT Grad/K17/Asymp):           {'PASS' if t4['pass_4'] else 'FAIL'} "
          f"| grad_err={t4['max_rel_err']:.3e} | K17_GL_err={t4['max_k17_integ_err']:.3e} "
          f"| H*={t4['H_star_asymp_mm']:.3f} mm | Be_th*={t4['Be_th_star']:.6f}")
    print(f"Test 5 (Onsager vs Exact Log):         REPORTED | max_rel_err={t5['max_rel_err_pct']:.2f}%")
    print(f"Diagnostic: |p_sat_cc - p_sat_buck| / p_sat_buck at 25°C = {t12['buck_vs_cc_pct']:.3f}%")

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    report_path = os.path.join(repo_root, "data", "phase2_spotcheck_report.md")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)

    lines = [
        "# گزارش اعتبارسنجی عددی بستار ترمودینامیکی و گرادیان تحلیلی KKT (فاز ۲ — نسخه ممیزی‌شده `v2.1`)",
        "# Phase 2 Genuine Mathematical Verification & Analytical KKT Spot-Check Report (Audited `v2.1`)",
        "",
        "> **مرز اعتبارسنجی سه‌مرحله‌ای (Verification vs. Validation Scope):** این گزارش صرفاً **مرحله ۱ (راستی‌آزمایی ریاضی و پیاده‌سازی معادلات/مشتقات)** را پوشش می‌دهد. **مرحله ۲ (اعتبارسنجی فیزیکی حلگر غیرخطی BVP در برابر ۴ بنچمارک آزمایشگاهی)** و **مرحله ۳ (اعتبارسنجی بهینه‌سازی KKT خطی در برابر بهینه غیرخطی روی کل فضای طراحی و اقلیم‌ها)** در فاز ۳ اجرا می‌شوند.",
        "",
        "- **استاندارد کد:** صرفاً کتابخانه استاندارد پایتون ۳ (`math`, `json`, `os`, `sys`) — بدون مقادیر هاردکدشده.",
        "- **انتگرال‌گیری عددی:** کوادراتور ترکیبی گوس–لژاندر ۱۶نقطه‌ای × ۶۴ پنل (`1024` نقطه؛ دقت بهتر از `1e-14`).",
        f"- **وضعیت نهایی:** **`{'ALL 4 GATES PASSED' if all_pass else 'FAILED'}`**",
        "",
        "---",
        "",
        "## ۱. ماتریس قبولی دروازه‌های ۴گانه (Verification Gate Matrix)",
        "",
        "| آزمون (Gate) | شرح آزمون | آستانه قبولی | مقدار محاسبه‌شده | وضعیت |",
        "| :--- | :--- | :---: | :---: | :---: |",
        f"| **Test 1a** | بستار پایستگی انرژی (CV-1 تا CV-3 و کل) | `< 1e-12` | `{t12['rel_energy_res']:.3e}` | `{'PASS' if t12['rel_energy_res'] < 1e-12 else 'FAIL'}` |",
        f"| **Test 1b** | بستار آنتروپی گیبس–دوهم (محلی vs مرزی) | `< 1e-12` | `{t12['rel_entropy_res']:.3e}` | `{'PASS' if t12['rel_entropy_res'] < 1e-12 else 'FAIL'}` |",
        f"| **Test 2** | بستار اگزرژی گوی–ستودولا (با `ex_ch,l`) | `< 1e-12` | `{t12['rel_exergy_res']:.3e}` | `{'PASS' if t12['rel_exergy_res'] < 1e-12 else 'FAIL'}` |",
        f"| **Test 3** | پیوستگی حد هوپیتال و تیلور در $C^*=1$ (روی $\\varepsilon$ و $\\varepsilon_{{dp}}$) | `< 1e-10` | `{t3['max_err_all']:.3e}` | `{'PASS' if t3['pass_3'] else 'FAIL'}` |",
        f"| **Test 4a** | گرادیان تحلیلی KKT ($\\nabla S_{{tot}}$ و $\\nabla Q_{{cool}}$) vs تفاضل مرکزی | `< 1e-6` | `{t4['max_rel_err']:.3e}` | `{'PASS' if t4['max_rel_err'] < 1e-6 else 'FAIL'}` |",
        f"| **Test 4b** | تطابق انتگرال بسته `Eq. (K17)` vs کوادراتور گوس–لژاندر ۱۶×۶۴ | `< 1e-11` | `{t4['max_k17_integ_err']:.3e}` | `{'PASS' if t4['max_k17_integ_err'] < 1e-11 else 'FAIL'}` |",
        f"| **Test 4c** | قانون مجانبی `Eq. (K20)–(K21)`: $H^* = (\\mathcal{{B}}/\\mathcal{{A}})^{{1/4}}$ و $\\mathrm{{Be}}_{{th}}^* = 0.50$ | `< 1e-14` | `Be*={t4['Be_th_star']:.6f}` (`H*={t4['H_star_asymp_mm']:.2f} mm`) | `{'PASS' if t4['asymp_be_err'] < 1e-14 else 'FAIL'}` |",
        f"| **Test 5** | خطای تقریب اونسگر روی ۴ اقلیم مرجع | گزارش کمی | بیشینه `{t5['max_rel_err_pct']:.2f}%` | `REPORTED` |",
        "",
        "---",
        "",
        "## ۲. تفکیک مؤلفه‌های آنتروپی و اگزرژی (Tests 1 & 2 Breakdown)",
        "",
        f"- $\\dot{{S}}_{{gen,\\Delta T}}$ (شامل جمله جنسن و اختلاط آب جبرانی): `{t12['S_dT']:.8f} W/K`",
        f"- $\\dot{{S}}_{{gen,\\Delta \\omega}}$ (نفوذ جرم): `{t12['S_dw']:.8f} W/K`",
        f"- $\\dot{{S}}_{{gen,\\Delta P}}$ (اصطکاک موضعی کانال‌ها): `{t12['S_dP']:.8f} W/K`",
        f"- $\\dot{{S}}_{{gen,turn}}$ (افت دوربرگردان ۱۸۰ درجه در $x=L$): `{t12['S_turn']:.8f} W/K`",
        f"- جمع محلی $\\dot{{S}}_{{gen,local}}$: `{t12['S_gen_local_tot']:.12f} W/K`",
        f"- موازنه مرزی $\\dot{{S}}_{{gen,global}}$: `{t12['S_gen_global_tot']:.12f} W/K`",
        f"- اگزرژی شیمیایی آب جبرانی $-R_v T_0 \\ln(\\mathrm{{RH}}_0)$: `{t12['ex_ch_l_J_kg']:.2f} J/kg` (خطای اتحاد مستقیم: `{t12['ex_ch_id_err']:.3e}`)",
        f"- تلفات اگزرژی مرزی $\\dot{{E}}x_{{in}} + \\dot{{E}}x_{{makeup}} - \\dot{{E}}x_{{sup}} - \\dot{{E}}x_{{exh}}$: `{t12['Ex_dest_balance']:.12f} W`",
        f"- تلفات گوی–ستودولا $T_0 \\dot{{S}}_{{gen,local}}$: `{t12['Ex_dest_gs']:.12f} W`",
        f"- تعادل پتانسیل شیمیایی $g_v(T, p_{{sat,CC}}) - g_l(T)$: بیشینه خطای نسبی `{t12['max_chem_eq_err']:.3e}`",
        f"- اختلاف تشخیصی `p_v_sat_cc` در برابر Buck (1981) در $25^\\circ\\mathrm{{C}}$: `{t12['buck_vs_cc_pct']:.3f}%`",
        "",
        "---",
        "",
        "## ۳. جزئیات پیوستگی $C^*=1$ (Test 3)",
        "",
        f"- بیشینه خطای `eps` در برابر مرجع دقیق ۵۰رقمی (`|δ| ∈ {{1e-4, 1e-6, 1e-8}}`): `{t3['max_err_eps']:.3e}`",
        f"- بیشینه خطای `deps/dN` در برابر مرجع دقیق ۵۰رقمی: `{t3['max_err_dN']:.3e}`",
        f"- بیشینه خطای `deps/dC*` در برابر مرجع دقیق ۵۰رقمی: `{t3['max_err_dC']:.3e}`",
        f"- بیشینه پرش در مرز سوئیچ IEEE-754 (`|δ| = 5e-4 ± 1e-10` با `math.expm1`): `{t3['max_boundary_jump']:.3e}`",
        "",
        "---",
        "",
        "## ۴. مقایسه گرادیان‌های تحلیلی KKT و تفاضل محدود مرکزی (Test 4)",
        "",
        "| نقطه تست | متغیر | $C^*$ | $N$ | گرادیان تحلیلی | تفاضل مرکزی | خطای نسبی |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for label, name, C_s, N, ga, gf, re in t4["details"]:
        lines.append(f"| {label} | `{name}` | `{C_s:.6f}` | `{N:.4f}` | `{ga:.8e}` | `{gf:.8e}` | `{re:.3e}` |")

    lines.extend([
        "",
        "---",
        "",
        "## ۵. خطای تقریب خطی–درجه دوم اونسگر در ۴ اقلیم مرجع (Test 5)",
        "",
        "| اقلیم | $T_{film}\\,(^\\circ\\mathrm{C})$ | $\\omega_{sat,f}\\,(\\mathrm{g/kg})$ | $\\omega_w\\,(\\mathrm{g/kg})$ | دقیق لگاریتمی `J/(kg·K)` | تقریب اونسگر `J/(kg·K)` | خطای نسبی (%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for name, Tf, osf, ow, se, so, errp in t5["rows"]:
        lines.append(f"| {name} | `{Tf:.2f}` | `{osf:.3f}` | `{ow:.3f}` | `{se:.4f}` | `{so:.4f}` | `{errp:.2f}%` |")

    lines.extend([
        "",
        "---",
        "*تولیدشده توسط `scripts/06_phase2_closure_and_kkt_spotcheck.py` (بدون هیچ مقدار شبیه‌سازی‌شده یا هاردکدشده).*",
    ])

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Saved genuine report to {report_path}")

    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
