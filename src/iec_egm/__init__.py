"""iec_egm: Coupled Thermal, Diffusive, and Frictional EGM & 4E Solver for M-Cycle Dew-Point IECs."""

from .properties import (
    CP_A,
    CP_L,
    CP_V,
    H_FG_0,
    M_RATIO,
    P_REF_0,
    R_A,
    R_V,
    T_REF_0,
    DeadState,
    ex_stream_l,
    ex_stream_ma,
    h_l,
    h_ma,
    h_v,
    lewis_factor,
    moist_air_transport,
    omega_sat,
    p_v_sat,
    s_l,
    s_ma,
    s_v,
    t_dp_k,
    t_wb_k,
)
from .hydrodynamics import HydroConfig, axial_conduction_number, f_app_re, minor_loss_dp, nu_local
from .bvp_solver import (
    BVPResult,
    PairGeometry,
    StackConfig,
    run_grid_convergence_study,
    solve_pair_bvp,
    solve_stack_bvp,
)
from .kkt_analytical import KKTResult, asymptotic_scaling_law, solve_kkt_level1
from .four_e import FourEConfig, evaluate_four_e

__all__ = [
    "CP_A", "CP_L", "CP_V", "H_FG_0", "M_RATIO", "P_REF_0", "R_A", "R_V", "T_REF_0",
    "DeadState", "ex_stream_l", "ex_stream_ma", "h_l", "h_ma", "h_v", "lewis_factor",
    "moist_air_transport", "omega_sat", "p_v_sat", "s_l", "s_ma", "s_v", "t_dp_k", "t_wb_k",
    "HydroConfig", "axial_conduction_number", "f_app_re", "minor_loss_dp", "nu_local",
    "BVPResult", "PairGeometry", "StackConfig", "run_grid_convergence_study", "solve_pair_bvp", "solve_stack_bvp",
    "KKTResult", "asymptotic_scaling_law", "solve_kkt_level1",
    "FourEConfig", "evaluate_four_e",
]
