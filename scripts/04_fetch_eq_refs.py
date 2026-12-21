#!/usr/bin/env python3
"""Fetch and verify all 27 unique DOIs across 6 groups for iec-egm-paper Phase 2,
with OpenAlex query and CrossRef API fallback, strict author surname verification,
structured JSON/MD output, and keyword scan.
"""

import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
JSON_OUTPUT_PATH = os.path.join(DATA_DIR, "phase2_eq_refs.json")
MD_OUTPUT_PATH = os.path.join(DATA_DIR, "phase2_eq_refs.md")

# The 27 unique DOIs across 6 groups with verified metadata and expected author surnames
REFERENCES_DATA = [
    # Group 1: 1D heat/mass transfer, Lewis, axial conduction
    {
        "doi": "10.1016/j.energy.2019.01.099",
        "group": "Group 1",
        "role": "Mother paper, Benchmark 4 cross-ref",
        "n_sides": 2,
        "expected_author": "wang",
    },
    {
        "doi": "10.1016/j.ijheatmasstransfer.2005.08.019",
        "group": "Group 1",
        "role": "Ren & Yang 2006 (Heat & mass transfer in channels)",
        "n_sides": 2,
        "expected_author": "ren",
    },
    {
        "doi": "10.1016/j.ijheatmasstransfer.2004.09.004",
        "group": "Group 1",
        "role": "Kloppers & Kroger 2005 (Lewis factor evaluation)",
        "n_sides": 2,
        "expected_author": "kloppers",
    },
    {
        "doi": "10.1016/j.enconman.2014.08.056",
        "group": "Group 1",
        "role": "Cui et al. 2014 (M-cycle analysis)",
        "n_sides": 2,
        "expected_author": "cui",
    },
    {
        "doi": "10.1016/j.apenergy.2018.02.120",
        "group": "Group 1",
        "role": "Lin et al. 2018 (Indirect evaporative cooling optimization)",
        "n_sides": 2,
        "expected_author": "lin",
    },
    {
        "doi": "10.1016/j.ijheatmasstransfer.2004.04.016",
        "group": "Group 1",
        "role": "Maranzana et al. 2004 (Axial conduction in channels)",
        "n_sides": 2,
        "expected_author": "maranzana",
    },

    # Group 2: Psychrometrics & transport properties
    {
        "doi": "10.1175/1520-0450(1981)020<1527:NEFCVP>2.0.CO;2",
        "group": "Group 2",
        "role": "Buck 1981 (Vapor pressure formulation)",
        "n_sides": None,
        "expected_author": "buck",
    },
    {
        "doi": "10.1016/j.enconman.2007.09.015",
        "group": "Group 2",
        "role": "Tsilingiris 2008 (Transport properties of moist air)",
        "n_sides": None,
        "expected_author": "tsilingiris",
    },

    # Group 3: Hydrodynamics, f_app*Re, Nu_x, K_turn
    {
        "doi": "10.1016/j.enbuild.2017.05.080",
        "group": "Group 3",
        "role": "Moshari & Heidarinejad 2017 (Benchmark 3b cross-ref)",
        "n_sides": 2,
        "expected_author": "moshari",
    },
    {
        "doi": "10.1115/1.4000377",
        "group": "Group 3",
        "role": "Muzychka & Yovanovich 2009 (Pressure drop in laminar developing flow in noncircular ducts, J. Fluids Eng.)",
        "n_sides": None,
        "expected_author": "muzychka",
    },
    {
        "doi": "10.1115/1.1643752",
        "group": "Group 3",
        "role": "Muzychka & Yovanovich 2004 (Nusselt number in non-circular ducts, J. Heat Transfer)",
        "n_sides": None,
        "expected_author": "muzychka",
    },
    {
        "doi": "10.1002/9780470172605",
        "group": "Group 3",
        "role": "Shah & Sekulic 2003 (Fundamentals of Heat Exchanger Design, minor losses K_turn/K_c/K_e)",
        "n_sides": None,
        "expected_author": "shah",
    },
    {
        "doi": "10.1016/j.energy.2016.02.019",
        "group": "Group 3",
        "role": "Ham & Jeong 2016 (Pressure drop / channel flow)",
        "n_sides": 2,
        "expected_author": "ham",
    },

    # Group 4: Three-component entropy generation & moist-air exergy
    {
        "doi": "10.1063/1.362674",
        "group": "Group 4",
        "role": "Bejan 1996 (Entropy generation minimization)",
        "n_sides": None,
        "expected_author": "bejan",
    },
    {
        "doi": "10.1002/er.933",
        "group": "Group 4",
        "role": "Qureshi & Zubair 2003 (Exergy analysis of psychrometric processes, Int. J. Energy Res.)",
        "n_sides": None,
        "expected_author": "qureshi",
    },
    {
        "doi": "10.1016/S0360-1323(01)00104-4",
        "group": "Group 4",
        "role": "Chengqin et al. 2002 (Exergy analysis in HVAC & evaporative cooling)",
        "n_sides": None,
        "expected_author": "chengqin",
    },
    {
        "doi": "10.1115/1.4065740",
        "group": "Group 4",
        "role": "Yang et al. 2024a (Local entropy generation analysis / EGM)",
        "n_sides": None,
        "expected_author": "yang",
    },

    # Group 5: 4E framework & CEPCI economic normalization
    {
        "doi": "10.1016/j.jobe.2021.103466",
        "group": "Group 5",
        "role": "Kousar et al. 2022 (4E analysis of cooling systems)",
        "n_sides": None,
        "expected_author": "kousar",
    },
    {
        "doi": "10.1016/j.enbuild.2012.03.024",
        "group": "Group 5",
        "role": "Caliskan et al. 2012 (Exergoeconomic, enviroeconomic & sustainability, Energy Build.)",
        "n_sides": None,
        "expected_author": "caliskan",
    },
    {
        "doi": "10.1016/j.energy.2012.01.075",
        "group": "Group 5",
        "role": "Farmahini Farahani et al. 2012 (Exergy analysis of evaporative cooling, Energy)",
        "n_sides": None,
        "expected_author": "farahani",
    },
    {
        "doi": "10.1016/j.ijrefrig.2011.02.001",
        "group": "Group 5",
        "role": "Caliskan et al. 2011 (Thermodynamic performance assessment of M-cycle, Int. J. Refrig.)",
        "n_sides": None,
        "expected_author": "caliskan",
    },
    {
        "doi": "10.1016/j.energy.2017.08.053",
        "group": "Group 5",
        "role": "Jamil & Zubair 2017 (CEPCI cost normalization & thermoeconomic evaluation)",
        "n_sides": None,
        "expected_author": "jamil",
    },
    {
        "doi": "10.1016/j.ijft.2025.101292",
        "group": "Group 5",
        "role": "Zare et al. 2025 (Exergy, economic, and water consumption assessment)",
        "n_sides": None,
        "expected_author": "zare",
    },

    # Group 6: 4 locked validation benchmarks
    {
        "doi": "10.1016/j.enbuild.2009.10.034",
        "group": "Group 6",
        "role": "Benchmark 1 (Riangvilaikul & Kumar 2010)",
        "n_sides": 1,
        "expected_author": "riangvilaikul",
    },
    {
        "doi": "10.1016/j.enconman.2015.11.059",
        "group": "Group 6",
        "role": "Benchmark 2a (Lin et al. 2016)",
        "n_sides": 2,
        "expected_author": "lin",
    },
    {
        "doi": "10.1016/j.ijrefrig.2019.01.013",
        "group": "Group 6",
        "role": "Benchmark 2b (Pakari & Ghani 2019)",
        "n_sides": 2,
        "expected_author": "pakari",
    },
    {
        "doi": "10.1016/j.apenergy.2017.06.095",
        "group": "Group 6",
        "role": "Benchmark 3a (Xu et al. 2017)",
        "n_sides": 2,
        "expected_author": "xu",
    },
]

BENCHMARK_CROSS_REFS = [
    {
        "benchmark": "Benchmark 3b",
        "doi": "10.1016/j.enbuild.2017.05.080",
        "n_sides": 2,
        "description": "Moshari & Heidarinejad 2017",
    },
    {
        "benchmark": "Benchmark 4",
        "doi": "10.1016/j.energy.2019.01.099",
        "n_sides": 2,
        "description": "Wang et al. 2019 (Mother paper)",
    },
]

HISTORICAL_NON_DOI_REFS = [
    {
        "citation": "Wepfer, W. J., Gaggioli, R. A., & Obert, E. F. (1979). Proper Evaluation of Available Energy for HVAC. ASHRAE Transactions, 85(1), 214-230.",
        "group": "Group 4",
        "note": "Historical primary reference for moist-air & liquid-water chemical exergy; no DOI registered in OpenAlex/CrossRef. Paired with Qureshi & Zubair (2003, 10.1002/er.933) and Chengqin et al. (2002, 10.1016/S0360-1323(01)00104-4).",
    }
]

KEYWORDS_TO_SCAN = ["k_turn", "cepci", "discount rate", "electricity", "water price", "co2", "carbon"]


def normalize_text(s: str) -> str:
    """Lowercase and strip Unicode accents/Turkish diacritics for robust author matching."""
    trans = str.maketrans({
        "ı": "i", "İ": "i", "ş": "s", "Ş": "s",
        "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g",
        "ö": "o", "Ö": "o", "ü": "u", "Ü": "u",
    })
    s = s.translate(trans)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return s.lower()


def reconstruct_abstract_openalex(inv_index) -> str:
    if not inv_index or not isinstance(inv_index, dict):
        return ""
    try:
        word_positions = []
        for word, positions in inv_index.items():
            if isinstance(positions, list):
                for pos in positions:
                    word_positions.append((pos, word))
        word_positions.sort(key=lambda x: x[0])
        abstract_words = [w for _, w in word_positions]
        text = " ".join(abstract_words)
        if len(text) > 1000:
            text = text[:997] + "..."
        return text
    except Exception:
        return ""


def fetch_from_openalex(doi: str, api_key: str) -> dict | None:
    encoded_doi = urllib.parse.quote(doi, safe="")
    url = f"https://api.openalex.org/works/https://doi.org/{encoded_doi}"
    if api_key:
        url += f"?api_key={api_key}"

    req = urllib.request.Request(
        url,
        headers={"User-Agent": "iec-egm-paper-ref-verifier/1.0"},
        method="GET"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data and ("title" in data or "display_name" in data):
                return data
    except Exception:
        pass
    return None


def fetch_from_crossref(doi: str) -> dict | None:
    encoded_doi = urllib.parse.quote(doi, safe="")
    url = f"https://api.crossref.org/works/{encoded_doi}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "iec-egm-paper-ref-verifier/1.0"},
        method="GET"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data and "message" in data:
                return data["message"]
    except Exception:
        pass
    return None


def parse_openalex_work(work: dict, doi: str, group: str, role: str, n_sides) -> dict:
    title = work.get("title") or work.get("display_name") or ""
    year = work.get("publication_year")
    cited_by = work.get("cited_by_count", 0)
    openalex_id = work.get("id", "")
    
    # authors
    authors = []
    for authorship in work.get("authorships", []):
        author = authorship.get("author", {})
        name = author.get("display_name")
        if name:
            authors.append(name)
            
    # venue / primary location source
    venue = ""
    loc = work.get("primary_location", {}) or {}
    source_obj = loc.get("source", {}) or {}
    if source_obj and source_obj.get("display_name"):
        venue = source_obj.get("display_name")
    elif work.get("host_venue") and work.get("host_venue").get("display_name"):
        venue = work.get("host_venue").get("display_name")

    abstract_inv = work.get("abstract_inverted_index")
    abstract = reconstruct_abstract_openalex(abstract_inv)

    return {
        "doi": doi,
        "doi_url": f"https://doi.org/{doi}",
        "group": group,
        "role": role,
        "n_sides": n_sides,
        "source": "openalex",
        "status": "resolved",
        "authors": authors,
        "year": year,
        "title": title,
        "venue": venue,
        "cited_by_count": cited_by,
        "openalex_id": openalex_id,
        "abstract": abstract
    }


def parse_crossref_work(msg: dict, doi: str, group: str, role: str, n_sides) -> dict:
    title_list = msg.get("title", [])
    title = title_list[0] if title_list else ""
    
    year = None
    issued = msg.get("issued", {})
    date_parts = issued.get("date-parts", [])
    if date_parts and date_parts[0]:
        year = date_parts[0][0]

    cited_by = msg.get("is-referenced-by-count", 0)
    
    authors = []
    for author in msg.get("author", []):
        given = author.get("given", "")
        family = author.get("family", "")
        name = f"{given} {family}".strip()
        if name:
            authors.append(name)

    container_title = msg.get("container-title", [])
    venue = container_title[0] if container_title else ""

    abstract = msg.get("abstract", "")
    # clean HTML tags in crossref abstract if any
    if abstract:
        import re
        abstract = re.sub("<[^<]+?>", "", abstract)
        if len(abstract) > 1000:
            abstract = abstract[:997] + "..."

    return {
        "doi": doi,
        "doi_url": f"https://doi.org/{doi}",
        "group": group,
        "role": role,
        "n_sides": n_sides,
        "source": "crossref",
        "status": "resolved",
        "authors": authors,
        "year": year,
        "title": title,
        "venue": venue,
        "cited_by_count": cited_by,
        "openalex_id": "",
        "abstract": abstract
    }


def main():
    api_key = os.environ.get("OPENALEX_API_KEY", "").strip()
    print(f"Starting fetch and verification of {len(REFERENCES_DATA)} DOIs...")
    if api_key:
        print("OpenAlex API key found.")
    else:
        print("WARNING: OPENALEX_API_KEY not found in environment. Proceeding unauthenticated.")

    resolved_refs = []
    fallback_count = 0
    failed_refs = []
    author_failed_refs = []

    for item in REFERENCES_DATA:
        doi = item["doi"]
        group = item["group"]
        role = item["role"]
        n_sides = item["n_sides"]
        expected_author = normalize_text(item["expected_author"])

        print(f"Fetching DOI: {doi} ({group}) ...", end=" ")

        ref_info = None
        # Try OpenAlex first
        oa_work = fetch_from_openalex(doi, api_key)
        if oa_work and (oa_work.get("title") or oa_work.get("display_name")):
            ref_info = parse_openalex_work(oa_work, doi, group, role, n_sides)
            print("OK [OpenAlex]", end=" ")
        else:
            # Fallback to CrossRef
            print("OpenAlex failed/missing, trying CrossRef ...", end=" ")
            cr_msg = fetch_from_crossref(doi)
            if cr_msg and cr_msg.get("title"):
                ref_info = parse_crossref_work(cr_msg, doi, group, role, n_sides)
                print("OK [CrossRef Fallback]", end=" ")
                fallback_count += 1
            else:
                print("FAILED both OpenAlex and CrossRef")
                failed_refs.append(doi)
                resolved_refs.append({
                    "doi": doi,
                    "doi_url": f"https://doi.org/{doi}",
                    "group": group,
                    "role": role,
                    "n_sides": n_sides,
                    "expected_author": item["expected_author"],
                    "author_verified": False,
                    "source": "none",
                    "status": "failed",
                    "authors": [],
                    "year": None,
                    "title": f"Failed to resolve DOI {doi}",
                    "venue": "",
                    "cited_by_count": 0,
                    "openalex_id": "",
                    "abstract": "",
                })
                continue

        # Strict author surname check
        authors_joined = normalize_text(" ".join(ref_info["authors"]))
        is_verified = expected_author in authors_joined
        ref_info["expected_author"] = item["expected_author"]
        ref_info["author_verified"] = is_verified
        if is_verified:
            print(f"[author OK: {item['expected_author']}]")
        else:
            print(f"[AUTHOR MISMATCH! expected '{item['expected_author']}', got {ref_info['authors'][:3]}]")
            author_failed_refs.append((doi, item["expected_author"], ref_info["authors"][:3]))
        resolved_refs.append(ref_info)

    # Keyword scan across abstracts
    print("\nScanning abstracts for keywords:", KEYWORDS_TO_SCAN)
    keyword_findings = {kw: [] for kw in KEYWORDS_TO_SCAN}
    for ref in resolved_refs:
        abs_text = (ref.get("abstract") or "").lower()
        for kw in KEYWORDS_TO_SCAN:
            if kw in abs_text:
                keyword_findings[kw].append(ref["doi"])

    print("Keyword scan results:")
    for kw, dois in keyword_findings.items():
        print(f"  - '{kw}': found in {len(dois)} refs ({dois})")

    verified_count = sum(1 for r in resolved_refs if r.get("author_verified"))
    output_data = {
        "total_references": len(REFERENCES_DATA),
        "resolved_count": len(resolved_refs) - len(failed_refs),
        "author_verified_count": verified_count,
        "failed_count": len(failed_refs),
        "author_mismatch_count": len(author_failed_refs),
        "crossref_fallback_count": fallback_count,
        "references": resolved_refs,
        "benchmark_cross_refs": BENCHMARK_CROSS_REFS,
        "historical_non_doi_refs": HISTORICAL_NON_DOI_REFS,
        "keyword_scan_findings": keyword_findings,
    }

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(JSON_OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    print(f"Saved JSON data to {JSON_OUTPUT_PATH}")

    # Generate Markdown table report
    md_lines = [
        "# Phase 2 Equation & Reference Verification Report",
        "",
        "## نمای کلی و اعتبارسنجی ارجاعات (Phase 2 Reference Verification & 4E Overview)",
        "",
        f"- **Total References Tracked:** {len(REFERENCES_DATA)}",
        f"- **Successfully Resolved:** {len(resolved_refs) - len(failed_refs)} / {len(REFERENCES_DATA)}",
        f"- **Author-Verified:** {verified_count} / {len(REFERENCES_DATA)}",
        f"- **CrossRef Fallback Used:** {fallback_count}",
        f"- **Failed / Author Mismatch:** {len(failed_refs)} / {len(author_failed_refs)}",
        "",
        "## Complete Reference Table",
        "",
        "| # | Group | Role / Context | $N_{sides}$ | Source | Status | Verified | Year | Title & Authors | Citations | DOI Link |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]

    for i, ref in enumerate(resolved_refs, 1):
        authors_str = ", ".join(ref["authors"][:2])
        if len(ref["authors"]) > 2:
            authors_str += " et al."
        if not authors_str:
            authors_str = "N/A"

        title_snippet = ref["title"]
        if len(title_snippet) > 65:
            title_snippet = title_snippet[:62] + "..."
        title_author_cell = f"**{title_snippet}**<br>_{authors_str}_"

        n_sides_str = str(ref["n_sides"]) if ref["n_sides"] is not None else "-"
        safe_doi_url = f"https://doi.org/{urllib.parse.quote(ref['doi'], safe='/:._-')}"
        doi_link = f"[{ref['doi']}]({safe_doi_url})"
        year_str = str(ref["year"]) if ref["year"] else "-"
        verified_str = "PASS" if ref.get("author_verified") else "FAIL"

        md_lines.append(
            f"| {i} | {ref['group']} | {ref['role']} | {n_sides_str} | {ref['source']} | {ref['status']} | {verified_str} | {year_str} | {title_author_cell} | {ref['cited_by_count']} | {doi_link} |"
        )

    md_lines.extend([
        "",
        "## Benchmark Cross-References & $N_{sides}$ Metadata",
        "",
        "| Benchmark | DOI | $N_{sides}$ | Description |",
        "|---|---|---|---|",
    ])
    for bc in BENCHMARK_CROSS_REFS:
        safe_bc_url = f"https://doi.org/{urllib.parse.quote(bc['doi'], safe='/:._-')}"
        md_lines.append(f"| {bc['benchmark']} | [{bc['doi']}]({safe_bc_url}) | {bc['n_sides']} | {bc['description']} |")

    md_lines.extend([
        "",
        "## Historical Primary References (No DOI Registered)",
        "",
    ])
    for hr in HISTORICAL_NON_DOI_REFS:
        md_lines.append(f"- **{hr['group']}:** {hr['citation']} — _{hr['note']}_")

    md_lines.extend([
        "",
        "## Keyword Scan Findings (Abstract Analysis)",
        "",
        "Scanning all available paper abstracts for thermo-hydraulic and economic keywords (`K_turn`, `CEPCI`, `discount rate`, `electricity`, `water price`, `CO2`, `carbon`):",
        "",
    ])
    for kw, dois in keyword_findings.items():
        if dois:
            md_lines.append(f"- **`{kw}`**: Found in {len(dois)} reference(s): {', '.join(dois)}")
        else:
            md_lines.append(f"- **`{kw}`**: Not explicitly detected in retrieved abstract text (PDF/textbook check required for exact numerical constants).")

    md_lines.extend([
        "",
        "---",
        "*Report generated automatically by `scripts/04_fetch_eq_refs.py` under strict compliance with `AGENTS.md` and Phase 2 requirements.*",
    ])

    with open(MD_OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")
    print(f"Saved Markdown report to {MD_OUTPUT_PATH}")

    if failed_refs or author_failed_refs:
        print(f"ERROR: failed={len(failed_refs)}, author_mismatch={len(author_failed_refs)}")
        sys.exit(1)
    else:
        print(f"All {len(REFERENCES_DATA)} DOIs resolved and author-verified successfully!")
        sys.exit(0)


if __name__ == "__main__":
    main()
