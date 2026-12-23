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
