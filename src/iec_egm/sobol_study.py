"""Sampling, statistics and checkpoint integrity for the qualified Sobol study."""
import hashlib
import json

import numpy as np
from scipy.stats import qmc, spearmanr


VARIABLES = ("T_in_C", "RH_in", "H_mm", "L_m", "r", "u_f")
METRICS = ("S_gen", "N_s", "Be_th", "COP_e_core", "COP_e_sys", "eta_ex", "CO2", "UCC")
LOWER = np.array([28, .15, 5.5, .20, .45, .9])
UPPER = np.array([42, .50, 6.5, .30, .65, 1.2])
SEEDS = (42, 137, 2026)
SIZES = (256, 512)


def sobol_blocks(lo, hi, seed, exponent):
    units = qmc.Sobol(d=2 * len(lo), scramble=True, seed=seed).random_base2(exponent)
    unit_a, unit_b = np.split(units, 2, axis=1)
    a = lo + unit_a * (hi - lo)
    b = lo + unit_b * (hi - lo)
    hybrids = []
    for i in range(len(lo)):
        hybrid = a.copy()
        hybrid[:, i] = b[:, i]
        hybrids.append(hybrid)
    return np.stack([a, b, *hybrids])


def estimate(blocks):
    """Centered Saltelli first-order and Jansen total-order estimates."""
    blocks = np.asarray(blocks)
    a, b, *ab = blocks
    pooled = np.concatenate((a, b), axis=-1)
    var = np.var(pooled, axis=-1, ddof=1)
    if not np.all(np.isfinite(blocks)) or np.any(var <= 0):
        raise ValueError("Sobol estimates require finite, nonconstant outputs")
    mean = np.mean(pooled, axis=-1, keepdims=True)
    s1 = np.mean((b - mean) * (ab - a), axis=-1) / var
    st = .5 * np.mean((a - ab) ** 2, axis=-1) / var
    return s1, st


def summarize(blocks, indices):
    s1, st = estimate(blocks)
    boot_s1, boot_st = estimate(blocks[:, indices])
    return dict(S1_raw=s1.tolist(), ST_raw=st.tolist(),
                S1_ci_95=np.percentile(boot_s1, [2.5, 97.5], axis=1).T.tolist(),
                ST_ci_95=np.percentile(boot_st, [2.5, 97.5], axis=1).T.tolist())


def compare_ranks(a, b):
    rho = spearmanr(a, b).statistic
    return float(rho) if np.isfinite(rho) else None


def canonical(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def write_checkpoint(path, identity, records):
    payload = dict(identity=identity, records=records)
    write_json(path, dict(payload=payload, sha256=digest(payload)))


def read_checkpoint(path, identity, rows):
    envelope = json.loads(path.read_text())
    payload = envelope["payload"]
    if (digest(payload) != envelope["sha256"] or payload["identity"] != identity
            or [record["x"] for record in payload["records"]] != rows):
        raise ValueError(f"Checkpoint integrity failure: {path}")
    return payload["records"]


def write_json(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(canonical(data) + "\n")
    tmp.replace(path)
