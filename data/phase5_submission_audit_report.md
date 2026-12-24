# Bilingual Revision Consistency Audit Report

- **LaTeX Source:** `manuscript/main_en.tex`
- **Compiled PDF:** `manuscript/main_en.pdf` (284,432 bytes)
- **English Markdown Mirror:** `manuscript/manuscript_en.md`
- **Persian Thesis Counterpart:** `manuscript/manuscript_fa.md`
- **Verified BibTeX:** `manuscript/references.bib` (34 DOI-verified + 1 `[No DOI]`)

| Check | Status | Details |
| :--- | :---: | :--- |
| Compiled main_en.pdf exists (>100 KB) | **PASS** | 284,432 bytes |
| Compiled main_fa.pdf exists (>100 KB) | **PASS** | 280,960 bytes |
| Both PDFs match the recorded build and current source and figure hashes | **PASS** | Changed inputs or PDFs: [] |
| All \cite keys present in references.bib | **PASS** | 24 cited / 35 in bib; missing=[] |
| All \cite keys verified in manuscript_refs_manifest.json | **PASS** | 34 DOI-verified + 1 [No DOI] |
| Elsevier Energy Highlights (3-5 bullets, <= 85 chars) | **PASS** | count=5, rendered_lens=[74, 72, 74, 73, 75] |
| Qualified Sobol box in all four manuscripts | **PASS** | 64 corners and 1024 interior points |
| Production Sobol evidence and disclosure | **PASS** | 12288 runs, 0 invalid |
| Generated Sobol results match all four manuscript sources | **PASS** | Mismatched or duplicate blocks: [] |
| All 9 evidence figures in both languages and formats | **PASS** | [] |
| Replay agrees with archived temperatures | **PASS** | 17 |
| Paired numerical recovery and inlet domain | **PASS** | 132 retries, 4943 above inlet limit |
| Distinct screened search designs | **PASS** | 14 |
| Capacity review reproduces steady Liu replay | **PASS** | 17 steady cases |
| Airflow redesign meets unchanged load on three grids | **PASS** | 1519.25 W on 240 cells |
| Flat-plate comparison uses two printed endpoints | **PASS** | 12 comparisons |
| Capacity bias decomposition and humid dew-point sensitivity | **PASS** | 17 Liu tests and four climates |
| Lin paired temperatures and mesh comparison | **PASS** | two experiments, two mesh sizes |
| Shared-domain search and independent design replay | **PASS** | three finite-budget solutions and a separate cool-dry feasibility check |
| Saved design coordinates and inputs match verification | **PASS** | four climates and feasibility probe |
| Shared-domain table values and units by climate | **PASS** | mismatches=[] |
| Replay, validation and price anchors | **PASS** | 61 per document, missing=[] |
| Common duty and scenario direction | **PASS** | 486 |
| Steady measurements | **PASS** | 17 |
| Rejected archived candidates | **PASS** | ['16', '17'] |
| Withdrawn claims and placeholders | **PASS** | [] |

**Overall Phase 5 Gate:** **PASS (document consistency only)**
