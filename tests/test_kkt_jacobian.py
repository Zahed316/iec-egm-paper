"""Finite-difference audit on both sides of the balanced capacity limit."""
from pathlib import Path
import sys
import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from iec_egm.kkt_analytical import KKTParams, evaluate_kkt_model


@pytest.mark.parametrize('ratio',[.8, .99999, 1., 1.00001, 1.2])
def test_balanced_and_unbalanced_gradients(ratio):
    params=KKTParams()
    x=np.array([.003,.85,ratio/params.derived()["C_ratio"],.65])
    exact=evaluate_kkt_model(x,params)
    keys=list(exact["g"])
    def values(z):
        f=evaluate_kkt_model(z,params)
        return np.array([f["S_tot"], *(f["g"][key] for key in keys)])
    jacobian=np.stack([exact["grad_S"],*(exact["grad_g"][key] for key in keys)])
    for i,step in enumerate(np.diag(1e-5*x)):
        derivative=(values(x+step)-values(x-step))/(2*step[i])
        np.testing.assert_allclose(derivative,jacobian[:,i],rtol=1e-6,atol=1e-8)


def test_reduced_capacity_uses_stack_inlet_mass_flow():
    from iec_egm.bvp_solver import solve_stack_bvp

    p = KKTParams()
    x = [.003, .85, .3, .65]
    reduced = evaluate_kkt_model(x, p)
    nonlinear = solve_stack_bvp(*x, p.T_in_C + 273.15, p.omega_in)
    assert nonlinear.converged
    heat_capacity = 1006 + 1860 * p.omega_in
    inferred_mass = reduced["Q_cool"] / ((1 - x[2]) * heat_capacity *
                                        (p.T_in_C - reduced["T_sup_C"]))
    assert inferred_mass == pytest.approx(nonlinear.m_da_in, rel=1e-12)
    assert reduced["Re_Dh"] == pytest.approx(nonlinear.Re_d_in, rel=1e-12)
