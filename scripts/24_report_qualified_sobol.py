"""Audit the recorded Sobol study and render its report and figure."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import runpy
import subprocess

import numpy as np

RUNNER = runpy.run_path(str(Path(__file__).with_name("23_qualified_sobol.py")))
OUTPUT = RUNNER["OUTPUT"]
ROOT = RUNNER["ROOT"]
METRICS = RUNNER["METRICS"]
SEEDS = RUNNER["SEEDS"]
SIZES = RUNNER["SIZES"]
LABELS = ("Entropy generation", "Entropy generation number", "Bejan number",
          "Core COP", "Packaged COP", "Exergy efficiency", "Annual CO₂ mitigation", "UCC")
TICKS = ("T in", "RH in", "H", "L", "r", "Frontal speed")
STAGE = {"qualification": (64 + 1024), "production": 8 * 512}


def load(path):
    return json.loads(path.read_text())


def verify_records(records, rows, expected_count):
    assert len(records) == len(rows) == expected_count
    np.testing.assert_array_equal([r["x"] for r in records], rows)
    for record in records:
        if record["errors"]:
            continue
        attempt = record["attempts"][-1]
        assert all(not a.get("guards", {}).get(k, 0) for a in record["attempts"]
                   for k in ("clamp_P_min_count", "clamp_omega_min_count", "clamp_T_film_bounds_count"))
        assert attempt["converged"] and not attempt["errors"]
        assert len(attempt["cells"]) == 5 and max(map(abs, attempt["cells"].values())) < 1e-8
        for key, threshold in (("energy", 1e-12), ("entropy_adjusted", 1e-11), ("exergy_adjusted", 1e-11)):
            assert abs(attempt[key]) < threshold
        assert set(attempt["limits"]) == {
            "RH_dry_face", "RH_dry_center", "RH_wet_face", "RH_wet_center",
            "Re_dry_face", "Re_wet_face", "Re_dry_center_bound", "Re_wet_center_bound",
        }
        assert all(0 <= v <= (2300 if key.startswith("Re_") else 1)
                   for key, v in attempt["limits"].items())
        assert all(np.isfinite(record["metrics"][m]) for m in METRICS)


def verify_checkpoints(records, name, signature, checkpoint_root):
    cache = checkpoint_root / signature / name
    for offset in range(0, len(records), 8):
        chunk = records[offset:offset + 8]
        path = cache / f"{offset:05d}.json"
        if not path.is_file():
            raise FileNotFoundError(f"Missing checkpoint {path}. Restore the run checkpoints from backup.")
        recovered = RUNNER["read_checkpoint"](
            path, dict(signature=signature, batch=name, offset=offset),
            [r["x"] for r in chunk],
        )
        assert recovered == chunk


def render_plot(ladder, destination):
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(4, 2, figsize=(10, 11), layout="constrained")
    y = np.arange(6)
    for ax, metric, label in zip(axes.flat, METRICS, LABELS, strict=True):
        ax.axvline(0, color=".7", lw=.8)
        entry = ladder["42"]["512"][metric]
        for order, color, shift, shape in (("S1", "#246398", -.14, "o"), ("ST", "#9f3f20", .14, "s")):
            points = entry[f"{order}_raw"]
            limits = np.array(entry[f"{order}_ci_95"])
            ax.hlines(y + shift, limits[:, 0], limits[:, 1], color=color, lw=1.1)
            ax.scatter(points, y + shift, color=color, marker=shape, s=16, label=order)
        ax.set_title(label, fontsize=11, loc="left")
        ax.set_yticks(y, TICKS)
        ax.invert_yaxis()
        ax.grid(axis="x", alpha=.2)
    axes[0, 0].legend(loc="best", ncols=2, frameon=False, fontsize=9)
    figure.suptitle("Sobol indices and paired 95% intervals · seed 42, N = 512")
    figure.supxlabel("Unclamped sensitivity index")
    for extension in ("png", "pdf"):
        figure.savefig(destination / f"figures/qualified_sobol.{extension}", dpi=240)
    plt.close(figure)


def fmt_range(values):
    values = list(values)
    return f"{min(values):.4g} to {max(values):.4g}"


def verify_source(provenance, signature):
    revisions = load(OUTPUT / "source_revisions.json")
    revision = revisions.get(signature)
    for path, expected in provenance["files"].items():
        if revision:
            source = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
        else:
            source = (ROOT / path).read_bytes()
        if sha256(source).hexdigest() != expected:
            raise ValueError(f"Source checksum mismatch: {path}")


def main():
    if not __debug__:
        raise SystemExit("Run the audit without Python optimization so verification checks execute.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Require saved checkpoints and archived files")
    parser.add_argument("--render", action="store_true", help="Regenerate the published report and figure")
    parser.add_argument("--destination", type=Path, default=ROOT, help="Destination tree for rendered artifacts")
    parser.add_argument("--run-dir", type=Path, default=OUTPUT)
    args = parser.parse_args()
    run_dir = args.run_dir.resolve()
    if args.render and run_dir != OUTPUT:
        parser.error("Rendering targets the published run. Audit an experimental directory without --render.")
    checkpoint_root = (RUNNER["CACHE"] / OUTPUT.name if run_dir == OUTPUT
                       else run_dir / ".checkpoints")
    active = load(run_dir / "active_run.json")
    if args.render and active["stage"] != "complete":
        parser.error("Rendering the published figure requires a complete, admissible run.")
    signature = active["signature"]
    version = run_dir / signature
    domain = load(version / "domain.json")
    assert RUNNER["digest"](domain["provenance"]) == signature
    assert domain["signature"] == signature
    originals = load(OUTPUT / "original_hashes.json")
    tracked_originals = {name: value for name, value in originals.items()
                         if not name.startswith("data/.sobol_cache/")}
    RUNNER["verify_originals"](originals if args.full else tracked_originals)
    if args.full:
        verify_source(domain["provenance"], signature)
    frozen = load(version / f"{domain['qualification']}.json")
    migration = version / "qualification_import.json"
    if args.full and migration.is_file():
        source = load(migration)
        previous = source["previous_signature"]
        old_cache = checkpoint_root / previous
        for name, checksum in source["previous_checksums"].items():
            old = load(old_cache / name)
            new = load(checkpoint_root / signature / name)
            assert old["sha256"] == checksum == RUNNER["digest"](old["payload"])
            assert old["payload"]["records"] == new["payload"]["records"]
    lo = np.array(domain["lo"])
    hi = np.array(domain["hi"])
    for step in range(domain["contraction"] + 1):
        name = f"qualification_{step}"
        trial = load(version / f"{name}.json")
        low, high = map(np.array, (trial["lo"], trial["hi"]))
        rows = [list(c) for c in product(*zip(low, high, strict=True))]
        rows.extend(low + np.random.default_rng(8149).random((1024, len(lo))) * (high - low))
        verify_records(trial["records"], rows, STAGE["qualification"])
        if args.full:
            verify_checkpoints(trial["records"], name, signature, checkpoint_root)
        assert trial["invalid"] == sum(bool(r["errors"]) for r in trial["records"])
        assert bool(trial["invalid"]) == (step < domain["contraction"])
    assert frozen["lo"] == domain["lo"] and frozen["hi"] == domain["hi"]
    print(f"Verified {len(originals) if args.full else len(tracked_originals)} original file hashes "
          "and all qualification records.")
    if active["stage"] == "qualified":
        return

    batches = {}
    for seed in SEEDS:
        design = RUNNER["sobol_blocks"](lo, hi, seed, 9)
        np.testing.assert_array_equal(design[:, :256], RUNNER["sobol_blocks"](lo, hi, seed, 8))
        name = f"production_{seed}"
        batch = load(version / f"{name}.json")["records"]
        verify_records(batch, design.reshape(-1, len(lo)), STAGE["production"])
        if args.full:
            verify_checkpoints(batch, name, signature, checkpoint_root)
        batches[str(seed)] = batch
    invalid = {seed: sum(bool(r["errors"]) for r in batch) for seed, batch in batches.items()}
    assert invalid == active["invalid"]
    all_records = [r for batch in batches.values() for r in batch]
    assert len(all_records) == active["evaluations"] == 12288

    lines = ["# Physically screened Sobol study", "",
             f"The frozen domain passed 64 corner and 1024 interior tests. "
             f"The 40-cell production run recorded {len(all_records)} evaluations. "
             f"The original run verified all {len(originals)} archived file hashes. "
             "The checkout audit recomputes the results from the published records. "
             "The full audit also checks the original files and local checkpoints.", "",
             "| Input | Lower | Upper |", "|---|---:|---:|"]
    lines.extend(f"| {k} | {a:g} | {b:g} |" for k, a, b in zip(domain["variables"], lo, hi, strict=True))
    links = [f"[Frozen domain]({signature}/domain.json)",
             f"[Qualification]({signature}/{domain['qualification']}.json)",
             *[f"[Seed {seed} diagnostics]({signature}/production_{seed}.json)" for seed in SEEDS],
             "[Original file hashes](original_hashes.json)"]
    if not any(invalid.values()):
        links.append(f"[Indices, intervals and ranks]({signature}/statistics.json)")
    lines.extend(["", " · ".join(links)])
    lines.extend(["", "The bounds cover short cores. The study does not establish sensitivity for longer Pareto designs "
                  "or prove validity between sampled coordinates. The packaged-unit and tariff assumptions are held fixed.",
                  "", f"Production invalid counts by seed are {invalid}."])
    if any(invalid.values()):
        errors = Counter(err for record in all_records for err in record["errors"])
        lines.extend(["", f"All rankings are withheld. Recorded failures by cause are {dict(errors)}."])
    else:
        saved = load(version / "statistics.json")
        ladder = saved["ladder"]
        assert saved["signature"] == signature and saved["domain"] == domain
        assert saved["bootstrap_replicates"] == 1000 and saved["invalid"] == invalid
        assert saved["evaluations"] == len(all_records)
        assert set(ladder) == set(map(str, SEEDS))
        for seed, records in batches.items():
            recomputed = RUNNER["stats"](records, (8, 512), int(seed))
            assert set(ladder[seed]) == set(recomputed)
            for size, metrics in recomputed.items():
                assert set(ladder[seed][size]) == set(metrics)
                for metric, estimates in metrics.items():
                    assert set(ladder[seed][size][metric]) == set(estimates)
                    for order, values in estimates.items():
                        np.testing.assert_allclose(ladder[seed][size][metric][order], values,
                                                   rtol=1e-11, atol=1e-13)
        assert set(saved["rank_spearman"]) == set(map(str, SIZES))
        for size in SIZES:
            pairs = saved["rank_spearman"][str(size)]
            assert set(pairs) == {f"{a}-{b}" for a, b in combinations(SEEDS, 2)}
            for pair, entries in pairs.items():
                a, b = pair.split("-")
                assert set(entries) == set(METRICS)
                for metric, orders in entries.items():
                    assert set(orders) == {"S1_raw", "ST_raw"}
                    for order, rho in orders.items():
                        assert rho == RUNNER["compare_ranks"](ladder[a][str(size)][metric][order],
                                                             ladder[b][str(size)][metric][order])
        for label, records in (("Qualification", frozen["records"]), ("Production", all_records)):
            last = [r["attempts"][-1] for r in records]
            max_re = max(v for a in last for k, v in a["limits"].items() if k.startswith("Re_"))
            max_rh = max(v for a in last for k, v in a["limits"].items() if k.startswith("RH_"))
            retries = sum(len(r["attempts"]) > 1 for r in records)
            lines.extend(["", f"{label} peak Reynolds number {max_re:.5f}, peak RH {max_rh:.6f}, "
                          f"and {retries} same-coordinate retries."])
            lines.append("Maximum absolute residuals " + ", ".join(
                f"{k.replace('_', ' ')} {max(abs(a[k]) for a in last):.3g}"
                for k in ("energy", "entropy_raw", "entropy_adjusted", "exergy_raw", "exergy_adjusted"))
                         + f", local {max(abs(v) for a in last for v in a['cells'].values()):.3g}.")
        lines.extend(["", "The first 256 paired rows are nested within each 512-row design. "
                      "Intervals use 1000 paired row-resamples per seed and size. They describe empirical row-resampling "
                      "uncertainty within a scrambled design. Between-seed variation is reported separately.",
                      "", "| Output | Range | Largest absolute index change, 256 to 512 | "
                      "512-row pairwise ρ for S1 | 512-row pairwise ρ for ST | Largest ST inputs (42 / 137 / 2026) |",
                      "|---|---:|---:|---|---|---|"])
        for key in METRICS:
            delta = max(abs(a - b) for seed in ladder for order in ("S1_raw", "ST_raw")
                        for a, b in zip(ladder[seed]["256"][key][order], ladder[seed]["512"][key][order], strict=True))
            ranks = saved["rank_spearman"]["512"].values()
            rho = [", ".join("undefined" if pair[key][order] is None else f"{pair[key][order]:.2f}"
                             for pair in ranks) for order in ("S1_raw", "ST_raw")]
            top = " / ".join(TICKS[np.argmax(ladder[str(seed)]["512"][key]["ST_raw"])] for seed in SEEDS)
            bounds = fmt_range(r["metrics"][key] for r in all_records)
            lines.append(f"| {key} | {bounds} | {delta:.3f} | {rho[0]} | {rho[1]} | {top} |")
        lines.extend(["", "Pair order is 42–137, 42–2026 and 137–2026."])
        for size in SIZES:
            defined_ranks = [(value, pair, metric, order)
                             for pair, metrics in saved["rank_spearman"][str(size)].items()
                             for metric, orders in metrics.items() for order, value in orders.items()
                             if value is not None]
            if defined_ranks:
                value, pair, metric, order = min(defined_ranks)
                rank_summary = (f"All pairwise ranks agreed at {size} rows (ρ = 1)."
                                if value == 1.0 else
                                f"At {size} rows the minimum pairwise ρ was {value:.3f} "
                                f"for {metric}, {order.removesuffix('_raw')}, seeds {pair}.")
                lines.append(rank_summary)
        zero_counts = [sum(low <= 0 <= high
                           for metric in ladder[str(seed)]["512"].values()
                           for low, high in metric["S1_ci_95"]) for seed in SEEDS]
        lines.extend(["", f"At 512 rows, {', '.join(map(str, zero_counts))} of 48 first-order intervals "
                      "included zero for seeds 42, 137 and 2026, respectively. The JSON includes every "
                      "interval and both sizes. All indices retain their original numerical signs.",
                      "", "![Seed 42, 512-row sensitivity with paired intervals](../../figures/qualified_sobol.png)"])
        if args.render:
            (args.destination / "figures").mkdir(parents=True, exist_ok=True)
            render_plot(ladder, args.destination)

    if args.render:
        destination = args.destination / OUTPUT.relative_to(ROOT)
        destination.mkdir(parents=True, exist_ok=True)
        (destination / "report.md").write_text("\n".join(lines) + "\n")
    mode = "Full" if args.full else "Checkout"
    print(f"{mode} Sobol audit passed for {len(all_records)} evaluation records. Invalid by seed: {invalid}")


if __name__ == "__main__":
    main()
