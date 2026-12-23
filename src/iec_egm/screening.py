"""Numerical acceptance and common physical constraints for stack designs."""
from math import isfinite
from .kkt_analytical import KKTParams


def numerical_failures(b):
    cells = b.local_residuals
    checks = {
        "iteration": b.converged,
        "guards": not b.guards_active,
        "cells": len(cells) == 5 and all(abs(v) < 1e-8 for v in cells.values()),
        "energy": abs(b.energy_rel_res) < 1e-12,
        "entropy": abs(b.entropy_rel_res_buck_adj) < 1e-11,
        "exergy": abs(b.exergy_rel_res_buck_adj) < 1e-11,
    }
    return [key for key, ok in checks.items() if not ok]


def failures(x, b, load, pressure=300.):
    """x is H [m], L [m], r, u_f [m/s]. No slack in the physical tests."""
    domain = KKTParams()
    checks = {
        "capacity": isfinite(b.Q_cool) and b.Q_cool >= load,
        "pressure": 0 <= b.dP_branch_w <= pressure,
        "laminar": all(0 <= v <= domain.Re_max for v in (b.Re_d_in, b.Re_d_max, b.Re_w_max)),
        "box": len(x)==4 and all(getattr(domain,k+"_min") <= v <= getattr(domain,k+"_max")
                                 for k,v in zip(("H","L","r","u_f"),x)),
    }
    return numerical_failures(b) + [key for key,ok in checks.items() if not ok]


def dry_peak_rh(b):
    """Dry-side condensation is outside the constant-humidity model."""
    from .properties import pv_pa_from_omega, p_v_sat
    return max(pv_pa_from_omega(b.omega_in, p)[0] / p_v_sat(t, b.sat_mode)
               for t, p in zip(b.T_d, b.P_d, strict=True))


def sampled_stream_limits(b):
    """Check final faces and FVM midpoints for saturation and laminar flow."""
    from .properties import moist_air_transport, pv_pa_from_omega, p_v_sat

    limits = {}
    for stream, temperatures, humidities, pressures, mass_flow in (
        ("dry", b.T_d, [b.omega_in] * len(b.T_d), b.P_d, b.m_da_in),
        ("wet", b.T_w, b.omega_w, b.P_w, b.m_da_w),
    ):
        faces = list(zip(temperatures, humidities, pressures, strict=True))
        centers = [tuple((a + z) / 2 for a, z in zip(left, right, strict=True))
                   for left, right in zip(faces[:-1], faces[1:], strict=True)]
        for location, states in (("face", faces), ("center", centers)):
            ratios = []
            for t, omega, pressure in states:
                vapor_pressure = pv_pa_from_omega(omega, pressure)[0]
                ratio = vapor_pressure / p_v_sat(t, b.sat_mode)
                ratios.append(ratio if isfinite(ratio) and ratio >= 0 else float("inf"))
            limits[f"RH_{stream}_{location}"] = max(ratios)
            # Re is proportional to (1 + omega) / mu at constant dry-air flow.
            # The solver reports center maxima and both endpoint values.
            if location == "face":
                factors = [(1 + w) / moist_air_transport(t, w, p)["mu"]
                           for t, w, p in states]
                if stream == "dry":
                    reference = b.Re_d_in / factors[0]
                else:
                    # Same channel area and hydraulic diameter in this model.
                    reference = dry_reference * mass_flow / b.m_da_in
                limits[f"Re_{stream}_face"] = reference * max(factors)
                if stream == "dry":
                    dry_reference = reference
    limits.update(Re_dry_center_bound=b.Re_d_max, Re_wet_center_bound=b.Re_w_max)
    return limits
