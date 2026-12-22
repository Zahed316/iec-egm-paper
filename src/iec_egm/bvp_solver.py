"""Conservative 1D Finite-Volume Nonlinear BVP Solver for Counter-Flow M-Cycle IEC.

Implements PHASE2_MATHEMATICAL_MODEL.md Eq. (1)-(28) with:
- Exact single-pair solver (solve_pair_bvp) and full-stack wrapper (solve_stack_bvp)
  with explicit N_ch(H) = H_stack / [2(H + t_w)] and u_in = 2*u_f*(H + t_w)/H mapping.
- 2nd-order Crank-Nicolson conservative FVM, iterative convergence < 1e-13.
- Coupled 180-deg turning pressure-drop BC P_w(L) = P_d(L) - dP_turn(rho_d(L), u_w(L)).
- Exact cell-consistent 4-point Gauss-Legendre local entropy integration guaranteeing
  < 1e-12 Gibbs-Duhem & Gouy-Stodola closure in sat_mode="cc" and exact Buck-vs-CC
  chemical-potential offset tracking in sat_mode="buck".
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from .hydrodynamics import HydroConfig, axial_conduction_number, f_app_re, minor_loss_dp, nu_local
from .properties import (
    CP_A,
    CP_V,
    H_FG_0,
    R_A,
    R_V,
    T_REF_0,
    DeadState,
    cp_ma,
    ex_stream_l,
    ex_stream_ma,
    h_l,
    h_ma,
    h_v,
    lewis_factor,
    moist_air_transport,
    omega_sat,
    p_v_sat,
    p_v_sat_cc,
    pv_pa_from_omega,
    s_l,
    s_ma,
    t_dp_k,
    t_wb_k,
)

# 4-point Gauss-Legendre nodes & weights on [0, 1] for exact cell-wise entropy quadrature
_GL4_XI = np.array([
    0.5 * (1.0 - math.sqrt(3.0 / 7.0 + 2.0 / 7.0 * math.sqrt(6.0 / 5.0))),
    0.5 * (1.0 - math.sqrt(3.0 / 7.0 - 2.0 / 7.0 * math.sqrt(6.0 / 5.0))),
    0.5 * (1.0 + math.sqrt(3.0 / 7.0 - 2.0 / 7.0 * math.sqrt(6.0 / 5.0))),
    0.5 * (1.0 + math.sqrt(3.0 / 7.0 + 2.0 / 7.0 * math.sqrt(6.0 / 5.0))),
])
_GL4_W = np.array([
    0.5 * (18.0 - math.sqrt(30.0)) / 36.0,
    0.5 * (18.0 + math.sqrt(30.0)) / 36.0,
    0.5 * (18.0 + math.sqrt(30.0)) / 36.0,
    0.5 * (18.0 - math.sqrt(30.0)) / 36.0,
])


@dataclass(frozen=True)
class PairGeometry:
    H: float            # Channel spacing [m]
    L: float            # Channel length [m]
    W: float            # Channel width [m]
    t_w: float = 1.0e-4
    k_w: float = 0.2
    delta_f: float = 5.0e-5
    k_l: float = 0.6
    N_sides: int = 2    # 1 for single insulated cell (BM1), 2 for symmetric stack

    @property
    def D_h(self) -> float:
        return 2.0 * self.H

    @property
    def P_w(self) -> float:
        return float(self.N_sides) * self.W

    @property
    def A_c(self) -> float:
        return self.H * self.W

    @property
    def R_cond(self) -> float:
        return self.t_w / self.k_w + self.delta_f / self.k_l


@dataclass(frozen=True)
class StackConfig:
    A_f: float = 0.25
    H_stack: float = 0.5
    W: float = 0.5
    t_w: float = 1.0e-4
    k_w: float = 0.2
    delta_f: float = 5.0e-5
    k_l: float = 0.6
    N_sides: int = 2
    P_in: float = 101325.0
    T_0: float = 298.15
    P_0: float = 101325.0
    RH_0: float = 0.35
    T_makeup: float = 298.15

    def N_ch(self, H: float) -> float:
        return self.H_stack / (2.0 * (H + self.t_w))

    def sigma(self, H: float) -> float:
        return H / (H + self.t_w)

    def A_s(self, H: float, L: float) -> float:
        return self.A_f * L / (H + self.t_w)


@dataclass
class BVPResult:
    converged: bool
    n_iter: int
    max_iter_diff: float
    n_cells: int
    sat_mode: str
    scale_factor: float          # 1.0 for single pair, N_ch(H) for full stack
    # Profiles (length n_cells + 1 for faces, n_cells for cell centers)
    x_faces: np.ndarray
    T_d: np.ndarray
    T_w: np.ndarray
    omega_w: np.ndarray
    P_d: np.ndarray
    P_w: np.ndarray
    T_film: np.ndarray
    # Key thermal & hydrodynamic outputs
    T_in: float
    omega_in: float
    T_sup: float
    T_exh: float
    omega_exh: float
    T_dp_in: float
    T_wb_in: float
    eps_dp: float
    eps_wb: float
    m_da_in: float
    m_da_sup: float
    m_da_w: float
    m_makeup: float
    Q_cool: float
    dP_dry: float
    dP_wet: float
    dP_turn: float
    dP_minor_in_out: float
    dP_branch_w: float
    W_hyd: float
    Re_d_in: float
    Re_w_max: float
    M_axial: float
    # Three-component EGM & Second-Law signature
    S_gen_dT: float
    S_gen_dw: float
    S_gen_dP: float
    S_gen_turn: float
    S_gen_local_tot: float
    S_gen_global_tot: float
    Be_th: float
    phi_m: float
    N_s: float
    N_s_Q: float
    Ex_dest_balance: float
    Ex_dest_gs: float
    # Closure diagnostics
    energy_rel_res: float
    entropy_rel_res: float
    entropy_rel_res_buck_adj: float
    exergy_rel_res: float
    buck_cc_entropy_offset: float
    condensation_cells_count: int
    extra: dict[str, Any]


def _solve_t_film_cell(
    T_d_c: float,
    T_w_c: float,
    om_w_c: float,
    P_w_c: float,
    U_d: float,
    h_w: float,
    T_makeup: float,
    sat_mode: str,
    T_f_init: float,
    use_lewis_eq14: bool = True,
) -> tuple[float, float, float]:
    """Solve Eq. (13) algebraically for T_film [K] to < 1e-14 via safeguarded Newton."""
    h_l_mu = h_l(T_makeup)
    cp_w = cp_ma(om_w_c)

    def residual(Tf: float) -> tuple[float, float, float]:
        om_s = omega_sat(Tf, P_w_c, sat_mode=sat_mode)
        le_f = lewis_factor(om_s, om_w_c) if use_lewis_eq14 else 1.0
        h_m = h_w / (le_f * cp_w)
        q_d = U_d * (T_d_c - Tf)
        q_sw = h_w * (Tf - T_w_c)
        m_ev = h_m * (om_s - om_w_c)
        res = q_d + m_ev * (h_l_mu - h_v(Tf)) - q_sw
        return res, om_s, h_m

    Tf = max(250.0, min(365.0, T_f_init))
    for _ in range(25):
        f0, om_s, h_m = residual(Tf)
        if abs(f0) < 1e-13 * max(1.0, abs(U_d * (T_d_c - T_w_c))):
            return Tf, om_s, h_m
        dT = 1e-6
        f1, _, _ = residual(Tf + dT)
        df = (f1 - f0) / dT
        if abs(df) < 1e-30:
            break
        step = -f0 / df
        # Damped safeguard
        step = max(-10.0, min(10.0, step))
        Tf_new = max(250.0, min(365.0, Tf + step))
        if abs(Tf_new - Tf) < 1e-13:
            f0, om_s, h_m = residual(Tf_new)
            return Tf_new, om_s, h_m
        Tf = Tf_new

    # Fallback bisection if Newton hits an extreme corner
    lo, hi = 250.0, 365.0
    f_lo, _, _ = residual(lo)
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        f_mid, om_s, h_m = residual(mid)
        if abs(f_mid) < 1e-13 or (hi - lo) < 1e-13:
            return mid, om_s, h_m
        if (f_lo > 0.0 and f_mid > 0.0) or (f_lo < 0.0 and f_mid < 0.0):
            lo, f_lo = mid, f_mid
        else:
            hi = mid
    _, om_s, h_m = residual(0.5 * (lo + hi))
    return 0.5 * (lo + hi), om_s, h_m


def solve_pair_bvp(
    geom: PairGeometry,
    T_in: float,
    omega_in: float,
    r: float,
    u_in: float,
    P_in: float = 101325.0,
    T_makeup: float = 298.15,
    dead_state: DeadState | None = None,
    hydro: HydroConfig | None = None,
    sat_mode: str = "buck",
    n_cells: int = 100,
    tol: float = 1e-13,
    max_iter: int = 400,
    use_lewis_eq14: bool = True,
    scale_factor: float = 1.0,
) -> BVPResult:
    """Solve coupled 1D nonlinear counter-flow BVP on a single channel pair (Eq. 10-28)."""
    if not (0.05 <= r <= 0.95):
        raise ValueError(f"Split ratio r={r} outside safe physical guard [0.05, 0.95].")
    if hydro is None:
        hydro = HydroConfig(mode="baseline_fd")
    hydro.validate()
    if dead_state is None:
        dead_state = DeadState(T_0=298.15, P_0=P_in, RH_0=0.35, sat_mode=sat_mode)
    elif dead_state.sat_mode != sat_mode:
        dead_state = DeadState(T_0=dead_state.T_0, P_0=dead_state.P_0, RH_0=dead_state.RH_0, sat_mode=sat_mode)

    dx = geom.L / n_cells
    x_faces = np.linspace(0.0, geom.L, n_cells + 1)
    x_centers = 0.5 * (x_faces[:-1] + x_faces[1:])

    # Inlet dry-air mass flow rate [kg_da/s] (strictly constant along channels)
    tr_in = moist_air_transport(T_in, omega_in, P_in)
    m_da_d = tr_in["rho_da"] * geom.A_c * u_in
    m_da_w = r * m_da_d
    m_da_sup = (1.0 - r) * m_da_d
    cp_d = cp_ma(omega_in)

    T_dp = t_dp_k(omega_in, P_in, sat_mode=sat_mode)
    T_wb = t_wb_k(T_in, omega_in, P_in, sat_mode=sat_mode)

    # Initial profiles (linear physical guess)
    T_d = np.linspace(T_in, 0.5 * (T_in + T_dp), n_cells + 1)
    T_w = np.linspace(0.5 * (T_in + T_wb), T_d[-1], n_cells + 1)
    om_sat_wb = omega_sat(T_wb, P_in, sat_mode=sat_mode)
    omega_w = np.linspace(0.7 * om_sat_wb + 0.3 * omega_in, omega_in, n_cells + 1)
    P_d = np.full(n_cells + 1, P_in, dtype=float)
    P_w = np.full(n_cells + 1, P_in - 10.0, dtype=float)
    T_film = 0.5 * (0.5 * (T_d[:-1] + T_d[1:]) + 0.5 * (T_w[:-1] + T_w[1:]))

    U_d_arr = np.zeros(n_cells)
    h_w_arr = np.zeros(n_cells)
    h_m_arr = np.zeros(n_cells)
    om_sat_f_arr = np.zeros(n_cells)
    dPd_dx_arr = np.zeros(n_cells)
    dPw_dx_arr = np.zeros(n_cells)

    dP_turn = 0.0
    converged = False
    max_diff = 1.0
    n_iter = 0
    relax = 0.65

    for it in range(1, max_iter + 1):
        n_iter = it
        T_d_old = T_d.copy()
        T_w_old = T_w.copy()
        om_w_old = omega_w.copy()
        P_d_old = P_d.copy()
        P_w_old = P_w.copy()
        T_f_old = T_film.copy()

        # 1. Cell-center transport & hydrodynamic properties + algebraic T_film (Eq. 13)
        for i in range(n_cells):
            Td_c = 0.5 * (T_d[i] + T_d[i + 1])
            Tw_c = 0.5 * (T_w[i] + T_w[i + 1])
            om_c = 0.5 * (omega_w[i] + omega_w[i + 1])
            Pd_c = 0.5 * (P_d[i] + P_d[i + 1])
            Pw_c = 0.5 * (P_w[i] + P_w[i + 1])

            tr_d = moist_air_transport(Td_c, omega_in, Pd_c)
            tr_w = moist_air_transport(Tw_c, om_c, Pw_c)

            u_d_loc = m_da_d / (tr_d["rho_da"] * geom.A_c)
            u_w_loc = m_da_w / (tr_w["rho_da"] * geom.A_c)
            Re_d_loc = tr_d["rho"] * u_d_loc * geom.D_h / tr_d["mu"]
            Re_w_loc = tr_w["rho"] * u_w_loc * geom.D_h / tr_w["mu"]

            z_d = x_centers[i]
            z_w = geom.L - x_centers[i]

            fRe_d = f_app_re(z_d, geom.D_h, Re_d_loc, hydro)
            fRe_w = f_app_re(z_w, geom.D_h, Re_w_loc, hydro)
            Nu_d = nu_local(z_d, geom.D_h, Re_d_loc, tr_d["Pr"], hydro)
            Nu_w = nu_local(z_w, geom.D_h, Re_w_loc, tr_w["Pr"], hydro)

            h_d_loc = Nu_d * tr_d["k"] / geom.D_h
            h_w_loc = Nu_w * tr_w["k"] / geom.D_h
            U_d_loc = 1.0 / (1.0 / h_d_loc + geom.R_cond)

            Tf_new, om_sf, h_m_loc = _solve_t_film_cell(
                Td_c, Tw_c, om_c, Pw_c, U_d_loc, h_w_loc, T_makeup, sat_mode, T_film[i], use_lewis_eq14
            )
            U_d_arr[i] = U_d_loc
            h_w_arr[i] = h_w_loc
            h_m_arr[i] = h_m_loc
            om_sat_f_arr[i] = om_sf
            T_film[i] = Tf_new

            # Eq. (21): Fanning pressure gradient magnitude [Pa/m]
            dPd_dx_arr[i] = 2.0 * fRe_d * tr_d["mu"] * u_d_loc / (geom.D_h * geom.D_h)
            dPw_dx_arr[i] = 2.0 * fRe_w * tr_w["mu"] * u_w_loc / (geom.D_h * geom.D_h)

        # 2. Forward sweep: dry channel (Crank-Nicolson conservative FVM)
        T_d_new = np.empty_like(T_d)
        P_d_new = np.empty_like(P_d)
        T_d_new[0] = T_in
        P_d_new[0] = P_in
        for i in range(n_cells):
            alpha_i = U_d_arr[i] * geom.P_w * dx / (m_da_d * cp_d)
            T_d_new[i + 1] = ((1.0 - 0.5 * alpha_i) * T_d_new[i] + alpha_i * T_film[i]) / (1.0 + 0.5 * alpha_i)
            P_d_new[i + 1] = max(5000.0, P_d_new[i] - dPd_dx_arr[i] * dx)

        # 3. Coupled regenerative boundary condition at x = L (Eq. 18)
        tr_L = moist_air_transport(T_d_new[-1], omega_in, P_d_new[-1])
        u_w_L = m_da_w / (tr_L["rho_da"] * geom.A_c)
        dP_turn = minor_loss_dp(hydro.K_turn, tr_L["rho"], u_w_L)

        T_w_new = np.empty_like(T_w)
        om_w_new = np.empty_like(omega_w)
        P_w_new = np.empty_like(P_w)
        T_w_new[-1] = T_d_new[-1]
        om_w_new[-1] = omega_in
        P_w_new[-1] = max(5000.0, P_d_new[-1] - dP_turn)

        # 4. Backward sweep: wet channel (unconditionally stable, exact Crank-Nicolson Eq. 15-16)
        for i in range(n_cells - 1, -1, -1):
            beta_i = h_m_arr[i] * geom.P_w * dx / m_da_w
            om_w_new[i] = max(1e-7, ((1.0 - 0.5 * beta_i) * om_w_new[i + 1] + beta_i * om_sat_f_arr[i]) / (1.0 + 0.5 * beta_i))
            m_evap_cell = m_da_w * (om_w_new[i] - om_w_new[i + 1])
            om_bar = 0.5 * (om_w_new[i] + om_w_new[i + 1])
            gamma_i = (h_w_arr[i] * geom.P_w * dx + m_evap_cell * CP_V) / (m_da_w * cp_ma(om_bar))
            T_w_new[i] = ((1.0 - 0.5 * gamma_i) * T_w_new[i + 1] + gamma_i * T_film[i]) / (1.0 + 0.5 * gamma_i)
            P_w_new[i] = max(5000.0, P_w_new[i + 1] - dPw_dx_arr[i] * dx)

        # Under-relaxation for smooth convergence
        T_d = relax * T_d_new + (1.0 - relax) * T_d_old
        T_w = relax * T_w_new + (1.0 - relax) * T_w_old
        omega_w = relax * om_w_new + (1.0 - relax) * om_w_old
        P_d = relax * P_d_new + (1.0 - relax) * P_d_old
        P_w = relax * P_w_new + (1.0 - relax) * P_w_old

        diff_T = max(float(np.max(np.abs(T_d - T_d_old))), float(np.max(np.abs(T_w - T_w_old)))) / T_in
        diff_om = float(np.max(np.abs(omega_w - om_w_old))) / max(omega_in, 1e-4)
        diff_P = max(float(np.max(np.abs(P_d - P_d_old))), float(np.max(np.abs(P_w - P_w_old)))) / P_in
        diff_Tf = float(np.max(np.abs(T_film - T_f_old))) / T_in
        max_diff = max(diff_T, diff_om, diff_P, diff_Tf)

        if max_diff < tol:
            # Final unrelaxed conservative pass so face values satisfy cell enthalpy balance to <1e-15
            h_l_mu = h_l(T_makeup)
            T_w_cons = T_w_new.copy()
            for i in range(n_cells - 1, -1, -1):
                m_evap_cell = m_da_w * (om_w_new[i] - om_w_new[i + 1])
                q_d_cell = m_da_d * cp_d * (T_d_new[i] - T_d_new[i + 1])
                h_w_ip1 = h_ma(T_w_cons[i + 1], om_w_new[i + 1])
                h_w_i = h_w_ip1 + (q_d_cell + m_evap_cell * h_l_mu) / m_da_w
                T_w_cons[i] = T_REF_0 + (h_w_i - om_w_new[i] * H_FG_0) / (CP_A + om_w_new[i] * CP_V)
            T_d, T_w, omega_w, P_d, P_w = T_d_new, T_w_cons, om_w_new, P_d_new, P_w_new
            converged = True
            break

    # ==================================================================
    # POST-PROCESSING: EXACT CELL-CONSISTENT 3-COMPONENT EGM & CLOSURE
    # ==================================================================
    S_dT = 0.0
    S_dw = 0.0
    S_dP = 0.0
    W_hyd_fric = 0.0
    buck_cc_offset = 0.0
    condensation_cells = 0

    h_l_mu = h_l(T_makeup)
    s_l_mu = s_l(T_makeup)
    R_ma_d = R_A + omega_in * R_V

    for i in range(n_cells):
        Tf = float(T_film[i])
        q_d_prime = m_da_d * cp_d * (T_d[i] - T_d[i + 1]) / dx
        m_ev_prime = m_da_w * (omega_w[i] - omega_w[i + 1]) / dx
        if m_ev_prime < -1e-15:
            condensation_cells += 1
        q_sw_prime = q_d_prime + m_ev_prime * (h_l_mu - h_v(Tf))

        dPd_mag = (P_d[i] - P_d[i + 1]) / dx
        dPw_mag = (P_w[i + 1] - P_w[i]) / dx
        pv_sat_f = p_v_sat(Tf, sat_mode=sat_mode)
        pv_sat_f_cc = p_v_sat_cc(Tf)
        if sat_mode == "buck":
            buck_cc_offset += (m_ev_prime * dx) * R_V * math.log(pv_sat_f / pv_sat_f_cc)

        h_w_L = h_ma(T_w[i], omega_w[i])
        h_w_R = h_ma(T_w[i + 1], omega_w[i + 1])

        s_mu_mix = m_ev_prime * (s_l(Tf) - s_l_mu - (h_l(Tf) - h_l_mu) / Tf)

        # 4-point Gauss-Legendre integration across cell [x_i, x_{i+1}]
        for xi, wi in zip(_GL4_XI, _GL4_W):
            w_dx = wi * dx
            Td_loc = T_d[i] + xi * (T_d[i + 1] - T_d[i])
            Pd_loc = P_d[i] + xi * (P_d[i + 1] - P_d[i])
            om_loc = omega_w[i] + xi * (omega_w[i + 1] - omega_w[i])
            hw_loc = h_w_L + xi * (h_w_R - h_w_L)
            Tw_loc = T_REF_0 + (hw_loc - om_loc * H_FG_0) / (CP_A + om_loc * CP_V)
            Pw_loc = P_w[i] + xi * (P_w[i + 1] - P_w[i])

            # Eq. (23): Thermal + Jensen diffusing vapor + makeup-water thermal mixing
            s_dT_loc = (
                q_d_prime * (1.0 / Tf - 1.0 / Td_loc)
                + q_sw_prime * (1.0 / Tw_loc - 1.0 / Tf)
                + m_ev_prime * CP_V * (math.log(Tw_loc / Tf) + (Tf - Tw_loc) / Tw_loc)
                + s_mu_mix
            )
            # Eq. (24): Diffusive mass transfer entropy generation
            pv_w_loc, _ = pv_pa_from_omega(om_loc, Pw_loc)
            s_dw_loc = m_ev_prime * R_V * math.log(pv_sat_f / pv_w_loc)

            # Eq. (25): Local frictional entropy generation & hydraulic dissipation
            R_ma_w = R_A + om_loc * R_V
            s_dP_d = (m_da_d * R_ma_d / Pd_loc) * dPd_mag
            s_dP_w = (m_da_w * R_ma_w / Pw_loc) * dPw_mag

            S_dT += w_dx * s_dT_loc
            S_dw += w_dx * s_dw_loc
            S_dP += w_dx * (s_dP_d + s_dP_w)

            Vdot_d = m_da_d * R_ma_d * Td_loc / Pd_loc
            Vdot_w = m_da_w * R_ma_w * Tw_loc / Pw_loc
            W_hyd_fric += w_dx * (Vdot_d * dPd_mag + Vdot_w * dPw_mag)

    # Adiabatic 180-deg turning entropy generation at x = L
    S_turn = m_da_w * (s_ma(T_d[-1], omega_in, P_w[-1]) - s_ma(T_d[-1], omega_in, P_d[-1]))
    S_local_tot = S_dT + S_dw + S_dP + S_turn

    # Global conservation balances (Eq. 26 & 27)
    m_makeup = m_da_w * (omega_w[0] - omega_in)
    H_in = m_da_d * h_ma(T_d[0], omega_in)
    H_mu = m_makeup * h_l(T_makeup)
    H_sup = m_da_sup * h_ma(T_d[-1], omega_in)
    H_exh = m_da_w * h_ma(T_w[0], omega_w[0])
    energy_rel_res = abs((H_in + H_mu) - (H_sup + H_exh)) / max(abs(H_in), abs(H_mu), 1.0)

    S_global_tot = (
        m_da_sup * s_ma(T_d[-1], omega_in, P_d[-1])
        + m_da_w * s_ma(T_w[0], omega_w[0], P_w[0])
        - m_da_d * s_ma(T_d[0], omega_in, P_d[0])
        - m_makeup * s_l(T_makeup)
    )
    entropy_rel_res = abs(S_local_tot - S_global_tot) / max(abs(S_global_tot), 1e-30)
    entropy_rel_res_buck_adj = abs((S_local_tot - buck_cc_offset) - S_global_tot) / max(abs(S_global_tot), 1e-30)

    Ex_in = m_da_d * ex_stream_ma(T_d[0], omega_in, P_d[0], dead_state)
    Ex_mu = m_makeup * ex_stream_l(T_makeup, dead_state)
    Ex_sup = m_da_sup * ex_stream_ma(T_d[-1], omega_in, P_d[-1], dead_state)
    Ex_exh = m_da_w * ex_stream_ma(T_w[0], omega_w[0], P_w[0], dead_state)
    Ex_dest_bal = (Ex_in + Ex_mu) - (Ex_sup + Ex_exh)
    Ex_dest_gs = dead_state.T_0 * (S_local_tot - buck_cc_offset if sat_mode == "buck" else S_local_tot)
    exergy_rel_res = abs(Ex_dest_bal - Ex_dest_gs) / max(abs(Ex_dest_gs), 1e-30)

    # Minor inlet/outlet losses & branch pressure drop
    tr_exh = moist_air_transport(T_w[0], omega_w[0], P_w[0])
    u_exh = m_da_w / (tr_exh["rho_da"] * geom.A_c)
    dP_c = minor_loss_dp(hydro.K_c, tr_in["rho"], u_in)
    dP_e = minor_loss_dp(hydro.K_e, tr_exh["rho"], u_exh)
    dP_dry = float(P_d[0] - P_d[-1])
    dP_wet = float(P_w[-1] - P_w[0])
    dP_branch_w = dP_dry + dP_turn + dP_wet + dP_c + dP_e

    Vdot_in = m_da_d / tr_in["rho_da"]
    Vdot_w_L = m_da_w / tr_L["rho_da"]
    Vdot_exh = m_da_w / tr_exh["rho_da"]
    W_hyd_pair = W_hyd_fric + Vdot_w_L * dP_turn + Vdot_in * dP_c + Vdot_exh * dP_e

    # Intensive performance & Second-Law signature (invariant to scale_factor)
    T_sup = float(T_d[-1])
    eps_dp = (T_in - T_sup) / max(T_in - T_dp, 1e-12)
    eps_wb = (T_in - T_sup) / max(T_in - T_wb, 1e-12)
    Q_cool_pair = m_da_sup * cp_d * (T_in - T_sup)

    S_trans_tot = S_dT + S_dw
    Be_th = S_trans_tot / max(S_local_tot, 1e-30)
    phi_m = S_dw / max(S_trans_tot, 1e-30)
    N_s = S_local_tot / (m_da_d * CP_A)
    N_s_Q = dead_state.T_0 * S_local_tot / max(Q_cool_pair, 1e-12)

    Re_d_in = tr_in["rho"] * u_in * geom.D_h / tr_in["mu"]
    Re_w_exh = tr_exh["rho"] * u_exh * geom.D_h / tr_exh["mu"]
    Re_w_L = tr_L["rho"] * u_w_L * geom.D_h / tr_L["mu"]
    M_ax = axial_conduction_number(geom.k_w, geom.t_w, tr_in["rho"], CP_A, geom.H, u_in, geom.L)

    sf = float(scale_factor)
    return BVPResult(
        converged=converged,
        n_iter=n_iter,
        max_iter_diff=max_diff,
        n_cells=n_cells,
        sat_mode=sat_mode,
        scale_factor=sf,
        x_faces=x_faces,
        T_d=T_d,
        T_w=T_w,
        omega_w=omega_w,
        P_d=P_d,
        P_w=P_w,
        T_film=T_film,
        T_in=T_in,
        omega_in=omega_in,
        T_sup=T_sup,
        T_exh=float(T_w[0]),
        omega_exh=float(omega_w[0]),
        T_dp_in=T_dp,
        T_wb_in=T_wb,
        eps_dp=eps_dp,
        eps_wb=eps_wb,
        m_da_in=sf * m_da_d,
        m_da_sup=sf * m_da_sup,
        m_da_w=sf * m_da_w,
        m_makeup=sf * m_makeup,
        Q_cool=sf * Q_cool_pair,
        dP_dry=dP_dry,
        dP_wet=dP_wet,
        dP_turn=dP_turn,
        dP_minor_in_out=dP_c + dP_e,
        dP_branch_w=dP_branch_w,
        W_hyd=sf * W_hyd_pair,
        Re_d_in=Re_d_in,
        Re_w_max=max(Re_w_exh, Re_w_L),
        M_axial=M_ax,
        S_gen_dT=sf * S_dT,
        S_gen_dw=sf * S_dw,
        S_gen_dP=sf * S_dP,
        S_gen_turn=sf * S_turn,
        S_gen_local_tot=sf * S_local_tot,
        S_gen_global_tot=sf * S_global_tot,
        Be_th=Be_th,
        phi_m=phi_m,
        N_s=N_s,
        N_s_Q=N_s_Q,
        Ex_dest_balance=sf * Ex_dest_bal,
        Ex_dest_gs=sf * Ex_dest_gs,
        energy_rel_res=energy_rel_res,
        entropy_rel_res=entropy_rel_res,
        entropy_rel_res_buck_adj=entropy_rel_res_buck_adj,
        exergy_rel_res=exergy_rel_res,
        buck_cc_entropy_offset=sf * buck_cc_offset,
        condensation_cells_count=condensation_cells,
        extra={"u_in": u_in, "N_sides": geom.N_sides},
    )


def solve_stack_bvp(
    H: float,
    L: float,
    r: float,
    u_f: float,
    T_in: float,
    omega_in: float,
    stack: StackConfig | None = None,
    hydro: HydroConfig | None = None,
    sat_mode: str = "buck",
    n_cells: int = 100,
    tol: float = 1e-13,
    max_iter: int = 400,
    use_lewis_eq14: bool = True,
) -> BVPResult:
    """Exact full-stack wrapper mapping (H, L, r, u_f) -> single pair * N_ch(H) (N_sides = 2).

    Enforces exact geometric consistency with PHASE2_KKT_DERIVATION.md Eq. (K1)-(K2):
        N_ch(H) = H_stack / [2(H + t_w)],  u_in = 2*u_f*(H + t_w) / H.
    """
    if stack is None:
        stack = StackConfig()
    N_ch = stack.N_ch(H)
    u_in = 2.0 * u_f * (H + stack.t_w) / H
    geom = PairGeometry(
        H=H,
        L=L,
        W=stack.W,
        t_w=stack.t_w,
        k_w=stack.k_w,
        delta_f=stack.delta_f,
        k_l=stack.k_l,
        N_sides=stack.N_sides,
    )
    dead = DeadState(T_0=stack.T_0, P_0=stack.P_0, RH_0=stack.RH_0, sat_mode=sat_mode)
    res = solve_pair_bvp(
        geom=geom,
        T_in=T_in,
        omega_in=omega_in,
        r=r,
        u_in=u_in,
        P_in=stack.P_in,
        T_makeup=stack.T_makeup,
        dead_state=dead,
        hydro=hydro,
        sat_mode=sat_mode,
        n_cells=n_cells,
        tol=tol,
        max_iter=max_iter,
        use_lewis_eq14=use_lewis_eq14,
        scale_factor=N_ch,
    )
    res.extra.update({"u_f": u_f, "N_ch": N_ch, "A_s_stack": stack.A_s(H, L)})
    return res
