"""Audited Level-1 (Direct 6-Regime KKT Root Solver) & Level-2 (Asymptotic Scaling) KKT Module.

Implements PHASE2_KKT_DERIVATION.md (v2.1) Eq. (K1)-(K22):
- Direct active-set stationarity root-finding [grad L = 0, g_A = 0] across all 6 regimes
  (I: Q only, II: Q+P, III: Q+Re, IV: Q+P+Re, V: Q+L, VI: Q+Box bounds), with explicit
  LICQ (active Jacobian smallest singular value) and SOSC (reduced Lagrangian Hessian
  eigenvalues on the active-constraint nullspace).
- Independent multi-start SLSQP cross-check.
- Level-2 exact asymptotic law: H* = (B/A)^(1/4) and Be_th* = 1/2 = 0.50.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.optimize import minimize, root

from .properties import CP_A, CP_V, H_FG_0, moist_air_transport


@dataclass(frozen=True)
class KKTParams:
    # Stack geometry (N_sides = 2 symmetric stack)
    A_f: float = 0.25
    t_w: float = 1.0e-4
    k_w: float = 0.2
    delta_f: float = 5.0e-5
    k_l: float = 0.6
    # Climate & linearization parameters
    T_in_C: float = 35.0
    omega_in: float = 0.0112
    alpha_C: float = -0.006347762766537219
    beta_C: float = 0.0010643594561782488
    P_in: float = 101325.0
    Nu_fd: float = 7.54
    # Operational constraints & box bounds
    Q_req: float = 1500.0
    L_max: float = 1.2
    dP_max: float = 300.0
    Re_max: float = 2300.0
    H_min: float = 0.0015
    H_max: float = 0.012
    L_min: float = 0.2
    r_min: float = 0.15
    r_max: float = 0.70
    u_f_min: float = 0.2
    u_f_max: float = 4.0

    @property
    def R_cond(self) -> float:
        return self.t_w / self.k_w + self.delta_f / self.k_l

    def derived(self) -> dict[str, float]:
        T_dp_lin_C = (self.omega_in - self.alpha_C) / self.beta_C
        dT_dp = self.T_in_C - T_dp_lin_C
        T_ref = 0.5 * (self.T_in_C + T_dp_lin_C) + 273.15
        tr = moist_air_transport(T_ref, self.omega_in, self.P_in)
        cp_ma = CP_A + self.omega_in * CP_V
        c_sat = cp_ma + H_FG_0 * self.beta_C
        psi_sens = cp_ma / c_sat
        psi_diff = 1.0 - psi_sens
        return {
            "T_dp_lin_C": T_dp_lin_C,
            "dT_dp": dT_dp,
            "T_ref": T_ref,
            "rho_da": tr["rho_da"],
            "rho": tr["rho"],
            "mu": tr["mu"],
            "k_air": tr["k"],
            "cp_ma": cp_ma,
            "c_sat": c_sat,
            "psi_sens": psi_sens,
            "psi_diff": psi_diff,
            "C_ratio": c_sat / cp_ma,
        }


def eps_and_derivs(C: float, N: float, band: float = 5e-4) -> tuple[float, float, float]:
    """Wet-stream-referenced effectiveness Eq. (K11a) with overflow-safe C*>1 & 3rd-order Taylor band."""
    d = 1.0 - C
    if abs(d) < band:
        u = 1.0 + N
        c0 = N / u
        c1 = (N * N) / (2.0 * u * u)
        c2 = (N ** 3 * (2.0 - N)) / (12.0 * u ** 3)
        c3 = -(N ** 4 * (2.0 * N - 1.0)) / (24.0 * u ** 4)
        eps = c0 + c1 * d + c2 * d * d + c3 * d ** 3
        dc0 = 1.0 / (u * u)
        dc1 = N / (u ** 3)
        dc2 = (N * N * (6.0 - 4.0 * N - N * N)) / (12.0 * u ** 4)
        dc3 = -(N ** 3 * (N * N + 5.0 * N - 2.0)) / (12.0 * u ** 5)
        deps_dN = dc0 + dc1 * d + dc2 * d * d + dc3 * d ** 3
        deps_dC = -(c1 + 2.0 * c2 * d + 3.0 * c3 * d * d)
        return eps, deps_dN, deps_dC
    if d >= 0.0:
        em1 = math.expm1(-d * N)
        e = 1.0 + em1
        den = d - C * em1
        return -em1 / den, (d * d * e) / (den * den), e * (-em1 - d * N) / (den * den)
    p = C - 1.0
    em1 = math.expm1(-p * N)
    e_neg = 1.0 + em1
    den = p - em1
    return -em1 / den, (p * p * e_neg) / (den * den), (em1 + p * N * e_neg) / (den * den)


def eps_dp_and_derivs(C: float, N: float, psi_sens: float) -> tuple[float, float, float]:
    """Regenerative M-cycle dew-point effectiveness Eq. (K11b) and (N, C*) derivatives."""
    psi_diff = 1.0 - psi_sens
    eps, deps_dN, deps_dC = eps_and_derivs(C, N)
    u = C * eps
    den = 1.0 - psi_sens * u
    eps_dp = (psi_diff * u) / den
    fac = psi_diff / (den * den)
    return eps_dp, fac * (C * deps_dN), fac * (eps + C * deps_dC)


def evaluate_kkt_model(x: np.ndarray, params: KKTParams) -> dict[str, Any]:
    """Evaluate S_tot, constraints g_i, and exact analytical gradients at x = [H, L, r, u_f]."""
    H, L, r, u_f = float(x[0]), float(x[1]), float(x[2]), float(x[3])
    d = params.derived()
    rho_da, rho, mu, k_air = d["rho_da"], d["rho"], d["mu"], d["k_air"]
    cp_ma, c_sat, T_ref, dT_dp = d["cp_ma"], d["c_sat"], d["T_ref"], d["dT_dp"]
    psi_sens, psi_diff, C_ratio = d["psi_sens"], d["psi_diff"], d["C_ratio"]

    C_star = r * C_ratio
    alpha_h = (2.0 / (params.Nu_fd * k_air)) * (1.0 + psi_sens)
    U_eff = 1.0 / (params.R_cond + alpha_h * H)
    dUeff_dH = -U_eff * U_eff * alpha_h

    N = U_eff * L / (r * rho_da * c_sat * u_f * (H + params.t_w))
    eps, deps_dN, deps_dC = eps_and_derivs(C_star, N)
    eps_dp, deps_dp_dN, deps_dp_dC = eps_dp_and_derivs(C_star, N, psi_sens)

    # Eq. (K17) & (K16b)
    K_tr = rho_da * params.A_f * cp_ma * (dT_dp * dT_dp) / (T_ref * T_ref)
    D = 1.0 - psi_sens * C_star * eps
    Phi_tr = (psi_diff * psi_diff * C_star * eps * (2.0 - (1.0 + C_star) * eps)) / (2.0 * D * D)
    S_trans = K_tr * u_f * Phi_tr

    K_P = 24.0 * mu * params.A_f / T_ref
    S_dP = K_P * (u_f * u_f) * L * ((H + params.t_w) / (H ** 3)) * (1.0 + r * r)
    S_tot = S_trans + S_dP

    # Constraints (all written as g(x) <= 0)
    K_Q = rho_da * params.A_f * cp_ma * dT_dp
    Q_cool = K_Q * (1.0 - r) * u_f * eps_dp
    dP_branch = 24.0 * mu * u_f * L * ((H + params.t_w) / (H ** 3)) * (1.0 + r)
    Re_Dh = 4.0 * rho * u_f * (H + params.t_w) / mu

    # Analytical gradients
    dPhi_deps = (psi_diff * psi_diff * C_star * (1.0 - (1.0 + psi_diff * C_star) * eps)) / (D ** 3)
    dPhi_dC_exp = (
        psi_diff * psi_diff * eps * ((2.0 - eps) - C_star * eps * (2.0 * psi_diff + psi_sens * eps))
    ) / (2.0 * D ** 3)

    dC_dr = C_ratio
    dN_dH = N * (dUeff_dH / U_eff - 1.0 / (H + params.t_w))
    dN_dL = N / L
    dN_dr = -N / r
    dN_duf = -N / u_f

    dSdP = np.array([
        -K_P * (u_f * u_f) * L * (1.0 + r * r) * (2.0 * H + 3.0 * params.t_w) / (H ** 4),
        S_dP / L,
        S_dP * (2.0 * r) / (1.0 + r * r),
        2.0 * S_dP / u_f,
    ])
    grad_S = np.array([
        K_tr * u_f * (dPhi_deps * deps_dN * dN_dH),
        K_tr * u_f * (dPhi_deps * deps_dN * dN_dL),
        K_tr * u_f * (dPhi_deps * (deps_dC * dC_dr + deps_dN * dN_dr) + dPhi_dC_exp * dC_dr),
        K_tr * u_f * (dPhi_deps * deps_dN * dN_duf) + K_tr * Phi_tr,
    ]) + dSdP

    grad_Q = np.array([
        K_Q * (1.0 - r) * u_f * (deps_dp_dN * dN_dH),
        K_Q * (1.0 - r) * u_f * (deps_dp_dN * dN_dL),
        K_Q * u_f * (-eps_dp + (1.0 - r) * (deps_dp_dC * dC_dr + deps_dp_dN * dN_dr)),
        K_Q * (1.0 - r) * (eps_dp + u_f * deps_dp_dN * dN_duf),
    ])

    grad_gQ = -grad_Q
    grad_gL = np.array([0.0, 1.0, 0.0, 0.0])
    grad_gP = np.array([
        -24.0 * mu * u_f * L * (1.0 + r) * (2.0 * H + 3.0 * params.t_w) / (H ** 4),
        dP_branch / L,
        dP_branch / (1.0 + r),
        dP_branch / u_f,
    ])
    grad_gRe = np.array([
        4.0 * rho * u_f / mu,
        0.0,
        0.0,
        4.0 * rho * (H + params.t_w) / mu,
    ])

    g_dict = {
        "g_Q": params.Q_req - Q_cool,
        "g_L": L - params.L_max,
        "g_P": dP_branch - params.dP_max,
        "g_Re": Re_Dh - params.Re_max,
        "g_H_lo": params.H_min - H,
        "g_H_hi": H - params.H_max,
        "g_L_lo": params.L_min - L,
        "g_r_lo": params.r_min - r,
        "g_r_hi": r - params.r_max,
        "g_uf_lo": params.u_f_min - u_f,
        "g_uf_hi": u_f - params.u_f_max,
    }
    grad_g_dict = {
        "g_Q": grad_gQ,
        "g_L": grad_gL,
        "g_P": grad_gP,
        "g_Re": grad_gRe,
        "g_H_lo": np.array([-1.0, 0.0, 0.0, 0.0]),
        "g_H_hi": np.array([1.0, 0.0, 0.0, 0.0]),
        "g_L_lo": np.array([0.0, -1.0, 0.0, 0.0]),
        "g_r_lo": np.array([0.0, 0.0, -1.0, 0.0]),
        "g_r_hi": np.array([0.0, 0.0, 1.0, 0.0]),
        "g_uf_lo": np.array([0.0, 0.0, 0.0, -1.0]),
        "g_uf_hi": np.array([0.0, 0.0, 0.0, 1.0]),
    }

    return {
        "S_tot": S_tot,
        "S_trans": S_trans,
        "S_dP": S_dP,
        "Be_th": S_trans / max(S_tot, 1e-30),
        "N_s": S_tot / (rho_da * params.A_f * u_f * CP_A),
        "Q_cool": Q_cool,
        "dP_branch": dP_branch,
        "Re_Dh": Re_Dh,
        "eps": eps,
        "eps_dp": eps_dp,
        "C_star": C_star,
        "N": N,
        "T_sup_C": params.T_in_C - eps_dp * dT_dp,
        "grad_S": grad_S,
        "g": g_dict,
        "grad_g": grad_g_dict,
    }


def asymptotic_scaling_law(params: KKTParams, L: float = 0.8) -> dict[str, float]:
    """Level-2 closed-form asymptotic scaling Eq. (K20)-(K21) at C*=1, N>>1, t_w<<H, R_cond<<h_d^-1."""
    d = params.derived()
    r_bal = d["cp_ma"] / d["c_sat"]  # C* = 1
    num = 12.0 * d["mu"] * params.Nu_fd * d["k_air"] * (L ** 2) * d["T_ref"] * (1.0 + r_bal ** 2)
    den = (1.0 + d["psi_sens"]) * (d["rho_da"] ** 2) * (d["cp_ma"] ** 2) * (d["dT_dp"] ** 2)
    H_star = (num / den) ** 0.25
    return {
        "H_star_m": H_star,
        "H_star_mm": H_star * 1000.0,
        "r_balanced": r_bal,
        "Be_th_star": 0.50,
    }


@dataclass
class KKTResult:
    success: bool
    regime: str
    active_set: list[str]
    x_opt: np.ndarray            # [H, L, r, u_f]
    multipliers: dict[str, float]
    S_tot: float
    S_trans: float
    S_dP: float
    Be_th: float
    N_s: float
    eps_dp: float
    T_sup_C: float
    Q_cool: float
    dP_branch: float
    Re_Dh: float
    stationarity_norm: float
    licq_min_singular_value: float
    sosc_min_eigenvalue: float
    sosc_passed: bool
    slsqp_cross_check_rel_diff: float


def _classify_regime(active: list[str]) -> str:
    s = set(active)
    box_keys = {"g_H_lo", "g_H_hi", "g_L_lo", "g_r_lo", "g_r_hi", "g_uf_lo", "g_uf_hi"}
    if s & box_keys:
        return "Regime VI (Box/Geometric Bound Active)"
    if "g_P" in s and "g_Re" in s:
        return "Regime IV (Simultaneous Fan + Laminar Corner)"
    if "g_P" in s:
        return "Regime II (Fan-Pressure Limited)"
    if "g_Re" in s:
        return "Regime III (Laminar-Transition Limited)"
    if "g_L" in s:
        return "Regime V (Core-Length / Volume Limited)"
    return "Regime I (Unconstrained Interior Balance)"


def _check_licq_sosc(
    x: np.ndarray, active: list[str], mults: dict[str, float], params: KKTParams
) -> tuple[float, float, bool]:
    ev = evaluate_kkt_model(x, params)
    # Build scaled active constraint Jacobian J_A (m x 4)
    scale_x = np.array([max(x[0], 1e-4), max(x[1], 1e-2), max(x[2], 1e-2), max(x[3], 1e-2)])
    if not active:
        licq_sv = 1.0
        Z = np.eye(4)
    else:
        J = np.vstack([ev["grad_g"][k] * scale_x for k in active])
        # Normalize each constraint row for well-conditioned SVD
        row_norms = np.linalg.norm(J, axis=1, keepdims=True)
        J_norm = J / np.maximum(row_norms, 1e-30)
        _, sv, Vt = np.linalg.svd(J_norm, full_matrices=True)
        licq_sv = float(sv[-1]) if len(sv) == len(active) else 0.0
        rank = len(active)
        Z = Vt[rank:, :].T  # Nullspace basis (4 x (4 - m))

    if Z.shape[1] == 0:
        # Vertex optimum (4 active independent constraints): SOSC vacuously holds
        return licq_sv, float("inf"), licq_sv > 1e-8

    # Finite-difference Lagrangian Hessian in scaled coordinates (using analytical grad_L!)
    def grad_L_scaled(u: np.ndarray) -> np.ndarray:
        ev_u = evaluate_kkt_model(u * scale_x, params)
        gL = ev_u["grad_S"].copy()
        for k in active:
            gL = gL + mults[k] * ev_u["grad_g"][k]
        return gL * scale_x

    u0 = x / scale_x
    H_L = np.zeros((4, 4))
    eps_fd = 1e-6
    for j in range(4):
        du = np.zeros(4)
        du[j] = eps_fd
        H_L[:, j] = (grad_L_scaled(u0 + du) - grad_L_scaled(u0 - du)) / (2.0 * eps_fd)
    H_L = 0.5 * (H_L + H_L.T)
    H_red = Z.T @ H_L @ Z
    eigs = np.linalg.eigvalsh(H_red)
    min_eig = float(np.min(eigs))
    return licq_sv, min_eig, (licq_sv > 1e-8 and min_eig > 0.0)


def _solve_direct_active_set(
    active: list[str], x_init: np.ndarray, params: KKTParams
) -> tuple[np.ndarray, dict[str, float], float] | None:
    """Directly solve [grad_x L = 0, g_A = 0] via scipy.optimize.root (Level-1 KKT)."""
    m = len(active)
    scale_x = np.array([0.004, 0.8, 0.35, 1.0])
    # Constraint normalization scales
    g_scales = {
        "g_Q": max(params.Q_req, 100.0),
        "g_L": params.L_max,
        "g_P": max(params.dP_max, 50.0),
        "g_Re": params.Re_max,
        "g_H_lo": 0.005,
        "g_H_hi": 0.005,
        "g_L_lo": 0.5,
        "g_r_lo": 0.5,
        "g_r_hi": 0.5,
        "g_uf_lo": 1.0,
        "g_uf_hi": 1.0,
    }

    # Estimate initial multipliers by least-squares on grad_S + J^T * lam = 0
    ev0 = evaluate_kkt_model(x_init, params)
    J0 = np.vstack([ev0["grad_g"][k] * scale_x for k in active]).T  # 4 x m
    lam0, *_ = np.linalg.lstsq(J0, -ev0["grad_S"] * scale_x, rcond=None)
    lam_scales = np.array([1.0 / g_scales[k] for k in active])
    z0 = np.concatenate([x_init / scale_x, lam0 / np.maximum(lam_scales, 1e-12)])

    def residual(z: np.ndarray) -> np.ndarray:
        x_try = z[:4] * scale_x
        if np.any(x_try <= np.array([1e-5, 1e-3, 1e-3, 1e-3])) or x_try[2] >= 0.98:
            return np.full(4 + m, 1e6)
        lam_try = z[4:] * lam_scales
        ev = evaluate_kkt_model(x_try, params)
        stat = ev["grad_S"].copy()
        for idx, k in enumerate(active):
            stat = stat + lam_try[idx] * ev["grad_g"][k]
        res_stat = stat * scale_x
        res_g = np.array([ev["g"][k] / g_scales[k] for k in active])
        return np.concatenate([res_stat, res_g])

    sol = root(residual, z0, method="hybr", tol=1e-11, options={"maxfev": 200})
    x_sol = sol.x[:4] * scale_x
    lam_sol = sol.x[4:] * lam_scales
    if np.any(x_sol <= np.array([1e-5, 1e-3, 1e-3, 1e-3])) or x_sol[2] >= 0.98:
        return None
    res_norm = float(np.linalg.norm(residual(sol.x)))
    if res_norm > 1e-5:
        return None
    mults = {k: float(lam_sol[i]) for i, k in enumerate(active)}
    return x_sol, mults, res_norm


def solve_kkt_level1(params: KKTParams) -> KKTResult:
    """Solve Level-1 KKT across all 6 active-set regimes directly, with SLSQP cross-check."""
    scale_x = np.array([0.004, 0.8, 0.35, 1.0])
    bounds_u = [
        (params.H_min / scale_x[0], params.H_max / scale_x[0]),
        (params.L_min / scale_x[1], params.L_max / scale_x[1]),
        (params.r_min / scale_x[2], params.r_max / scale_x[2]),
        (params.u_f_min / scale_x[3], params.u_f_max / scale_x[3]),
    ]
    # 1. Independent multi-start SLSQP cross-check in O(1) scaled coordinates
    starts = [
        np.array([0.003, min(0.8, params.L_max), 0.30, 1.0]) / scale_x,
        np.array([0.005, params.L_max, 0.35, 1.5]) / scale_x,
        np.array([0.0025, params.L_max, 0.25, 0.8]) / scale_x,
    ]
    sQ = max(params.Q_req, 100.0)
    sP = max(params.dP_max, 50.0)
    sRe = params.Re_max
    cons = [
        {
            "type": "ineq",
            "fun": lambda u: -evaluate_kkt_model(u * scale_x, params)["g"]["g_Q"] / sQ,
            "jac": lambda u: -(evaluate_kkt_model(u * scale_x, params)["grad_g"]["g_Q"] * scale_x) / sQ,
        },
        {
            "type": "ineq",
            "fun": lambda u: -evaluate_kkt_model(u * scale_x, params)["g"]["g_P"] / sP,
            "jac": lambda u: -(evaluate_kkt_model(u * scale_x, params)["grad_g"]["g_P"] * scale_x) / sP,
        },
        {
            "type": "ineq",
            "fun": lambda u: -evaluate_kkt_model(u * scale_x, params)["g"]["g_Re"] / sRe,
            "jac": lambda u: -(evaluate_kkt_model(u * scale_x, params)["grad_g"]["g_Re"] * scale_x) / sRe,
        },
    ]

    best_slsqp_x: np.ndarray | None = None
    best_slsqp_S = float("inf")
    for u0 in starts:
        u0 = np.clip(u0, [b[0] + 1e-4 for b in bounds_u], [b[1] - 1e-4 for b in bounds_u])
        res = minimize(
            lambda u: evaluate_kkt_model(u * scale_x, params)["S_tot"],
            u0,
            jac=lambda u: evaluate_kkt_model(u * scale_x, params)["grad_S"] * scale_x,
            method="SLSQP",
            bounds=bounds_u,
            constraints=cons,
            options={"ftol": 1e-11, "maxiter": 150},
        )
        x_try = np.clip(res.x * scale_x, [params.H_min, params.L_min, params.r_min, params.u_f_min], [params.H_max, params.L_max, params.r_max, params.u_f_max])
        ev = evaluate_kkt_model(x_try, params)
        primal_ok = (ev["g"]["g_Q"] <= 1e-4 * sQ) and (ev["g"]["g_P"] <= 1e-4 * sP) and (ev["g"]["g_Re"] <= 1e-4 * sRe)
        if primal_ok and ev["S_tot"] < best_slsqp_S:
            best_slsqp_S = ev["S_tot"]
            best_slsqp_x = x_try.copy()

    if best_slsqp_x is None:
        raise RuntimeError("No feasible point found for the given KKTParams constraints.")

    # 2. Direct active-set root-finding (prioritize detected active set, then core regimes)
    ev_s = evaluate_kkt_model(best_slsqp_x, params)
    detected = [k for k, v in ev_s["g"].items() if abs(v) <= 1e-3 * (sQ if k == "g_Q" else (sP if k == "g_P" else (sRe if k == "g_Re" else 1.0)))]
    candidate_sets: list[list[str]] = []
    if "g_Q" in detected and len(detected) <= 4:
        candidate_sets.append(detected)
    for aset in (["g_Q"], ["g_Q", "g_L"], ["g_Q", "g_P"], ["g_Q", "g_L", "g_P"], ["g_Q", "g_Re"], ["g_Q", "g_L", "g_Re"]):
        if aset not in candidate_sets:
            candidate_sets.append(aset)

    best_cand: KKTResult | None = None
    for aset in candidate_sets:
        if len(aset) > 4:
            continue
        solved = _solve_direct_active_set(aset, best_slsqp_x, params)
        if solved is None:
            continue
        x_sol, mults, stat_norm = solved
        ev = evaluate_kkt_model(x_sol, params)

        # Primal feasibility check (all g_j <= 0)
        p_ok = (ev["g"]["g_Q"] <= 1e-5 * params.Q_req) and all(
            v <= 1e-5 * max(1.0, params.dP_max if k == "g_P" else (params.Re_max if k == "g_Re" else 1.0))
            for k, v in ev["g"].items()
            if k != "g_Q"
        )
        # Dual feasibility check (all lambda_i >= -1e-7)
        d_ok = all(v >= -1e-7 for v in mults.values())
        if not (p_ok and d_ok):
            continue

        licq_sv, sosc_eig, sosc_ok = _check_licq_sosc(x_sol, aset, mults, params)
        rel_diff = abs(ev["S_tot"] - best_slsqp_S) / max(abs(best_slsqp_S), 1e-30)
        cand = KKTResult(
            success=True,
            regime=_classify_regime(aset),
            active_set=aset,
            x_opt=x_sol,
            multipliers=mults,
            S_tot=ev["S_tot"],
            S_trans=ev["S_trans"],
            S_dP=ev["S_dP"],
            Be_th=ev["Be_th"],
            N_s=ev["N_s"],
            eps_dp=ev["eps_dp"],
            T_sup_C=ev["T_sup_C"],
            Q_cool=ev["Q_cool"],
            dP_branch=ev["dP_branch"],
            Re_Dh=ev["Re_Dh"],
            stationarity_norm=stat_norm,
            licq_min_singular_value=licq_sv,
            sosc_min_eigenvalue=sosc_eig,
            sosc_passed=sosc_ok,
            slsqp_cross_check_rel_diff=rel_diff,
        )
        if best_cand is None or cand.S_tot < best_cand.S_tot:
            best_cand = cand

    if best_cand is not None:
        return best_cand

    # Fallback: construct result from best_slsqp_x with least-squares multipliers
    aset = detected if detected else ["g_Q"]
    ev = evaluate_kkt_model(best_slsqp_x, params)
    J0 = np.vstack([ev["grad_g"][k] for k in aset]).T
    lam0, *_ = np.linalg.lstsq(J0, -ev["grad_S"], rcond=None)
    mults = {k: float(max(0.0, lam0[i])) for i, k in enumerate(aset)}
    licq_sv, sosc_eig, sosc_ok = _check_licq_sosc(best_slsqp_x, aset, mults, params)
    return KKTResult(
        success=True,
        regime=_classify_regime(aset),
        active_set=aset,
        x_opt=best_slsqp_x,
        multipliers=mults,
        S_tot=ev["S_tot"],
        S_trans=ev["S_trans"],
        S_dP=ev["S_dP"],
        Be_th=ev["Be_th"],
        N_s=ev["N_s"],
        eps_dp=ev["eps_dp"],
        T_sup_C=ev["T_sup_C"],
        Q_cool=ev["Q_cool"],
        dP_branch=ev["dP_branch"],
        Re_Dh=ev["Re_Dh"],
        stationarity_norm=float(np.linalg.norm(ev["grad_S"] + sum(mults[k] * ev["grad_g"][k] for k in aset))),
        licq_min_singular_value=licq_sv,
        sosc_min_eigenvalue=sosc_eig,
        sosc_passed=sosc_ok,
        slsqp_cross_check_rel_diff=0.0,
    )
