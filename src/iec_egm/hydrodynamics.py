"""Hydrodynamics, laminar friction factor, Nusselt number, and minor losses.

Follows PHASE2_MATHEMATICAL_MODEL.md Eq. (19)-(22) and Red Line #2:
- mode="baseline_fd": 100% DOI-verified fully developed parallel-plate constants
  (f_F*Re = 24, Nu_fd = 7.54 [const T] or 8.235 [const q''], K_minor = 0).
- mode="developing_with_minor": Muzychka & Yovanovich (2009, 10.1115/1.4000377;
  2004, 10.1115/1.1643752) + minor losses, strictly gated on non-null PDF constants.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class HydroConfig:
    mode: str = "baseline_fd"          # "baseline_fd" | "developing_with_minor"
    fF_Re_fd: float = 24.0             # Fanning friction factor * Re for parallel plates
    Nu_fd: float = 7.54                # 7.54 (const T) or 8.235 (const q'')
    C4: float | None = None            # PDF-gated Muzychka & Yovanovich (2004)
    m_blend: float | None = None       # PDF-gated Muzychka & Yovanovich (2004)
    K_c: float = 0.0                   # PDF-gated contraction minor loss
    K_turn: float = 0.0                # PDF-gated 180-deg turning loss
    K_e: float = 0.0                   # PDF-gated expansion minor loss

    def validate(self) -> None:
        if self.mode == "developing_with_minor":
            if self.C4 is None or self.m_blend is None:
                raise ValueError(
                    "mode='developing_with_minor' requires PDF-verified (C4, m_blend) "
                    "from Muzychka & Yovanovich (2004, 10.1115/1.1643752)."
                )
        elif self.mode != "baseline_fd":
            raise ValueError(f"Unknown HydroConfig.mode: {self.mode!r}")


def f_app_re(z: float, D_h: float, Re_Dh: float, cfg: HydroConfig) -> float:
    """Apparent Fanning friction factor * Re_Dh (Eq. 19)."""
    if cfg.mode == "baseline_fd":
        return cfg.fF_Re_fd
    z_plus = max(z, 1e-12) / max(D_h * Re_Dh, 1e-12)
    return math.hypot(3.44 / math.sqrt(z_plus), cfg.fF_Re_fd)


def nu_local(z: float, D_h: float, Re_Dh: float, Pr: float, cfg: HydroConfig) -> float:
    """Local laminar Nusselt number Nu_z (Eq. 20)."""
    if cfg.mode == "baseline_fd":
        return cfg.Nu_fd
    cfg.validate()
    assert cfg.C4 is not None and cfg.m_blend is not None
    z_star = max(z, 1e-12) / max(D_h * Re_Dh * Pr, 1e-12)
    f_re = f_app_re(z, D_h, Re_Dh, cfg)
    term1 = cfg.C4 * f_re / math.sqrt(z_star)
    return (term1 ** cfg.m_blend + cfg.Nu_fd ** cfg.m_blend) ** (1.0 / cfg.m_blend)


def minor_loss_dp(K: float, rho: float, u: float) -> float:
    """Minor pressure drop K * rho * u^2 / 2 [Pa] (Eq. 22)."""
    return 0.5 * K * rho * u * u


def axial_conduction_number(
    k_w: float, t_w: float, rho_in: float, cp_a: float, H: float, u_in: float, L: float
) -> float:
    """Maranzana et al. (2004, 10.1016/j.ijheatmasstransfer.2004.04.016) axial conduction criterion M < 0.01."""
    return (k_w * t_w) / (rho_in * cp_a * H * u_in * L)
