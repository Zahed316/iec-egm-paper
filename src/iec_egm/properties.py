"""Thermodynamic (exact Gibbs-Duhem) and transport (Tsilingiris 2008) properties for moist air.

Follows PHASE2_MATHEMATICAL_MODEL.md Eq. (5)-(9) & (14):
- Reference heat capacities (CP_A, CP_V, CP_L) and H_FG_0 are strictly constant in (h, s, ex)
  so exact Gibbs-Duhem and Gouy-Stodola closure holds to < 1e-12 in sat_mode="cc".
- Tsilingiris (2008, DOI: 10.1016/j.enconman.2007.09.015) is restricted strictly to
  transport properties (mu, k, rho, D_va, Pr).
- Kloppers & Kroger (2005, DOI: 10.1016/j.ijheatmasstransfer.2004.09.004) Lewis factor
  uses math.log1p and a 3rd-order Taylor band at |x| < 1e-6 to eliminate 0/0 singularities.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Reference thermodynamic constants (PHASE2_MATHEMATICAL_MODEL.md Eq. 5)
CP_A: float = 1006.0        # J/(kg·K) dry air
CP_V: float = 1860.0        # J/(kg·K) water vapor
CP_L: float = 4186.0        # J/(kg·K) liquid water
H_FG_0: float = 2501000.0   # J/kg reference enthalpy of vaporization at T_REF_0
R_A: float = 287.058        # J/(kg·K) dry air gas constant
R_V: float = 461.5          # J/(kg·K) water vapor gas constant
M_RATIO: float = R_A / R_V  # Exact thermodynamic molar-mass ratio (~0.622011)

T_REF_0: float = 273.15     # K
P_REF_0: float = 101325.0   # Pa
P_SAT_0: float = 611.21     # Pa (Buck 1981 anchor at 0°C)

# Reference vapor entropy anchored so g_v(T_REF_0, P_SAT_0) == g_l(T_REF_0)
S_V_REF: float = H_FG_0 / T_REF_0 + R_V * math.log(P_SAT_0 / P_REF_0)

_LE_PREFACTOR: float = 0.865 ** (2.0 / 3.0)


@dataclass(frozen=True)
class DeadState:
    T_0: float = 298.15     # K
    P_0: float = 101325.0   # Pa
    RH_0: float = 0.35      # [-]
    sat_mode: str = "buck"

    def pv_0(self) -> float:
        return self.RH_0 * p_v_sat(self.T_0, sat_mode=self.sat_mode)

    def pa_0(self) -> float:
        return self.P_0 - self.pv_0()

    def ga_0(self) -> float:
        return h_a(self.T_0) - self.T_0 * s_a(self.T_0, self.pa_0())

    def gv_0(self) -> float:
        return h_v(self.T_0) - self.T_0 * s_v(self.T_0, self.pv_0())


def p_v_sat_buck(T_K: float) -> float:
    """Buck (1981, DOI: 10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2) saturation vapor pressure [Pa]."""
    T_C = T_K - 273.15
    return 611.21 * math.exp((18.678 - T_C / 234.5) * (T_C / (257.14 + T_C)))


def p_v_sat_cc(T_K: float) -> float:
    """Exact Clausius-Clapeyron saturation pressure consistent with constant (CP_V, CP_L, H_FG_0)."""
    a = H_FG_0 - (CP_V - CP_L) * T_REF_0
    b = CP_V - CP_L
    return P_SAT_0 * math.exp((a / R_V) * (1.0 / T_REF_0 - 1.0 / T_K) + (b / R_V) * math.log(T_K / T_REF_0))


def p_v_sat(T_K: float, sat_mode: str = "buck") -> float:
    if sat_mode == "buck":
        return p_v_sat_buck(T_K)
    if sat_mode == "cc":
        return p_v_sat_cc(T_K)
    raise ValueError(f"Unknown sat_mode: {sat_mode!r}. Expected 'buck' or 'cc'.")


def omega_from_pv(p_v: float, P: float) -> float:
    return M_RATIO * p_v / (P - p_v)


def omega_sat(T_K: float, P: float, sat_mode: str = "buck") -> float:
    pv = p_v_sat(T_K, sat_mode=sat_mode)
    return omega_from_pv(pv, P)


def pv_pa_from_omega(omega: float, P: float) -> tuple[float, float]:
    denom = M_RATIO + omega
    p_v = P * omega / denom
    p_a = P * M_RATIO / denom
    return p_v, p_a


def cp_ma(omega: float) -> float:
    return CP_A + omega * CP_V


def h_a(T_K: float) -> float:
    return CP_A * (T_K - T_REF_0)


def h_v(T_K: float) -> float:
    return H_FG_0 + CP_V * (T_K - T_REF_0)


def h_l(T_K: float) -> float:
    return CP_L * (T_K - T_REF_0)


def h_ma(T_K: float, omega: float) -> float:
    return h_a(T_K) + omega * h_v(T_K)


def s_a(T_K: float, p_a: float) -> float:
    return CP_A * math.log(T_K / T_REF_0) - R_A * math.log(p_a / P_REF_0)


def s_v(T_K: float, p_v: float) -> float:
    return CP_V * math.log(T_K / T_REF_0) - R_V * math.log(p_v / P_REF_0) + S_V_REF


def s_l(T_K: float) -> float:
    return CP_L * math.log(T_K / T_REF_0)


def s_ma(T_K: float, omega: float, P: float) -> float:
    p_v, p_a = pv_pa_from_omega(omega, P)
    return s_a(T_K, p_a) + omega * s_v(T_K, p_v)


def ex_stream_ma(T_K: float, omega: float, P: float, dead: DeadState) -> float:
    """Specific flow exergy of moist air [J/kg_da]."""
    return (h_ma(T_K, omega) - dead.T_0 * s_ma(T_K, omega, P)) - (dead.ga_0() + omega * dead.gv_0())


def ex_stream_l(T_K: float, dead: DeadState) -> float:
    """Specific flow exergy of liquid makeup water [J/kg_l] (includes -R_v*T_0*ln(RH_0))."""
    return (h_l(T_K) - dead.T_0 * s_l(T_K)) - dead.gv_0()


def lewis_factor(omega_sat_f: float, omega_w: float) -> float:
    """Kloppers & Kroger (2005) Lewis factor Eq. (14) with 0/0 singularity guard via log1p & Taylor."""
    denom = omega_w + 0.622
    x = (omega_sat_f - omega_w) / denom
    if abs(x) < 1e-6:
        # Exact 3rd-order Taylor expansion of x / ln(1 + x) around x = 0
        return _LE_PREFACTOR * (1.0 + 0.5 * x - (x * x) / 12.0 + (x * x * x) / 24.0)
    if x <= -0.999999:
        x = -0.999999
    return _LE_PREFACTOR * (x / math.log1p(x))


def moist_air_transport(T_K: float, omega: float, P: float) -> dict[str, float]:
    """Tsilingiris (2008, DOI: 10.1016/j.enconman.2007.09.015) moist-air transport properties.

    Strictly restricted to transport & hydrodynamic calculations (mu, k, rho, D_va, Pr).
    """
    T_C = max(0.0, min(100.0, T_K - 273.15))

    # Dry air viscosity [Pa·s] and thermal conductivity [W/(m·K)] (Tsilingiris 2008 polynomials)
    mu_a = (
        1.715747771e-5
        + 4.722402075e-8 * T_C
        - 3.663027156e-10 * T_C ** 2
        + 1.873236686e-12 * T_C ** 3
        - 8.050218737e-14 * T_C ** 4
    )
    k_a = (
        2.40073953e-2
        + 7.278410162e-5 * T_C
        - 1.788037411e-20 * T_C ** 2
        - 1.351703529e-9 * T_C ** 3
        - 3.322412767e-11 * T_C ** 4
    )
    # Guard polynomial stability above ~80°C using linear tangent if needed
    if T_C > 75.0:
        mu_a = 1.716e-5 * ((T_K / 273.15) ** 1.5) * (273.15 + 110.4) / (T_K + 110.4)
        k_a = 0.0241 + 7.5e-5 * T_C

    # Water vapor viscosity [Pa·s] and thermal conductivity [W/(m·K)] (Tsilingiris 2008)
    mu_v = 8.058131868e-6 + 4.000549451e-8 * T_C
    k_v = 1.761758242e-2 + 5.558941059e-5 * T_C + 1.663336663e-7 * T_C ** 2

    # Mole fractions of dry air (x_a) and water vapor (x_v)
    p_v, p_a = pv_pa_from_omega(omega, P)
    x_v = p_v / P
    x_a = p_a / P

    # Wilke / Mason-Saxena interaction parameters (M_a = 28.9647, M_v = 18.01528)
    M_a, M_v = 28.9647, 18.01528
    phi_av = ((1.0 + math.sqrt(mu_a / mu_v) * ((M_v / M_a) ** 0.25)) ** 2) / math.sqrt(8.0 * (1.0 + M_a / M_v))
    phi_va = ((1.0 + math.sqrt(mu_v / mu_a) * ((M_a / M_v) ** 0.25)) ** 2) / math.sqrt(8.0 * (1.0 + M_v / M_a))

    mu_m = (x_a * mu_a) / (x_a + x_v * phi_av) + (x_v * mu_v) / (x_v + x_a * phi_va)
    k_m = (x_a * k_a) / (x_a + x_v * phi_av) + (x_v * k_v) / (x_v + x_a * phi_va)

    # Ideal-gas moist air density [kg_ma / m^3] and dry-air partial density [kg_da / m^3]
    R_ma = R_A + omega * R_V
    rho_da = P / (R_ma * T_K)
    rho_m = rho_da * (1.0 + omega)

    # Binary mass diffusivity D_va [m^2/s]
    D_va = 2.25e-5 * ((T_K / 273.15) ** 1.81) * (101325.0 / P)

    cp_m = cp_ma(omega) / (1.0 + omega)
    Pr = mu_m * cp_m / k_m

    return {
        "mu": mu_m,
        "k": k_m,
        "rho": rho_m,
        "rho_da": rho_da,
        "D_va": D_va,
        "Pr": Pr,
    }


def t_dp_k(omega: float, P: float = 101325.0, sat_mode: str = "buck") -> float:
    """Dew-point temperature [K] via bisection to 1e-12 K."""
    p_v, _ = pv_pa_from_omega(omega, P)
    lo, hi = 230.0, 370.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if p_v_sat(mid, sat_mode=sat_mode) < p_v:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-12:
            break
    return 0.5 * (lo + hi)


def t_wb_k(T_K: float, omega: float, P: float = 101325.0, sat_mode: str = "buck") -> float:
    """Adiabatic saturation (wet-bulb) temperature [K] consistent with Eq. (6)."""
    h_target = h_ma(T_K, omega)
    lo = t_dp_k(omega, P, sat_mode=sat_mode)
    hi = T_K
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        om_s = omega_sat(mid, P, sat_mode=sat_mode)
        # Adiabatic saturation: h(T, omega) + (om_s - omega)*h_l(T_wb) = h(T_wb, om_s)
        res = h_ma(mid, om_s) - h_target - (om_s - omega) * h_l(mid)
        if res < 0.0:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-12:
            break
    return 0.5 * (lo + hi)
