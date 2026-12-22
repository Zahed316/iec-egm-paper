"""Tier-2 Post-Optimality 4E Assessment Module (Energy, Exergy, Environmental, Economic).

Implements PHASE2_MATHEMATICAL_MODEL.md Section 8 Eq. (29)-(30):
- Strictly post-optimality (never alters Tier-1 thermo-hydraulic physics).
- Extended control-volume boundary includes fan + motor electrical efficiency.
- Normalizes investment costs to 2024 USD via CEPCI (Jamil & Zubair, 2017).
"""

from __future__ import annotations

from dataclasses import dataclass

from .bvp_solver import BVPResult
from .properties import DeadState, ex_stream_l, ex_stream_ma


@dataclass(frozen=True)
class FourEConfig:
    eta_fan: float = 0.65
    eta_motor: float = 0.85
    COP_vc_ref: float = 3.0
    tau_op_hr_yr: float = 2000.0
    EF_CO2_kg_kWh: float = 0.45
    discount_rate_i: float = 0.08
    lifetime_n_yr: int = 15
    CEPCI_base_2017: float = 567.5
    CEPCI_target_2024: float = 800.0
    c_hx_USD_m2_base: float = 45.0
    c_fan_USD_W_base: float = 0.8
    c_fixed_USD_base: float = 150.0
    om_fraction: float = 0.03
    tariff_elec_USD_kWh: float = 0.12
    tariff_water_USD_m3: float = 1.50
    rho_water_kg_m3: float = 997.0

    @property
    def crf(self) -> float:
        i, n = self.discount_rate_i, self.lifetime_n_yr
        return (i * (1.0 + i) ** n) / ((1.0 + i) ** n - 1.0)

    @property
    def cepci_ratio(self) -> float:
        return self.CEPCI_target_2024 / self.CEPCI_base_2017


def evaluate_four_e(res: BVPResult, A_s_stack: float, cfg: FourEConfig | None = None) -> dict[str, float]:
    """Evaluate all 4E indicators post-optimality on a converged stack BVPResult."""
    if cfg is None:
        cfg = FourEConfig()

    # 1. ENERGY
    W_fan_elec = res.W_hyd / (cfg.eta_fan * cfg.eta_motor)
    COP_e = res.Q_cool / max(W_fan_elec, 1e-12)
    # Water Usage Ratio [L / kWh_cool] and [kg / kWh_cool]
    WUR_kg_kWh = (res.m_makeup * 3600.0) / max(res.Q_cool / 1000.0, 1e-12)

    # 2. EXERGY (Caliskan et al. 2011; Farmahini Farahani et al. 2012: ambient inlet air = dead state)
    P_amb = float(res.P_d[0])
    from .properties import p_v_sat, pv_pa_from_omega

    pv_amb, _ = pv_pa_from_omega(res.omega_in, P_amb)
    RH_amb = max(1e-4, min(0.9999, pv_amb / p_v_sat(res.T_in, sat_mode=res.sat_mode)))
    dead_amb = DeadState(T_0=res.T_in, P_0=P_amb, RH_0=RH_amb, sat_mode=res.sat_mode)

    ex_in_spec = ex_stream_ma(res.T_in, res.omega_in, P_amb, dead_amb)  # == 0 identically
    ex_sup_spec = ex_stream_ma(res.T_sup, res.omega_in, float(res.P_d[-1]), dead_amb)
    ex_mu_spec = ex_stream_l(res.T_in, dead_amb)  # ambient-temperature makeup water chemical exergy

    Ex_product = max(0.0, res.m_da_sup * (ex_sup_spec - ex_in_spec))
    Ex_fuel = res.m_makeup * ex_mu_spec + W_fan_elec
    W_fan_loss = W_fan_elec - res.W_hyd
    Ex_dest_total = res.T_in * res.S_gen_local_tot + W_fan_loss
    eta_ex = Ex_product / max(Ex_fuel, 1e-12)

    # 3. ENVIRONMENTAL (Eq. 29: annual CO2 mitigation vs vapor-compression chiller)
    Q_cool_kW = res.Q_cool / 1000.0
    W_fan_kW = W_fan_elec / 1000.0
    dM_CO2_ann = cfg.tau_op_hr_yr * (Q_cool_kW / cfg.COP_vc_ref - W_fan_kW) * cfg.EF_CO2_kg_kWh

    # 4. ECONOMIC (Eq. 30: CEPCI-normalized 2024 USD Unit Cost of Cooling)
    C_inv_base = cfg.c_hx_USD_m2_base * A_s_stack + cfg.c_fan_USD_W_base * W_fan_elec + cfg.c_fixed_USD_base
    C_inv_2024 = C_inv_base * cfg.cepci_ratio
    C_cap_ann = cfg.crf * C_inv_2024
    C_om_ann = cfg.om_fraction * C_inv_2024
    C_elec_ann = cfg.tau_op_hr_yr * W_fan_kW * cfg.tariff_elec_USD_kWh
    V_water_m3_yr = (res.m_makeup * 3600.0 * cfg.tau_op_hr_yr) / cfg.rho_water_kg_m3
    C_water_ann = V_water_m3_yr * cfg.tariff_water_USD_m3
    C_tot_ann = C_cap_ann + C_om_ann + C_elec_ann + C_water_ann
    Q_cool_kWh_yr = cfg.tau_op_hr_yr * Q_cool_kW
    UCC_USD_kWh = C_tot_ann / max(Q_cool_kWh_yr, 1e-12)

    return {
        "eps_dp": res.eps_dp,
        "eps_wb": res.eps_wb,
        "Q_cool_W": res.Q_cool,
        "W_hyd_W": res.W_hyd,
        "W_fan_elec_W": W_fan_elec,
        "COP_e": COP_e,
        "WUR_kg_kWh": WUR_kg_kWh,
        "Ex_product_W": Ex_product,
        "Ex_fuel_W": Ex_fuel,
        "Ex_dest_total_W": Ex_dest_total,
        "eta_ex": eta_ex,
        "Be_th": res.Be_th,
        "phi_m": res.phi_m,
        "N_s": res.N_s,
        "dM_CO2_ann_kg_yr": dM_CO2_ann,
        "C_inv_2024_USD": C_inv_2024,
        "C_tot_ann_USD_yr": C_tot_ann,
        "UCC_USD_kWh": UCC_USD_kWh,
    }
