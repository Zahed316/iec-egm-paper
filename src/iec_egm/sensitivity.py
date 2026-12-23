"""Re-evaluate a Sobol point on its original 40-cell mesh."""
from .bvp_solver import solve_stack_bvp
from .properties import omega_from_pv, p_v_sat
from .screening import numerical_failures

BASE = dict(tol=1e-13, entropy_order=4, anderson_depth=10)
REFINED = dict(tol=4e-15, entropy_order=16, anderson_depth=36)


def solve_sample(row, stack, hydro, settings):
    t, rh, h, length, r, speed = map(float, row)
    t += 273.15
    omega = omega_from_pv(rh * p_v_sat(t, "buck"), stack.P_in)
    return solve_stack_bvp(h / 1000, length, r, speed, t, omega, stack=stack,
                           hydro=hydro, sat_mode="buck", n_cells=40, **settings)


def checked_sample(row, stack, hydro):
    result = solve_sample(row, stack, hydro, BASE)
    if numerical_failures(result) and not result.guards_active:
        result = solve_sample(row, stack, hydro, REFINED)
    return result
