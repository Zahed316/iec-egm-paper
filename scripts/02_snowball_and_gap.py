#!/usr/bin/env python3
"""Backward/forward citation snowballing and semantic gap mapping via OpenAlex API."""

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "https://api.openalex.org/works"
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
SEEDS_RAW_PATH = os.path.join(DATA_DIR, "seeds_raw.json")
SNOWBALL_JSON_PATH = os.path.join(DATA_DIR, "snowball_works.json")
GAP_MATRIX_PATH = os.path.join(DATA_DIR, "gap_matrix.md")

GOLDEN_SEEDS = [
    "W2911593512",  # 2019: M-Cycle counter-flow IEC + entropy analysis
    "W2621198325",  # 2017: Analytical estimation of pressure drop in IEC
    "W3122782176",  # 2021: Energy/exergy comparison across IEC configurations
    "W1989655181",  # 2014: M-Cycle cross-flow IEC performance
    "W3127925643",  # 2021: Recent advances review in IEC
]

SELECT_FIELDS = (
    "id,doi,title,display_name,publication_year,cited_by_count,"
    "abstract_inverted_index,referenced_works"
)

FORWARD_PER_PAGE = 50
BACKWARD_BATCH_SIZE = 50


def short_id(full_id: str | None) -> str:
    if not full_id:
        return ""
    return full_id.rstrip("/").rsplit("/", 1)[-1]


def api_get_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "iec-egm-paper-snowball/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error: {exc.reason}") from exc


def fetch_work_by_id(api_key: str, oa_id: str) -> dict:
    params = {"select": SELECT_FIELDS, "api_key": api_key}
    url = f"{BASE_URL}/{oa_id}?{urllib.parse.urlencode(params)}"
    return api_get_json(url)


def fetch_forward_citations(api_key: str, seed_id: str, per_page: int = FORWARD_PER_PAGE) -> list:
    params = {
        "filter": f"cites:{seed_id}",
        "sort": "cited_by_count:desc",
        "per-page": str(per_page),
        "select": SELECT_FIELDS,
        "api_key": api_key,
    }
    url = f"{BASE_URL}?{urllib.parse.urlencode(params)}"
    return api_get_json(url).get("results", [])


def fetch_works_batch(api_key: str, ids: list[str]) -> list:
    if not ids:
        return []
    params = {
        "filter": f"openalex:{'|'.join(ids)}",
        "per-page": str(len(ids)),
        "select": SELECT_FIELDS,
        "api_key": api_key,
    }
    url = f"{BASE_URL}?{urllib.parse.urlencode(params)}"
    return api_get_json(url).get("results", [])


def reconstruct_abstract(inverted_index: dict | None) -> str:
    if not inverted_index or not isinstance(inverted_index, dict):
        return ""
    pos_map = {}
    for word, positions in inverted_index.items():
        if not isinstance(positions, list):
            continue
        for pos in positions:
            pos_map[pos] = word
    if not pos_map:
        return ""
    return " ".join(pos_map[i] for i in sorted(pos_map.keys()))


def load_local_seed_cache() -> dict[str, dict]:
    cache = {}
    if not os.path.exists(SEEDS_RAW_PATH):
        return cache
    with open(SEEDS_RAW_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    for work in data.get("selected", []):
        wid = short_id(work.get("id"))
        if wid:
            cache[wid] = work
    for resp in data.get("responses", {}).values():
        for work in resp.get("results", []):
            wid = short_id(work.get("id"))
            if wid and wid not in cache:
                cache[wid] = work
    return cache


def has_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(p, text, flags=re.IGNORECASE) for p in patterns)


def classify_work(work: dict, source_labels: list[str]) -> dict:
    title = (work.get("title") or work.get("display_name") or "").strip()
    abstract = reconstruct_abstract(work.get("abstract_inverted_index"))
    text = f"{title} {abstract}".lower()

    is_iec = has_any(
        text,
        [
            r"\bindirect evaporative\b",
            r"\biec\b",
            r"\bdew[- ]point (?:evaporative )?cool",
            r"\bmaisotsenko\b",
            r"\bm[- ]cycle\b",
            r"\bevaporative cool(?:er|ing)\b",
            r"\bevaporative heat exchanger\b",
        ],
    )
    has_entropy = has_any(
        text,
        [
            r"\bentropy generation\b",
            r"\bentropy analysis\b",
            r"\begm\b",
            r"\bbejan\b",
            r"\birreversib",
            r"\bentropy\b",
        ],
    )
    has_exergy = has_any(text, [r"\bexerg(?:y|etic|oeconomic)\b"])
    has_pressure_drop = has_any(
        text,
        [
            r"\bpressure drop\b",
            r"\bfriction(?:al| factor)?\b",
            r"\bfan power\b",
            r"\bpumping power\b",
            r"\bhydraulic\b",
            r"\bthermo-hydraulic\b",
            r"\bdelta\s*p\b",
        ],
    )
    has_mass_term = has_any(
        text,
        [
            r"\bconcentration\b",
            r"\bchemical potential\b",
            r"\bhumidity gradient\b",
            r"\bdiffusion\b",
            r"\bdiffusive\b",
            r"\bmass transfer\b",
        ],
    )
    has_analytical = has_any(
        text,
        [
            r"\banalytical\b",
            r"\bsemi-analytical\b",
            r"\bclosed-form\b",
            r"\bdifferential equation\b",
            r"\bdimensionless\b",
            r"\beffectiveness[- ]ntu\b",
            r"\be-ntu\b",
            r"\bε-ntu\b",
            r"\bmodell?ing\b",
        ],
    )
    has_opt = has_any(
        text,
        [
            r"\bkkt\b",
            r"\bkarush\b",
            r"\bpareto\b",
            r"\bmulti-objective\b",
            r"\bmultiobjective\b",
            r"\boptimi[sz](?:ation|e|ing|ed)\b",
            r"\boptimal\b",
        ],
    )

    flows = []
    if has_any(text, [r"\bcounter[- ]?flow\b"]):
        flows.append("counter-flow")
    if has_any(text, [r"\bcross[- ]?flow\b"]):
        flows.append("cross-flow")
    if has_any(text, [r"\bregenerative\b", r"\bm[- ]cycle\b", r"\bmaisotsenko\b", r"\bdew[- ]?point\b"]):
        flows.append("regenerative/M-cycle")

    tags = []
    if has_entropy:
        tags.append("EGM/Entropy")
    if has_exergy:
        tags.append("Exergy")
    if has_pressure_drop:
        tags.append("dP/Friction")
    if has_mass_term:
        tags.append("Mass/Conc")
    if has_analytical:
        tags.append("Analytical")
    if has_opt:
        tags.append("Opt/Pareto")

    score = 0
    if "seed" in source_labels:
        score += 4
    if is_iec:
        score += 3
    if has_entropy:
        score += 4
    if has_pressure_drop:
        score += 3
    if has_mass_term:
        score += 2
    if has_analytical:
        score += 2
    if has_opt:
        score += 2
    if has_exergy:
        score += 1

    return {
        "id": short_id(work.get("id")),
        "doi": work.get("doi") or "",
        "title": title,
        "year": work.get("publication_year") or "",
        "citations": work.get("cited_by_count") or 0,
        "has_abstract": bool(abstract),
        "abstract_len": len(abstract),
        "sources": sorted(set(source_labels)),
        "is_iec": is_iec,
        "flags": {
            "entropy": has_entropy,
            "exergy": has_exergy,
            "pressure_drop": has_pressure_drop,
            "mass_term": has_mass_term,
            "analytical": has_analytical,
            "optimization": has_opt,
        },
        "flows": flows,
        "tags": tags,
        "score": score,
    }


def escape_md(val: object) -> str:
    return str(val or "").replace("|", "\\|").replace("\n", " ").replace("\r", " ").strip()


def build_gap_report(summary: dict, records: list[dict]) -> str:
    iec_records = [r for r in records if r["is_iec"] or "seed" in r["sources"]]

    lines = [
        "# گزارش زنجیره‌سازی استنادی و نگاشت شکاف پژوهشی (`iec-egm-paper`)",
        "",
        "## ۱. آمار کلی",
        f"- تعداد بذرهای طلایی: **{summary['golden_seeds']}**",
        f"- کل شناسه‌های یکتای پس‌رو (`referenced_works`): **{summary['backward_unique_ids']}**",
        f"- کل رکوردهای پیش‌رو (واکشی‌شده، حداکثر {FORWARD_PER_PAGE} به ازای هر بذر): **{summary['forward_fetched']}**",
        f"- کل مقالات یکتا پس از ادغام و یکتاسازی: **{summary['total_unique']}**",
        f"- مقالات دارای متن چکیده (`abstract_inverted_index`): **{summary['with_abstract']}**",
        f"- زیرمجموعه مرتبط با دامنه IEC/M-Cycle: **{len(iec_records)}**",
        "",
        "## ۲. ماتریس پوشش ابعاد کلیدی روی زیرمجموعه IEC/M-Cycle",
        "| آرایش جریان | کل مقالات | EGM/Entropy | Exergy | dP/Friction | Mass/Conc | Analytical | Opt/Pareto | ترکیب کامل (EGM + dP + Analytical + Opt) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]

    flow_groups = [
        ("counter-flow", lambda r: "counter-flow" in r["flows"]),
        ("cross-flow", lambda r: "cross-flow" in r["flows"]),
        ("regenerative/M-cycle", lambda r: "regenerative/M-cycle" in r["flows"]),
        ("All IEC (incl. unspecified)", lambda r: True),
    ]

    for label, pred in flow_groups:
        subset = [r for r in iec_records if pred(r)]
        n = len(subset)
        ent = sum(1 for r in subset if r["flags"]["entropy"])
        exg = sum(1 for r in subset if r["flags"]["exergy"])
        dp = sum(1 for r in subset if r["flags"]["pressure_drop"])
        mass = sum(1 for r in subset if r["flags"]["mass_term"])
        ana = sum(1 for r in subset if r["flags"]["analytical"])
        opt = sum(1 for r in subset if r["flags"]["optimization"])
        combo = sum(
            1
            for r in subset
            if r["flags"]["entropy"]
            and r["flags"]["pressure_drop"]
            and r["flags"]["analytical"]
            and r["flags"]["optimization"]
        )
        lines.append(
            f"| {label} | {n} | {ent} | {exg} | {dp} | {mass} | {ana} | {opt} | **{combo}** |"
        )

    lines.extend([
        "",
        "## ۳. آزمون شکاف سه‌گانه (تولید آنتروپی + افت فشار + انتقال جرم/غلظت)",
    ])

    egm_only = sum(1 for r in iec_records if r["flags"]["entropy"])
    egm_dp = sum(1 for r in iec_records if r["flags"]["entropy"] and r["flags"]["pressure_drop"])
    egm_mass = sum(1 for r in iec_records if r["flags"]["entropy"] and r["flags"]["mass_term"])
    egm_dp_mass = sum(
        1
        for r in iec_records
        if r["flags"]["entropy"] and r["flags"]["pressure_drop"] and r["flags"]["mass_term"]
    )
    egm_dp_mass_opt = sum(
        1
        for r in iec_records
        if r["flags"]["entropy"]
        and r["flags"]["pressure_drop"]
        and r["flags"]["mass_term"]
        and r["flags"]["optimization"]
    )
    lines.extend([
        f"- مقالات IEC دارای کلیدواژه Entropy/EGM/Bejan: **{egm_only}**",
        f"- هم‌زمان Entropy + Pressure Drop/Friction: **{egm_dp}**",
        f"- هم‌زمان Entropy + Mass Transfer/Concentration: **{egm_mass}**",
        f"- هم‌زمان هر سه مؤلفه (Entropy + dP + Mass/Conc): **{egm_dp_mass}**",
        f"- هم‌زمان هر سه مؤلفه + Optimization/Pareto/KKT: **{egm_dp_mass_opt}**",
        "",
        "> **یادداشت مهم:** این تحلیل بر پایه عنوان و چکیده‌های موجود در OpenAlex انجام شده است. مقالاتی که چکیده ندارند (`has_abstract = false`) فقط بر اساس عنوان برچسب خورده‌اند.",
        "",
        "## ۴. ۲۵ مقاله برتر بر اساس امتیاز ارتباط با هسته پژوهش",
        "| # | Score | Src | Year | Cit | ID | Flow | Tags | Title | DOI |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ])

    for i, r in enumerate(iec_records[:25], start=1):
        src = ",".join(s[0].upper() for s in r["sources"])  # S=seed, F=forward, B=backward
        flow_str = ", ".join(r["flows"]) if r["flows"] else "-"
        tag_str = ", ".join(r["tags"]) if r["tags"] else "-"
        lines.append(
            f"| {i} | {r['score']} | {src} | {escape_md(r['year'])} | {r['citations']} | "
            f"{r['id']} | {escape_md(flow_str)} | {escape_md(tag_str)} | "
            f"{escape_md(r['title'])} | {escape_md(r['doi'])} |"
        )

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    api_key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if not api_key:
        print(
            "ERROR: Environment variable OPENALEX_API_KEY is missing or empty.",
            file=sys.stderr,
        )
        return 1

    os.makedirs(DATA_DIR, exist_ok=True)
    seed_cache = load_local_seed_cache()

    works_by_id: dict[str, dict] = {}
    sources_by_id: dict[str, list[str]] = {}
    backward_ids: set[str] = set()
    forward_fetched = 0

    for sid in GOLDEN_SEEDS:
        seed_work = seed_cache.get(sid)
        if not seed_work or "referenced_works" not in seed_work:
            seed_work = fetch_work_by_id(api_key, sid)
        works_by_id[sid] = seed_work
        sources_by_id.setdefault(sid, []).append("seed")

        for ref in seed_work.get("referenced_works", []) or []:
            rid = short_id(ref)
            if rid and rid.startswith("W"):
                backward_ids.add(rid)

        fwd_works = fetch_forward_citations(api_key, sid, per_page=FORWARD_PER_PAGE)
        forward_fetched += len(fwd_works)
        for w in fwd_works:
            wid = short_id(w.get("id"))
            if not wid:
                continue
            if wid not in works_by_id:
                works_by_id[wid] = w
            sources_by_id.setdefault(wid, []).append("forward")

    # Fetch missing backward-referenced works in batches of 50
    missing_backward = sorted(rid for rid in backward_ids if rid not in works_by_id)
    for i in range(0, len(missing_backward), BACKWARD_BATCH_SIZE):
        batch = missing_backward[i : i + BACKWARD_BATCH_SIZE]
        fetched = fetch_works_batch(api_key, batch)
        for w in fetched:
            wid = short_id(w.get("id"))
            if not wid:
                continue
            if wid not in works_by_id:
                works_by_id[wid] = w
            sources_by_id.setdefault(wid, []).append("backward")

    # Also tag backward source for any already-present works
    for rid in backward_ids:
        if rid in works_by_id:
            sources_by_id.setdefault(rid, []).append("backward")

    records = [
        classify_work(work, sources_by_id.get(wid, []))
        for wid, work in works_by_id.items()
    ]
    records.sort(key=lambda r: (r["score"], r["citations"]), reverse=True)

    summary = {
        "golden_seeds": len(GOLDEN_SEEDS),
        "golden_seed_ids": GOLDEN_SEEDS,
        "backward_unique_ids": len(backward_ids),
        "forward_fetched": forward_fetched,
        "total_unique": len(records),
        "with_abstract": sum(1 for r in records if r["has_abstract"]),
        "iec_domain_count": sum(1 for r in records if r["is_iec"] or "seed" in r["sources"]),
    }

    with open(SNOWBALL_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "records": records}, f, ensure_ascii=False, indent=2)

    report_md = build_gap_report(summary, records)
    with open(GAP_MATRIX_PATH, "w", encoding="utf-8") as f:
        f.write(report_md)

    print(report_md, end="")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
