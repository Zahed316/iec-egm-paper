from dataclasses import replace
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from iec_egm.bvp_solver import StackConfig, solve_stack_bvp
from iec_egm.four_e import FourEConfig, evaluate_four_e, evaluate_common_service


def test_service_and_fans():
    stack = StackConfig()
    res = solve_stack_bvp(H=.004, L=.8, r=.4, u_f=1.2, T_in=308.15, omega_in=.0112,
                          stack=stack, sat_mode="cc", n_cells=100, tol=1e-13)
    area = stack.A_s(.004, .8)
    cfg = FourEConfig(dP_ext_Pa=80, W_aux_W=15, discount_rate_i=0)
    assert cfg.crf == 1 / cfg.lifetime_n_yr
    split = evaluate_four_e(res, area, cfg)
    cfg = replace(cfg, fan_topology="common")
    common = evaluate_four_e(res, area, cfg)
    assert common["W_head_W"] == pytest.approx(common["W_hyd_ext_W"] / 80 * res.dP_branch_w)
    assert common["W_elec_sys_W"] > split["W_elec_sys_W"]
    assert common["Ex_dest_core_amb_W"] == split["Ex_dest_core_amb_W"]
    load = res.Q_cool / 2
    out = evaluate_common_service(res, area, load, cfg)
    assert out["UCC_iec_USD_kWh"] == pytest.approx(2 * common["UCC_USD_kWh"])
    for field, key in [("tariff_elec_USD_kWh", "breakeven_elec_USD_kWh"),
                       ("tariff_water_USD_m3", "breakeven_water_USD_m3")]:
        at_root = evaluate_common_service(res, area, load, replace(cfg, **{field: out[key]}))
        assert at_root["UCC_iec_USD_kWh"] == pytest.approx(at_root["UCC_vc_USD_kWh"])
    with pytest.raises(ValueError):
        evaluate_common_service(res, area, res.Q_cool + 1, cfg)
    with pytest.raises(ValueError):
        evaluate_common_service(replace(res, guards_active=True), area, load, cfg)
