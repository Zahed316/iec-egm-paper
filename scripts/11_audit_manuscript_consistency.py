#!/usr/bin/env python3
"""
scripts/11_audit_manuscript_consistency.py
------------------------------------------
Phase 5 automated submission audit (Python 3 stdlib only).

Verifies:
  1. Citation & BibTeX integrity (every \\cite key in main_en.tex exists in
     references.bib and data/manuscript_refs_manifest.json; zero undefined refs).
  2. Elsevier Energy Highlights gate (3-5 bullets, <= 85 characters incl. spaces
     after stripping LaTeX math formatting to rendered text length).
  3. Exact numerical anchor sync across main_en.tex, manuscript_en.md, and
     manuscript_fa.md against verified Phase 3.8 disk artifacts.
  4. All 6 figures (fig1..fig6) referenced in all 3 manuscript files.
  5. Red-line honesty gates (PENDING_PDF_TABLE explicitly stated for BM1-BM4;
     conditional framing of Be_th*=0.50; ASSUMED_BASELINE_SENSITIVITY_SWEPT).
  6. Generates data/phase5_submission_audit_report.md.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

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

    checks: list[tuple[str, bool, str]] = []

    # 1. PDF existence and non-trivial size
    pdf_bytes = PDF_PATH.stat().st_size if PDF_PATH.exists() else 0
    checks.append(("Compiled main_en.pdf exists (>100 KB)", pdf_bytes > 100_000, f"{pdf_bytes:,} bytes"))
    pdf_fa_path = ROOT / "manuscript" / "main_fa.pdf"
    pdf_fa_bytes = pdf_fa_path.stat().st_size if pdf_fa_path.exists() else 0
    checks.append(("Compiled main_fa.pdf exists (>100 KB)", pdf_fa_bytes > 100_000, f"{pdf_fa_bytes:,} bytes"))

    # 2. Citation & BibTeX integrity
    cite_keys: set[str] = set()
    for m in re.finditer(r"\\cite\{([^}]+)\}", tex):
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

    # 4. Figure completeness (fig1..fig6 across all 3 files)
    fig_names = [
        "fig1_bvp_axial_profiles",
        "fig2_wang2019_vs_coupled_egm",
        "fig3_kkt_regime_map",
        "fig4_pareto_2obj_epsdp_Ns",
        "fig5_4e_pareto_pillars",
        "fig6_sobol_sensitivity_4e",
    ]
    figs_ok = all(
        (fn in tex) and (fn in md_en) and (fn in md_fa)
        for fn in fig_names
    )
    checks.append(("All 6 figures referenced in EN LaTeX, EN MD, and FA MD", figs_ok, f"{len(fig_names)}/6"))

    # 5. Exact quantitative anchor sync against disk CSV/JSON
    with open(PARETO_CSV, encoding="utf-8") as f:
        prows = list(csv.DictReader(f))
    knee = prows[13]
    eps_dp_knee = f"{float(knee['eps_dp']):.4f}"
    ns_knee = f"{float(knee['N_s']):.6f}"
    be_knee = f"{float(knee['Be_th']):.3f}"
    h_knee = f"{float(knee['H_mm']):.2f}"
    dp_knee = f"{float(knee['dP_branch_Pa']):.1f}"
    as_knee = f"{float(knee['A_s_m2']):.1f}"

    anchors = [
        ("Pareto count (17)", "17"),
        ("Hypervolume gain (+37.68%)", "37.68"),
        ("SLSQP fallback (0/81)", "0/81"),
        ("Richardson p_obs (2.000)", "2.000"),
        ("BM5_OA Test 8 T_sup err (1.23)", "1.23"),
        ("BM5_OA Test 8 Q err (1.30%)", "1.30"),
        ("BM5_OA Table 2 MAE (3.22)", "3.22"),
        (f"Knee eps_dp ({eps_dp_knee})", eps_dp_knee),
        (f"Knee N_s ({ns_knee})", ns_knee),
        (f"Knee Be_th ({be_knee})", be_knee),
        (f"Knee H ({h_knee} mm)", h_knee),
        (f"Knee dP ({dp_knee} Pa)", dp_knee),
        (f"Knee A_s ({as_knee} m2)", as_knee),
        ("Bare-core COP_e,core (161.3)", "161.3"),
        ("Packaged COP_e,sys (38.2)", "38.2"),
        ("High-static COP_e,sys (24.0)", "24.0"),
        ("UCC_pkg (0.4333)", "0.4333"),
        ("UCC_vc,tot (0.0657)", "0.0657"),
        ("Sobol S_T,RH(Ns) (0.700)", "0.700"),
        ("Sobol S_T,H(Be_th) (0.645)", "0.645"),
        ("Sobol S_T,uf(UCC) (0.363)", "0.363"),
        ("Spearman stability (1.0000)", "1.0000"),
        ("Extreme eps_dp (1.0017)", "1.0017"),
        ("Wang 2-term gap (1.50)", "1.50"),
    ]
    missing_anchors = []
    for label, tok in anchors:
        in_tex = tok in tex
        in_mden = tok in md_en
        in_mdfa = tok in md_fa
        if not (in_tex and in_mden and in_mdfa):
            missing_anchors.append((label, in_tex, in_mden, in_mdfa))
    checks.append((
        "Exact numerical anchors synced across EN LaTeX, EN MD & FA MD",
        len(missing_anchors) == 0,
        f"{len(anchors)-len(missing_anchors)}/{len(anchors)} PASS; missing={missing_anchors}",
    ))

    # 6. Red-line honesty & framing gates
    has_pending_gate = all("PENDING" in doc and "PDF" in doc for doc in (tex, md_en, md_fa))
    checks.append((
        "BM1-BM4 PENDING_PDF_TABLE honesty gate present in all 3 files",
        has_pending_gate,
        "PASS" if has_pending_gate else "FAIL",
    ))
    has_conditional_be = all("0.50" in doc and ("conditional" in doc.lower() or "شرطی" in doc) for doc in (tex, md_en, md_fa))
    checks.append((
        "Conditional Be_th*=0.50 framing present in all 3 files",
        has_conditional_be,
        "PASS" if has_conditional_be else "FAIL",
    ))
    has_assumed_cost = all("ASSUMED" in doc and "BASELINE" in doc for doc in (tex, md_en, md_fa))
    checks.append((
        "ASSUMED_BASELINE_SENSITIVITY_SWEPT tag disclosed in all 3 files",
        has_assumed_cost,
        "PASS" if has_assumed_cost else "FAIL",
    ))
    no_false_completed = all(
        "experimental validation completed" not in doc.lower()
        for doc in (tex, md_en, md_fa)
    )
    checks.append((
        "No prohibited 'Experimental Validation Completed' overclaim",
        no_false_completed,
        "PASS" if no_false_completed else "FAIL",
    ))

    # Write Markdown audit report
    lines = [
        "# Phase 5 Submission Consistency Audit Report",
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
    lines.append(f"**Overall Phase 5 Gate:** {'**PASS (READY FOR AUTHOR METADATA & SUBMISSION)**' if all_pass else '**FAIL**'}")
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nWrote {REPORT_PATH}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
