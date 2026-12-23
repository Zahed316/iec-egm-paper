#!/usr/bin/env python3
"""Check revised manuscript against saved replay and common-service measurements."""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path
from manuscript_evidence import MANIFEST, mismatched_blocks, pdf_evidence

ROOT = Path(__file__).resolve().parents[1]
TEX_PATH = ROOT / "manuscript" / "main_en.tex"
HL_PATH = ROOT / "manuscript" / "highlights_en.tex"
BIB_PATH = ROOT / "manuscript" / "references.bib"
PDF_PATH = ROOT / "manuscript" / "main_en.pdf"
MD_EN_PATH = ROOT / "manuscript" / "manuscript_en.md"
MD_FA_PATH = ROOT / "manuscript" / "manuscript_fa.md"
MANIFEST_PATH = ROOT / "data" / "manuscript_refs_manifest.json"
PARETO_CSV = ROOT / "data" / "phase3_pareto_front.csv"
FOUR_E_JSON = ROOT / "data" / "phase3_4e_sensitivity.json"
REPORT_PATH = ROOT / "data" / "phase5_submission_audit_report.md"


def strip_latex_for_len(s: str) -> str:
    s = re.sub(r"\\mathrm\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\varepsilon", "eps", s)
    s = s.replace("$", "").replace("{", "").replace("}", "").replace(r"\%", "%")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def main() -> int:
    tex = TEX_PATH.read_text(encoding="utf-8")
    hl = HL_PATH.read_text(encoding="utf-8")
    bib = BIB_PATH.read_text(encoding="utf-8")
    md_en = MD_EN_PATH.read_text(encoding="utf-8")
    md_fa = MD_FA_PATH.read_text(encoding="utf-8")
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    tex_fa = (ROOT / "manuscript/main_fa.tex").read_text()
    checks: list[tuple[str, bool, str]] = []

    # 1. PDF existence and non-trivial size
    pdf_bytes = PDF_PATH.stat().st_size if PDF_PATH.exists() else 0
    checks.append(("Compiled main_en.pdf exists (>100 KB)", pdf_bytes > 100_000, f"{pdf_bytes:,} bytes"))
    pdf_fa_path = ROOT / "manuscript" / "main_fa.pdf"
    pdf_fa_bytes = pdf_fa_path.stat().st_size if pdf_fa_path.exists() else 0
    checks.append(("Compiled main_fa.pdf exists (>100 KB)", pdf_fa_bytes > 100_000, f"{pdf_fa_bytes:,} bytes"))
    expected_pdf_evidence = json.loads(MANIFEST.read_text()) if MANIFEST.is_file() else {}
    actual_pdf_evidence = pdf_evidence(ROOT) if all(p.is_file() for p in (PDF_PATH, pdf_fa_path)) else {}
    stale = sorted(key for key in expected_pdf_evidence.keys() | actual_pdf_evidence.keys()
                   if expected_pdf_evidence.get(key) != actual_pdf_evidence.get(key))
    checks.append(("Both PDFs match the recorded build and current source and figure hashes",
                   bool(expected_pdf_evidence) and not stale, f"Changed inputs or PDFs: {stale}"))

    # 2. Citation & BibTeX integrity
    cite_keys: set[str] = set()
    for m in re.finditer(r"\\cite\{([^}]+)\}", tex + tex_fa):
        for k in m.group(1).split(","):
            cite_keys.add(k.strip())
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
    manifest_keys = {e["cite_key"] for e in manifest["entries"]}
    missing_in_bib = sorted(cite_keys - bib_keys)
    missing_in_manifest = sorted(cite_keys - manifest_keys)
    checks.append((
        "All \\cite keys present in references.bib",
        len(missing_in_bib) == 0,
        f"{len(cite_keys)} cited / {len(bib_keys)} in bib; missing={missing_in_bib}",
    ))
    checks.append((
        "All \\cite keys verified in manuscript_refs_manifest.json",
        len(missing_in_manifest) == 0,
        f"{manifest['doi_verified_count']} DOI-verified + {manifest['no_doi_historical_count']} [No DOI]",
    ))

    # 3. Highlights character length gate (Elsevier Energy: 3-5 bullets, <= 85 chars)
    bullets = re.findall(r"\\item\s+(.+)", hl)
    hl_ok = 3 <= len(bullets) <= 5 and all(len(strip_latex_for_len(b)) <= 85 for b in bullets)
    hl_lens = [len(strip_latex_for_len(b)) for b in bullets]
    checks.append((
        "Elsevier Energy Highlights (3-5 bullets, <= 85 chars)",
        hl_ok,
        f"count={len(bullets)}, rendered_lens={hl_lens}",
    ))

    docs = [tex, tex_fa, md_en, md_fa]
    figs = ("capacity", "liu_errors", "residuals", "closure", "archive_front", "service", "batch_quality")
    sobol_path = ROOT / "data/qualified_sobol_v1"
    if (sobol_path / "active_run.json").is_file():
        state = json.loads((sobol_path / "active_run.json").read_text())
        version = sobol_path / state["signature"]
        domain = json.loads((version / "domain.json").read_text())
        trial = json.loads((version / f"{domain['qualification']}.json").read_text())
        translation = str.maketrans("۰۱۲۳۴۵۶۷۸۹٫", "0123456789.")
        checks.append(("Qualified Sobol box in all four manuscripts",
                       trial["invalid"] == 0 and len(trial["records"]) == 1088
                       and domain["lo"] == trial["lo"] and domain["hi"] == trial["hi"]
                       and all(all(str(k) in d.translate(translation) for k in (64, 1024, 1088))
                               for d in docs),
                       f"{trial['corners']} corners and {trial['probes']} interior points"))
        if state["stage"] != "qualified":
            invalid = sum(state["invalid"].values())
            report = sobol_path / "report.md"
            checks.append(("Production Sobol evidence and disclosure",
                           state["evaluations"] == 12288 and report.is_file()
                           and all("12288" in d.translate(translation).replace(",", "") for d in docs)
                           and bool(invalid) == (state["stage"] == "blocked")
                           and (version / "statistics.json").is_file() == (invalid == 0),
                           f"{state['evaluations']} runs, {invalid} invalid"))
        if state["stage"] == "complete":
            figs += ("qualified_sobol",)
            mismatch = mismatched_blocks({"main_en.tex": tex, "main_fa.tex": tex_fa,
                                          "manuscript_en.md": md_en, "manuscript_fa.md": md_fa})
            checks.append(("Generated Sobol results match all four manuscript sources",
                           not mismatch, f"Mismatched or duplicate blocks: {mismatch}"))
    missing = [name for name in figs if not all(
        f"../figures/{name}.{ext}" in doc and (ROOT / f"figures/{name}.{ext}").is_file()
        for doc, ext in zip(docs, ("pdf", "pdf", "png", "png")))]
    checks.append((f"All {len(figs)} evidence figures in both languages and formats", not missing, str(missing)))

    def records(filename):
        with (ROOT / "data" / filename).open() as f:
            return list(csv.DictReader(f))

    replay = records("design_replay.csv")
    costs = records("common_service.csv")
    good = [row for row in costs if row["status"] == "accepted"]
    base = [row for row in good if row["fan"]=="split" and
            [float(row[k]) for k in ("elec_USD_kWh","water_USD_m3","lifetime_yr","IEC_cost_factor")] == [.12,1.5,15,1]]
    anchors = []
    for row in replay:
        if row["id"]=="KKT":
            q = float(row["Q_W"])
            anchors.extend((f"{q:.2f}", f"{100*(1-q/float(row['load_W'])):.2f}"))
    for row in base:
        anchors.extend([f"{float(row['UCC_iec_USD_kWh']):.4f}", f"{float(row['breakeven_elec_USD_kWh']):.3f}"])
    anchors.extend([str(len(good)), f"{float(base[0]['UCC_vc_USD_kWh']):.4f}"])
    table = json.loads((ROOT / "data/replay_inputs/phase3_benchmark_validation.json").read_text())["benchmarks"][-1]["table2_falling_film"]
    errors = [x["T_sup_pred_C"]-x["T_sup_exp_C"] for x in table["points"]]
    anchors.extend([f"{sum(map(abs,errors))/len(errors):.4f}",f"{(sum(x*x for x in errors)/len(errors))**.5:.4f}"])
    steady = [r for r in records("liu_replay.csv") if r["regime"]=="steady"]
    checks.append(("Replay agrees with archived temperatures", len(steady)==len(errors) and
                   all(abs(float(r["T_error_K"])-v)<1e-8 and r["converged"]=="True" and
                       r["guards"]=="False" and float(r["max_local"])<1e-8
                       for r,v in zip(steady, errors)), str(len(steady))))
    shared = records("service_crosscheck.csv")
    for field in ("COP_sys","eta_ex","CO2_avoided_kg_yr","UCC_shared"):
        values=[float(r[field])*(100 if field=="eta_ex" else 1) for r in shared]
        decimals=4 if field=="UCC_shared" else 2
        anchors.extend(f"{v:.{decimals}f}" for v in (min(values),max(values)))
    anchors.append(f"{float(next(r for r in shared if r['id']=='10')['UCC_shared']):.4f}")
    summary = json.loads((ROOT/'data/front_summary.json').read_text())
    anchors.extend(f"{v:.4f}" for v in summary["cost_range"])
    for method in ("nearest","chord"):
        anchors.append(f"{float(summary[method]['eps_dp']):.4f}")
    batches = [json.loads((ROOT/f'data/sobol_rejections_{seed}.json').read_text())
               for seed in (42,137,2026)]
    for batch in batches:
        anchors.extend([str(batch["failed_evaluations"]),str(batch["n_base"]*8)])
    anchors.append(str(sum(b["affected_rows"] for b in batches)))
    retried = json.loads((ROOT/'data/sobol_recovery.json').read_text())['records']
    expected = {(b['seed'],i,j):x for b in batches for i,j,*x in b['rejected']}
    seen = {(r['seed'],r['block'],r['row']):r['x'] for r in retried}
    with (ROOT/'data/sobol_numeric.csv').open() as stream:
        numeric = list(csv.DictReader(stream))
    high_re = sum(float(r['Re_in'])>2300 for r in numeric)
    keys = [(int(r['seed']),int(r['block']),int(r['row'])) for r in numeric]
    full = {(b['seed'],i,j) for b in batches for i in range(8) for j in range(b['n_base'])}
    checks.append(("Paired numerical recovery and inlet domain",
                   len(retried)==len(expected)==132 and seen==expected
                   and all(not r['errors'] for r in retried)
                   and len(keys)==len(full) and set(keys)==full
                   and all(int(row['retried'])==(k in seen) for k,row in zip(keys,numeric))
                   and high_re==4943, f"{len(retried)} retries, {high_re} above inlet limit"))
    anchors.extend(map(str,(len(retried),len(numeric),high_re)))
    spacing = json.loads((ROOT/"data/validation_run/spacing_points.json").read_text())
    anchors.extend([str(len(spacing)),str(sum(not v.get("reasons") for v in spacing))])
    checks.append(("Distinct screened search designs", summary["count"]==14 and summary["excluded"]==[16],
                   str(summary["count"])))
    translate = str.maketrans("۰۱۲۳۴۵۶۷۸۹٫","0123456789.")
    absent = [(i,a) for i,d in enumerate(docs) for a in anchors if
              not re.search(r"(?<![\d.])"+re.escape(a)+r"(?!\d)",d.translate(translate))]
    checks.append(("Replay, validation and price anchors", not absent, f"{len(anchors)} per document, missing={absent}"))
    checks.append(("Common duty and scenario direction", len(base)==3 and len(good)==486 and
                   all(float(r["Q_cool_W"]) >= float(r["Q_req_W"]) and
                       float(r["UCC_iec_USD_kWh"])>float(r["UCC_vc_USD_kWh"]) for r in good), str(len(good))))
    checks.append(("Steady measurements", len(errors)==17 and max(errors)<0, str(len(errors))))
    failed = [row["id"] for row in replay if row["id"]!="KKT" and row["excluded_by"]]
    checks.append(("Rejected archived candidates", failed==["16","17"], str(failed)))
    banned = ["37.68", "Virgin Gap", "BM5_OA", "BM5\\_OA", "Author Name", "author@institution", "telemetry"]
    hits = [term for term in banned if any(term in d for d in docs+[hl])]
    checks.append(("Withdrawn claims and placeholders", not hits, str(hits)))

    # Write Markdown audit report
    lines = [
        "# Bilingual Revision Consistency Audit Report",
        "",
        f"- **LaTeX Source:** `manuscript/main_en.tex`",
        f"- **Compiled PDF:** `manuscript/main_en.pdf` ({pdf_bytes:,} bytes)",
        f"- **English Markdown Mirror:** `manuscript/manuscript_en.md`",
        f"- **Persian Thesis Counterpart:** `manuscript/manuscript_fa.md`",
        f"- **Verified BibTeX:** `manuscript/references.bib` ({manifest['doi_verified_count']} DOI-verified + {manifest['no_doi_historical_count']} `[No DOI]`)",
        "",
        "| Check | Status | Details |",
        "| :--- | :---: | :--- |",
    ]
    all_pass = True
    for name, ok, detail in checks:
        all_pass = all_pass and ok
        status = "PASS" if ok else "FAIL"
        lines.append(f"| {name} | **{status}** | {detail} |")
        print(f"[{status}] {name} :: {detail}")

    lines.append("")
    lines.append(f"**Overall Phase 5 Gate:** {'**PASS (document consistency only)**' if all_pass else '**FAIL**'}")
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nWrote {REPORT_PATH}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
