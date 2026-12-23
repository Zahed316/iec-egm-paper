"""Tier-2 Post-Optimality 4E Assessment Module (Energy, Exergy, Environmental, Economic).

Implements PHASE2_MATHEMATICAL_MODEL.md Section 8 Eq. (29)-(30):
- Strictly post-optimality (never alters Tier-1 thermo-hydraulic physics).
- Extended control-volume boundary includes fan + motor electrical efficiency.
- Normalizes investment costs to 2024 USD via CEPCI (Jamil & Zubair, 2017).
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from .bvp_solver import BVPResult
from .properties import DeadState, ex_stream_l, ex_stream_ma, moist_air_transport, p_v_sat, pv_pa_from_omega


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
    # Packaged-unit parasitic extensions (0.0 defaults preserve bare-core aerodynamic baseline)
    dP_ext_Pa: float = 0.0
    W_aux_W: float = 0.0
    K_minor_ext_sum: float = 0.0
    # Optional reference vapor-compression chiller specific capital cost [2024 USD/kW_cool]
    c_vc_USD_kW_2024: float = 0.0
    om_vc_fraction: float = 0.03

    fan_topology: str = "split"

    @property
    def crf(self) -> float:
        i, n = self.discount_rate_i, self.lifetime_n_yr
        if n <= 0 or i < 0:
            raise ValueError("Expected positive lifetime and nonnegative discount rate")
        if i == 0:
            return 1.0 / n
        return (i * (1.0 + i) ** n) / ((1.0 + i) ** n - 1.0)

    @property
    def cepci_ratio(self) -> float:
        return self.CEPCI_target_2024 / self.CEPCI_base_2017


def evaluate_four_e(res: BVPResult, A_s_stack: float, cfg: FourEConfig | None = None) -> dict[str, float]:
    """Evaluate all 4E indicators post-optimality on a converged stack BVPResult."""
    if cfg is None:
        cfg = FourEConfig()

    # 1. ENERGY (bare-core vs packaged-unit system with external filter/header + pump/controller losses)
    P_amb = float(res.P_d[0])
    tr_in = moist_air_transport(res.T_in, res.omega_in, P_amb)
    rho_da_in = tr_in["rho_da"]
    Vdot_in = res.m_da_in / rho_da_in

    # Optional external header/turning minor-loss pressure drop referenced to frontal/inlet velocity
    u_ref = float(res.extra.get("u_f", res.extra.get("u_in", 0.0)))
    dP_minor_ext = cfg.K_minor_ext_sum * 0.5 * tr_in["rho"] * (u_ref ** 2)
    W_hyd_ext = Vdot_in * (cfg.dP_ext_Pa + dP_minor_ext)

    if cfg.fan_topology not in ("split", "common"):
        raise ValueError("Expected split or common fan topology")
    # The common fan supplies the full inlet flow at critical-path head.
    W_head = Vdot_in * res.dP_branch_w if cfg.fan_topology == "common" else res.W_hyd
    W_fan_elec_core = W_head / (cfg.eta_fan * cfg.eta_motor)
    COP_e_core = res.Q_cool / max(W_fan_elec_core, 1e-12)

    W_fan_elec_sys = (W_head + W_hyd_ext) / (cfg.eta_fan * cfg.eta_motor) + cfg.W_aux_W
    W_elec_sys = W_fan_elec_sys
    COP_e_sys = res.Q_cool / max(W_elec_sys, 1e-12)

    # Backward-compatible aliases equal bare-core values when dP_ext_Pa == 0, W_aux_W == 0, K_minor_ext_sum == 0
    W_fan_elec = W_elec_sys
    COP_e = COP_e_sys
    # Water Usage Ratio [L / kWh_cool] and [kg / kWh_cool]
    WUR_kg_kWh = (res.m_makeup * 3600.0) / max(res.Q_cool / 1000.0, 1e-12)

    # 2. EXERGY (Caliskan et al. 2011; Farmahini Farahani et al. 2012: ambient inlet air = dead state)
    pv_amb, _ = pv_pa_from_omega(res.omega_in, P_amb)
    RH_amb = max(1e-4, min(0.9999, pv_amb / p_v_sat(res.T_in, sat_mode=res.sat_mode)))
    dead_amb = DeadState(T_0=res.T_in, P_0=P_amb, RH_0=RH_amb, sat_mode=res.sat_mode)

    ex_in_spec = ex_stream_ma(res.T_in, res.omega_in, P_amb, dead_amb)  # == 0 identically
    ex_sup_spec = ex_stream_ma(res.T_sup, res.omega_in, float(res.P_d[-1]), dead_amb)
    ex_exh_spec = ex_stream_ma(res.T_exh, res.omega_exh, float(res.P_w[0]), dead_amb)
    ex_mu_spec = ex_stream_l(res.T_makeup, dead_amb)  # actual makeup-water temperature + chemical exergy

    Ex_in_core = res.m_da_in * ex_in_spec
    Ex_sup_core = res.m_da_sup * ex_sup_spec
    Ex_exh_loss = res.m_da_w * ex_exh_spec
    Ex_mu = res.m_makeup * ex_mu_spec

    # CV-Core Gouy-Stodola at ambient dead state (S_gen_local_tot is independent of T_0)
    S_gen_core_adj = (
        res.S_gen_local_tot - res.buck_cc_entropy_offset
        if res.sat_mode == "buck"
        else res.S_gen_local_tot
    )
    Ex_dest_core_amb = res.T_in * S_gen_core_adj
    cv_core_exergy_bal = Ex_in_core + Ex_mu - Ex_sup_core - Ex_exh_loss
    cv_core_exergy_rel_res_amb = abs(cv_core_exergy_bal - Ex_dest_core_amb) / max(abs(Ex_dest_core_amb), 1e-30)

    # CV-System (CV-Core + Fan + Motor + external filter/pump): W_elec_sys = W_hyd + W_fan_loss
    # Fan delivers W_hyd to overcome core pressure drops and dissipates W_fan_loss (external + motor + aux) to T_0 = T_in
    W_fan_loss = W_fan_elec - res.W_hyd
    Ex_dest_total = Ex_dest_core_amb + W_fan_loss
    cv_sys_exergy_bal = Ex_in_core + Ex_mu + W_fan_elec - res.W_hyd - Ex_sup_core - Ex_exh_loss
    cv_sys_exergy_rel_res = abs(cv_sys_exergy_bal - Ex_dest_total) / max(abs(Ex_dest_total), 1e-30)

    # Functional exergy efficiency (treating exhaust stream exergy Ex_exh_loss as effluent loss)
    Ex_product = max(0.0, res.m_da_sup * (ex_sup_spec - ex_in_spec))
    Ex_fuel = Ex_mu + W_fan_elec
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
        "W_head_W": W_head,
        "W_hyd_ext_W": W_hyd_ext,
        "W_aux_W": cfg.W_aux_W,
        "W_fan_elec_core_W": W_fan_elec_core,
        "W_fan_elec_W": W_fan_elec,
        "W_elec_sys_W": W_elec_sys,
        "W_fan_loss_W": W_fan_loss,
        "COP_e_core": COP_e_core,
        "COP_e": COP_e,
        "COP_e_sys": COP_e_sys,
        "WUR_kg_kWh": WUR_kg_kWh,
        "T_makeup_K": res.T_makeup,
        "Ex_mu_W": Ex_mu,
        "Ex_sup_core_W": Ex_sup_core,
        "Ex_exh_loss_W": Ex_exh_loss,
        "Ex_dest_core_amb_W": Ex_dest_core_amb,
        "Ex_product_W": Ex_product,
        "Ex_fuel_W": Ex_fuel,
        "Ex_dest_total_W": Ex_dest_total,
        "cv_core_exergy_rel_res_amb": cv_core_exergy_rel_res_amb,
        "cv_sys_exergy_rel_res": cv_sys_exergy_rel_res,
        "eta_ex": eta_ex,
        "Be_th": res.Be_th,
        "phi_m": res.phi_m,
        "N_s": res.N_s,
        "dM_CO2_ann_kg_yr": dM_CO2_ann,
        "C_inv_2024_USD": C_inv_2024,
        "C_tot_ann_USD_yr": C_tot_ann,
        "UCC_USD_kWh": UCC_USD_kWh,
    }


def evaluate_vc_chiller_reference(
    Q_cool_W: float,
    cfg: FourEConfig | None = None,
    c_vc_USD_kW: float | None = None,
) -> dict[str, float | str]:
    """Reference vapor-compression chiller baseline under identical cooling load & operating hours.

    Clearly flagged as ASSUMED_SCENARIO_BASELINE for Tier-2 post-optimality economic/CO2 benchmarking.
    """
    if cfg is None:
        cfg = FourEConfig()

    Q_cool_kW = Q_cool_W / 1000.0
    Q_cool_kWh_yr = cfg.tau_op_hr_yr * Q_cool_kW
    W_vc_elec_W = Q_cool_W / cfg.COP_vc_ref
    W_vc_elec_kW = W_vc_elec_W / 1000.0
    E_vc_ann_kWh = cfg.tau_op_hr_yr * W_vc_elec_kW
    M_CO2_vc_ann_kg_yr = E_vc_ann_kWh * cfg.EF_CO2_kg_kWh

    C_elec_vc_ann_USD_yr = E_vc_ann_kWh * cfg.tariff_elec_USD_kWh
    UCC_vc_op_USD_kWh = cfg.tariff_elec_USD_kWh / cfg.COP_vc_ref

    c_vc = cfg.c_vc_USD_kW_2024 if c_vc_USD_kW is None else float(c_vc_USD_kW)
    C_inv_vc_2024_USD = c_vc * Q_cool_kW
    C_cap_vc_ann_USD_yr = cfg.crf * C_inv_vc_2024_USD
    C_om_vc_ann_USD_yr = cfg.om_vc_fraction * C_inv_vc_2024_USD
    C_tot_vc_ann_USD_yr = C_elec_vc_ann_USD_yr + C_cap_vc_ann_USD_yr + C_om_vc_ann_USD_yr
    UCC_vc_tot_USD_kWh = C_tot_vc_ann_USD_yr / max(Q_cool_kWh_yr, 1e-12)

    return {
        "verification_status": "ASSUMED_SCENARIO_BASELINE",
        "COP_vc_ref": cfg.COP_vc_ref,
        "Q_cool_W": Q_cool_W,
        "W_vc_elec_W": W_vc_elec_W,
        "E_vc_ann_kWh": E_vc_ann_kWh,
        "M_CO2_vc_ann_kg_yr": M_CO2_vc_ann_kg_yr,
        "c_vc_USD_kW_2024": c_vc,
        "C_inv_vc_2024_USD": C_inv_vc_2024_USD,
        "C_elec_vc_ann_USD_yr": C_elec_vc_ann_USD_yr,
        "C_cap_vc_ann_USD_yr": C_cap_vc_ann_USD_yr,
        "C_om_vc_ann_USD_yr": C_om_vc_ann_USD_yr,
        "C_tot_vc_ann_USD_yr": C_tot_vc_ann_USD_yr,
        "UCC_vc_op_USD_kWh": UCC_vc_op_USD_kWh,
        "UCC_vc_tot_USD_kWh": UCC_vc_tot_USD_kWh,
    }



def evaluate_common_service(
    res: BVPResult, A_s_stack: float, Q_req_W: float, cfg: FourEConfig
) -> dict[str, float | None]:
    """Full IEC operation. Credit only required cooling. Signed roots, None for zero slope."""
    if not (isfinite(res.Q_cool) and 0 < Q_req_W <= res.Q_cool):
        raise ValueError("Positive required cooling must be met")
    if not (res.converged and not res.guards_active and len(res.local_residuals) == 5
            and all(abs(x) < 1e-8 for x in res.local_residuals.values())):
        raise ValueError("BVP convergence, guards or local residuals failed")
    hours = cfg.tau_op_hr_yr
    if not (hours > 0 and A_s_stack > 0 and cfg.COP_vc_ref > 0):
        raise ValueError("Expected positive hours, area and reference COP")
    iec = evaluate_four_e(res, A_s_stack, cfg)
    vc = evaluate_vc_chiller_reference(Q_req_W, cfg)
    service = hours * Q_req_W / 1000
    saved = float(vc["E_vc_ann_kWh"]) - hours * iec["W_elec_sys_W"] / 1000
    water = res.m_makeup * 3600 * hours / cfg.rho_water_kg_m3
    annual_factor = cfg.crf + cfg.om_fraction
    fixed_gap = (annual_factor * iec["C_inv_2024_USD"]
                 - (cfg.crf + cfg.om_vc_fraction) * float(vc["C_inv_vc_2024_USD"]))
    water_cost = water * cfg.tariff_water_USD_m3
    saved_cost = saved * cfg.tariff_elec_USD_kWh
    gap = fixed_gap + water_cost - saved_cost
    return {
        "UCC_iec_USD_kWh": iec["C_tot_ann_USD_yr"] / service,
        "UCC_vc_USD_kWh": float(vc["UCC_vc_tot_USD_kWh"]),
        "breakeven_elec_USD_kWh": (fixed_gap + water_cost) / saved if saved else None,
        "breakeven_water_USD_m3": (saved_cost - fixed_gap) / water if water else None,
        "breakeven_capex_USD": iec["C_inv_2024_USD"] - gap / annual_factor,
        "dM_CO2_ann_kg_yr": saved * cfg.EF_CO2_kg_kWh,
    }
