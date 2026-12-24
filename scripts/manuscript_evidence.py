"""Shared Sobol manuscript blocks and PDF build provenance (standard library)."""
from hashlib import sha256
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "data/qualified_sobol_v1"
MANUSCRIPT = ROOT / "manuscript"
MANIFEST = MANUSCRIPT / "pdf_build_manifest.json"
FILES = ("main_en.tex", "main_fa.tex", "manuscript_en.md", "manuscript_fa.md")
FIGURE_NAMES = ("capacity", "liu_errors", "residuals", "closure", "archive_front",
                "service", "batch_quality", "qualified_sobol", "liu_capacity_review")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def summary(run=RUN):
    state = read_json(run / "active_run.json")
    if state["stage"] != "complete" or any(state["invalid"].values()):
        raise ValueError("Manuscript results require a complete, admissible production run.")
    saved = read_json(run / state["signature"] / "statistics.json")
    ladder = saved["ladder"]
    seeds = sorted(ladder, key=int)
    metrics = list(ladder[seeds[0]]["512"])
    orders = ("S1_raw", "ST_raw")
    changes = [
        max(abs(a - b) for seed in ladder.values() for metric in metrics
            for a, b in zip(seed["256"][metric][order], seed["512"][metric][order], strict=True))
        for order in orders
    ]
    low_256 = min(
        (value, metric, order)
        for pair in saved["rank_spearman"]["256"].values()
        for metric, ranking in pair.items() for order, value in ranking.items()
        if value is not None
    )
    ranks_512 = [v for pair in saved["rank_spearman"]["512"].values()
                 for rank in pair.values() for v in rank.values()]
    zero = [sum(low <= 0 <= high for entry in ladder[seed]["512"].values()
                for low, high in entry["S1_ci_95"]) for seed in seeds]
    winners = {
        metric: {max(range(len(indices)), key=indices.__getitem__)
                 for seed in ladder.values() for order in orders
                 for indices in (seed["512"][metric][order],)}
        for metric in metrics
    }
    humidity = sum(entry == {1} for entry in winners.values())
    all_first_attempt = all(
        len(r["attempts"]) == 1 and not any(
            r["attempts"][0]["guards"].get(key, 0)
            for key in ("clamp_P_min_count", "clamp_omega_min_count", "clamp_T_film_bounds_count")
        )
        for seed in seeds
        for r in read_json(run / state["signature"] / f"production_{seed}.json")["records"]
    )
    if (low_256[1:] != ("N_s", "S1_raw") or set(ranks_512) != {1.0}
            or humidity != len(metrics) - 1 or winners["eta_ex"] != {0} or not all_first_attempt):
        raise ValueError("Update the bilingual results narrative for the changed statistical findings.")
    return state["evaluations"], changes, low_256[0], zero, seeds, humidity


def paragraphs(run=RUN):
    n, (first, total), rho, zero, seeds, humidity = summary(run)
    en_zeros = f"{zero[0]}, {zero[1]} and {zero[2]}"
    en_seeds = f"{seeds[0]}, {seeds[1]} and {seeds[2]}"
    en = (
        f"All {n:,} production evaluations passed on the first attempt, with zero state clamps. "
        f"From 256 to 512 rows, the largest absolute index changes were {first:.5f} for first-order effects "
        f"and {total:.5f} for total-order effects. At 256 rows, the lowest pairwise Spearman coefficient "
        f"was {rho:.3f} for the first-order ranking of the entropy generation number. At 512 rows, every "
        f"pairwise coefficient was 1. Inlet relative humidity led both index families for {humidity} responses, "
        f"and inlet temperature led for exergy efficiency. At 512 rows, {en_zeros} of the 48 first-order intervals "
        f"included zero for seeds {en_seeds}, respectively. The numerical supplement reports all intervals and rank comparisons."
    )
    counts_fa = '، '.join(map(str, zero))
    seeds_fa = '، '.join(seeds)
    fa = (
        f"هر {n} ارزیابی تولید در نخستین تلاش پذیرفته شد و هیچ کران‌گذاری متغیر حالت رخ نداد. "
        f"از 256 تا 512 ردیف، بیشترین تغییر مطلق شاخص‌های مرتبهٔ اول و اثر کل به‌ترتیب {first:.5f} و {total:.5f} بود. "
        f"در 256 ردیف، کمترین ضریب همبستگی جفتی اسپیرمن برای رتبه‌بندی مرتبهٔ اول عدد تولید آنتروپی برابر با {rho:.3f} بود. "
        f"در 512 ردیف، همهٔ ضرایب جفتی برابر با 1 بودند. رطوبت نسبی ورودی در هر دو خانوادهٔ شاخص برای {humidity} پاسخ بیشترین اثر را داشت "
        f"و دمای ورودی در بازده اگزرژی بیشترین اثر را داشت. در 512 ردیف، به‌ترتیب {counts_fa} مورد از 48 بازهٔ مرتبهٔ اول "
        f"برای بذرهای {seeds_fa} شامل صفر بودند. پیوست عددی همهٔ بازه‌ها و مقایسه‌های رتبه را ارائه می‌دهد."
    )
    return en, re.sub(r"\d+(?:\.\d+)?", lambda number: number[0].translate(
        str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")), fa)


def block_pattern(name):
    opening, closing = ("% ", "") if name.endswith(".tex") else ("<!-- ", " -->")
    begin = opening + "BEGIN SOBOL RESULTS" + closing
    end = opening + "END SOBOL RESULTS" + closing
    return re.compile(r"(?m)^" + re.escape(begin) + r"\n([^\n]+)\n" + re.escape(end) + r"$")


def expected_blocks(run=RUN):
    en, fa = paragraphs(run)
    return dict(zip(FILES, (en, fa, en, fa), strict=True))


def mismatched_blocks(documents, run=RUN):
    return [name for name, paragraph in expected_blocks(run).items()
            if block_pattern(name).findall(documents[name]) != [paragraph]]


def sync_manuscripts(directory=MANUSCRIPT):
    updates = {}
    for name, paragraph in expected_blocks().items():
        path = directory / name
        content = path.read_text(encoding="utf-8")
        pattern = block_pattern(name)
        if len(pattern.findall(content)) != 1:
            raise ValueError(f"Expected exactly one results block in {name}")
        updates[path] = pattern.sub(lambda match: match[0].replace(match[1], paragraph), content)
    for path, content in updates.items():
        path.write_text(content, encoding="utf-8")


def pdf_evidence(root):
    tex_paths = [f"manuscript/{name}" for name in ("main_en.tex", "main_fa.tex", "highlights_en.tex", "references.bib")]
    figure_paths = [f"figures/{name}.pdf" for name in FIGURE_NAMES]
    pdf_paths = ["manuscript/main_en.pdf", "manuscript/main_fa.pdf"]
    return {path: sha256((root / path).read_bytes()).hexdigest() for path in tex_paths + figure_paths + pdf_paths}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    sync = commands.add_parser("sync")
    sync.add_argument("--directory", type=Path, default=MANUSCRIPT)
    record = commands.add_parser("record-build")
    record.add_argument("build", type=Path)
    args = parser.parse_args()
    if args.command == "sync":
        sync_manuscripts(args.directory)
    else:
        evidence = pdf_evidence(args.build)
        if evidence != pdf_evidence(ROOT):
            raise SystemExit("Built PDFs or inputs differ from the checkout.")
        MANIFEST.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
