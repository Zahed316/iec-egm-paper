#!/usr/bin/env python3
"""Screen bibliographic metadata for related work and similar titles."""

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

OPENALEX_WORKS_URL = "https://api.openalex.org/works"
CROSSREF_WORKS_URL = "https://api.crossref.org/works"

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
NOVELTY_JSON_PATH = os.path.join(DATA_DIR, "novelty_check.json")
NOVELTY_MD_PATH = os.path.join(DATA_DIR, "novelty_report.md")

LOCKED_TITLE_EN = (
    "Coupled Thermal, Diffusive, and Frictional Entropy Generation Minimization "
    "in Counter-Flow Regenerative M-Cycle Dew-Point Evaporative Coolers: "
    "Analytical KKT Conditions and Multi-Objective 4E Assessment"
)
LOCKED_TITLE_FA = (
    "کمینه‌سازی تولید آنتروپی جفت‌شده حرارتی، نفوذی و اصطکاکی در خنک‌کننده‌های تبخیری "
    "نقطه شبنم چرخه مایسوتسنکو جریان مخالف: استخراج تحلیلی شرایط بهینگی KKT و ارزیابی چندهدفه 4E"
)

CANDIDATE_TITLES = [
    {
        "id": "C1_LOCKED",
        "status": "LOCKED",
        "title_en": LOCKED_TITLE_EN,
        "title_fa": LOCKED_TITLE_FA,
    },
    {
        "id": "C2_ALT",
        "status": "ALTERNATIVE",
        "title_en": (
            "Three-Component Thermo-Hydraulic Entropy Generation Minimization and "
            "KKT-Pareto Optimization of Counter-Flow Maisotsenko-Cycle Indirect "
            "Evaporative Coolers with 4E Assessment"
        ),
        "title_fa": (
            "کمینه‌سازی سه‌مولفه‌ای تولید آنتروپی ترموهیدرولیکی و بهینه‌سازی KKT-پارتو "
            "در مبدل‌های تبخیری غیرمستقیم چرخه مایسوتسنکو جریان مخالف همراه با ارزیابی 4E"
        ),
    },
    {
        "id": "C3_ALT",
        "status": "ALTERNATIVE",
        "title_en": (
            "Analytical KKT Optimality and Generalized Bejan-Number Analysis of "
            "Counter-Flow Dew-Point M-Cycle Evaporative Coolers: Coupled Heat, Mass, "
            "and Fluid-Friction Irreversibility"
        ),
        "title_fa": (
            "بهینگی تحلیلی KKT و تحلیل عدد بیژن تعمیم‌یافته در خنک‌کننده‌های تبخیری "
            "نقطه شبنم چرخه M جریان مخالف: برگشت‌ناپذیری توأمان گرما، جرم و اصطکاک سیال"
        ),
    },
]

BOOLEAN_NICHE_PROBES = [
    {
        "name": "probe_1_full_intersection",
        "description": "IEC/M-Cycle/Dew-Point + Entropy/Bejan + Pressure Drop/Friction + KKT/Analytical Optimality",
        "filter": (
            'title_and_abstract.search:("indirect evaporative" OR "dew-point" OR "dew point" OR "M-cycle" OR "Maisotsenko") '
            'AND ("entropy generation" OR "Bejan") '
            'AND ("pressure drop" OR "friction" OR "frictional") '
            'AND ("KKT" OR "Karush-Kuhn-Tucker" OR "Lagrange" OR "closed-form")'
        ),
    },
    {
        "name": "probe_2_three_component_egm_mcycle",
        "description": "Counter-flow M-Cycle/Dew-Point + Entropy Generation + Frictional/Pressure Drop + Mass/Diffusive",
        "filter": (
            'title_and_abstract.search:("counter-flow" OR "counter flow") '
            'AND ("dew-point" OR "dew point" OR "M-cycle" OR "Maisotsenko") '
            'AND ("entropy generation" OR "Bejan") '
            'AND ("pressure drop" OR "friction" OR "frictional")'
        ),
    },
    {
        "name": "probe_3_generalized_bejan_iec",
        "description": "IEC/M-Cycle/Dew-Point + Bejan Number",
        "filter": (
            'title_and_abstract.search:("indirect evaporative" OR "dew-point" OR "dew point" OR "M-cycle" OR "Maisotsenko") '
            'AND ("Bejan number" OR "generalized Bejan")'
        ),
    },
    {
        "name": "probe_4_egm_plus_4e_iec",
        "description": "IEC/M-Cycle/Dew-Point + Entropy Generation + 4E Assessment",
        "filter": (
            'title_and_abstract.search:("indirect evaporative" OR "dew-point" OR "dew point" OR "M-cycle" OR "Maisotsenko") '
            'AND ("entropy generation") '
            'AND ("4E" OR "exergoeconomic" OR "enviroeconomic")'
        ),
    },
]

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "by", "for", "from", "in", "into",
    "of", "on", "or", "the", "to", "via", "with", "using", "based",
}


def api_get_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "iec-egm-paper-novelty-check/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"HTTP {exc.code} for {url[:100]}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error for {url[:100]}: {exc.reason}") from exc


def tokenize_title(text: str) -> set[str]:
    tokens = set(re.findall(r"[a-z0-9]+", (text or "").lower()))
    return {t for t in tokens if t not in STOPWORDS and len(t) > 1}


def jaccard_similarity(a: str, b: str) -> float:
    ta = tokenize_title(a)
    tb = tokenize_title(b)
    if not ta or not tb:
        return 0.0
    return round(len(ta & tb) / len(ta | tb), 3)


def short_oa_id(full_id: str | None) -> str:
    if not full_id:
        return ""
    return full_id.rstrip("/").rsplit("/", 1)[-1]


def escape_md(val: object) -> str:
    return str(val or "").replace("|", "\\|").replace("\n", " ").replace("\r", " ").strip()


def check_openalex_title(api_key: str, title: str) -> list[dict]:
    params = {
        "filter": f"title.search:{title}",
        "per-page": "5",
        "select": "id,doi,title,publication_year,cited_by_count",
        "api_key": api_key,
    }
    url = f"{OPENALEX_WORKS_URL}?{urllib.parse.urlencode(params)}"
    data = api_get_json(url)
    hits = []
    for w in data.get("results", []):
        hit_title = (w.get("title") or "").strip()
        hits.append({
            "id": short_oa_id(w.get("id")),
            "year": w.get("publication_year") or "",
            "citations": w.get("cited_by_count") or 0,
            "doi": w.get("doi") or "",
            "title": hit_title,
            "jaccard": jaccard_similarity(title, hit_title),
        })
    return hits


def check_openalex_broad_keywords(api_key: str, title: str) -> list[dict]:
    # Broad semantic search via query keywords across OpenAlex works
    key_terms = " ".join(sorted(tokenize_title(title)))
    params = {
        "filter": (
            'title_and_abstract.search:("counter-flow" OR "M-cycle" OR "dew-point") '
            'AND ("entropy generation")'
        ),
        "sort": "cited_by_count:desc",
        "per-page": "10",
        "select": "id,doi,title,publication_year,cited_by_count",
        "api_key": api_key,
    }
    _ = key_terms
    url = f"{OPENALEX_WORKS_URL}?{urllib.parse.urlencode(params)}"
    data = api_get_json(url)
    hits = []
    for w in data.get("results", []):
        hit_title = (w.get("title") or "").strip()
        hits.append({
            "id": short_oa_id(w.get("id")),
            "year": w.get("publication_year") or "",
            "citations": w.get("cited_by_count") or 0,
            "doi": w.get("doi") or "",
            "title": hit_title,
            "jaccard": jaccard_similarity(title, hit_title),
        })
    hits.sort(key=lambda x: x["jaccard"], reverse=True)
    return hits[:5]


def check_crossref_title(title: str) -> list[dict]:
    params = {
        "query.title": title,
        "rows": "5",
    }
    url = f"{CROSSREF_WORKS_URL}?{urllib.parse.urlencode(params)}"
    data = api_get_json(url)
    items = data.get("message", {}).get("items", [])
    hits = []
    for item in items:
        hit_title = ((item.get("title") or [""])[0] or "").strip()
        date_parts = item.get("issued", {}).get("date-parts", [[None]])
        year = date_parts[0][0] if date_parts and date_parts[0] else ""
        doi = item.get("DOI") or ""
        doi_url = f"https://doi.org/{doi}" if doi and not doi.startswith("http") else doi
        hits.append({
            "year": year or "",
            "doi": doi_url,
            "title": hit_title,
            "jaccard": jaccard_similarity(title, hit_title),
        })
    return hits


def run_niche_probe(api_key: str, probe: dict) -> dict:
    params = {
        "filter": probe["filter"],
        "per-page": "10",
        "select": "id,doi,title,publication_year,cited_by_count",
        "api_key": api_key,
    }
    url = f"{OPENALEX_WORKS_URL}?{urllib.parse.urlencode(params)}"
    data = api_get_json(url)
    count = data.get("meta", {}).get("count", 0)
    results = [
        {
            "id": short_oa_id(w.get("id")),
            "year": w.get("publication_year") or "",
            "citations": w.get("cited_by_count") or 0,
            "doi": w.get("doi") or "",
            "title": (w.get("title") or "").strip(),
        }
        for w in data.get("results", [])
    ]
    return {
        "name": probe["name"],
        "description": probe["description"],
        "filter": probe["filter"],
        "count": count,
        "results": results,
    }


def build_markdown_report(payload: dict) -> str:
    lines = [
        "# گزارش جست‌وجوی فراداده و تشابه عنوان (`data/novelty_report.md`)",
        "",
        "## ۱. عنوان نهایی قفل‌شده (Phase 1 Locked Title)",
        f"- **عنوان انگلیسی:** *{payload['locked_title']['en']}*",
        f"- **عنوان فارسی:** {payload['locked_title']['fa']}",
        "",
        "## ۲. آزمون بولی خلأ پژوهشی در OpenAlex (`title_and_abstract.search`)",
        "> نتایج به پوشش نمایه و عبارت جست‌وجو محدودند. ارزیابی نوآوری به بررسی متن کامل و معادلات مطالعات مرتبط نیاز دارد.",
        "",
        "| کد آزمون | توصیف ترکیب بولی | تعداد رکوردهای بازیابی‌شده | نتیجهٔ جست‌وجو |",
        "| --- | --- | --- | --- |",
    ]
    for p in payload["boolean_probes"]:
        status = "بدون نتیجه در این جست‌وجو" if p["count"] == 0 else "رکورد یافت شد"
        lines.append(
            f"| `{p['name']}` | {escape_md(p['description'])} | **{p['count']}** | {status} |"
        )

    for p in payload["boolean_probes"]:
        if p["results"]:
            lines.append("")
            lines.append(f"### رکوردهای برگشتی در `{p['name']}`:")
            for r in p["results"]:
                lines.append(
                    f"- `{r['id']}` ({r['year']}, Cit: {r['citations']}): *{escape_md(r['title'])}* — {escape_md(r['doi'])}"
                )

    lines.extend([
        "",
        "## ۳. آزمون تشابه واژگانی عنوان‌ها در OpenAlex و CrossRef (Jaccard Title Overlap)",
        "> آستانه هشدار تشابه عنوان: `Jaccard >= 0.50`. مقدار مشاهده‌شده برای هر عنوان در ادامه آمده است.",
        "",
    ])

    for cand in payload["candidate_checks"]:
        lines.append(f"### {cand['id']} ({cand['status']})")
        lines.append(f"- **EN:** *{cand['title_en']}*")
        lines.append(f"- **FA:** {cand['title_fa']}")
        lines.append(f"- **بیشینه تشابه واژگانی (Max Jaccard):** `{cand['max_jaccard']:.3f}`")
        lines.append("")
        lines.append("| پایگاه | سال | Jaccard | عنوان نزدیک‌ترین رکورد بازیابی‌شده | DOI / ID |")
        lines.append("| --- | --- | --- | --- | --- |")
        for h in cand["openalex_nearest"]:
            lines.append(
                f"| OpenAlex | {escape_md(h['year'])} | `{h['jaccard']:.3f}` | {escape_md(h['title'])} | {escape_md(h['doi'] or h['id'])} |"
            )
        for h in cand["crossref_top"]:
            lines.append(
                f"| CrossRef | {escape_md(h['year'])} | `{h['jaccard']:.3f}` | {escape_md(h['title'])} | {escape_md(h['doi'])} |"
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

    probe_results = [run_niche_probe(api_key, p) for p in BOOLEAN_NICHE_PROBES]

    candidate_checks = []
    for cand in CANDIDATE_TITLES:
        oa_exact = check_openalex_title(api_key, cand["title_en"])
        oa_nearest = check_openalex_broad_keywords(api_key, cand["title_en"])
        cr_hits = check_crossref_title(cand["title_en"])

        merged_oa = {h["id"]: h for h in (oa_exact + oa_nearest) if h.get("id")}
        oa_list = sorted(merged_oa.values(), key=lambda x: x["jaccard"], reverse=True)[:5]

        all_jaccards = [h["jaccard"] for h in oa_list] + [h["jaccard"] for h in cr_hits]
        max_jaccard = max(all_jaccards) if all_jaccards else 0.0

        candidate_checks.append({
            "id": cand["id"],
            "status": cand["status"],
            "title_en": cand["title_en"],
            "title_fa": cand["title_fa"],
            "max_jaccard": max_jaccard,
            "openalex_exact_count": len(oa_exact),
            "openalex_nearest": oa_list,
            "crossref_top": cr_hits,
        })

    payload = {
        "locked_title": {
            "en": LOCKED_TITLE_EN,
            "fa": LOCKED_TITLE_FA,
        },
        "boolean_probes": probe_results,
        "candidate_checks": candidate_checks,
    }

    with open(NOVELTY_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    report_md = build_markdown_report(payload)
    with open(NOVELTY_MD_PATH, "w", encoding="utf-8") as f:
        f.write(report_md)

    print(report_md, end="")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
