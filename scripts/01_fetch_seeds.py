#!/usr/bin/env python3
"""Fetch and deduplicate seed papers from OpenAlex for iec-egm-paper."""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "https://api.openalex.org/works"
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
RAW_OUTPUT_PATH = os.path.join(DATA_DIR, "seeds_raw.json")
TABLE_OUTPUT_PATH = os.path.join(DATA_DIR, "seeds_table.md")

QUERIES = [
    {
        "name": "query_a_relevance",
        "filter": 'title_and_abstract.search:("indirect evaporative cooling" OR "indirect evaporative cooler" OR "M-cycle") AND ("entropy generation" OR "Bejan" OR "Maisotsenko" OR "thermo-hydraulic")',
        "sort": "relevance_score:desc",
        "per-page": 15,
    },
    {
        "name": "query_b_citations",
        "filter": 'title_and_abstract.search:("indirect evaporative cooler" OR "indirect evaporative cooling" OR "M-cycle") AND ("entropy generation" OR "exergy" OR "pressure drop")',
        "sort": "cited_by_count:desc",
        "per-page": 15,
    },
]

MAX_SEEDS = 20


def fetch_works(api_key: str, query: dict) -> dict:
    params = {
        "sort": query["sort"],
        "per-page": str(query["per-page"]),
        "api_key": api_key,
    }
    if "filter" in query:
        params["filter"] = query["filter"]
    if "search" in query:
        params["search"] = query["search"]
    url = f"{BASE_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "iec-egm-paper-seed-fetcher/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(
            f"HTTP {exc.code} error for {query['name']}: {body}"
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Network error for {query['name']}: {exc.reason}"
        ) from exc


def select_balanced_seeds(results_a: list, results_b: list, limit: int) -> list:
    """Interleave results from relevance and citation rankings, deduplicating by OpenAlex id."""
    seen = set()
    selected = []
    idx_a = 0
    idx_b = 0

    while len(selected) < limit and (idx_a < len(results_a) or idx_b < len(results_b)):
        if idx_a < len(results_a):
            work = results_a[idx_a]
            idx_a += 1
            work_id = work.get("id")
            if work_id and work_id not in seen:
                seen.add(work_id)
                selected.append(work)
                if len(selected) >= limit:
                    break
        if idx_b < len(results_b):
            work = results_b[idx_b]
            idx_b += 1
            work_id = work.get("id")
            if work_id and work_id not in seen:
                seen.add(work_id)
                selected.append(work)

    return selected


def short_openalex_id(full_id: str | None) -> str:
    if not full_id:
        return ""
    return full_id.rstrip("/").rsplit("/", 1)[-1]


def escape_md(value: object) -> str:
    if value is None:
        return ""
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ").strip()


def build_markdown_table(works: list) -> str:
    lines = [
        "| # | Year | Citations | OpenAlex ID | Title | DOI | Abstract |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for i, work in enumerate(works, start=1):
        year = escape_md(work.get("publication_year", ""))
        citations = escape_md(work.get("cited_by_count", ""))
        oa_id = escape_md(short_openalex_id(work.get("id")))
        title = escape_md(work.get("title") or work.get("display_name") or "")
        doi = escape_md(work.get("doi") or "")
        has_abstract = "Yes" if work.get("abstract_inverted_index") else "No"
        lines.append(f"| {i} | {year} | {citations} | {oa_id} | {title} | {doi} | {has_abstract} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    api_key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if not api_key:
        print(
            "ERROR: Environment variable OPENALEX_API_KEY is missing or empty. "
            "Set OPENALEX_API_KEY before running this script.",
            file=sys.stderr,
        )
        return 1

    os.makedirs(DATA_DIR, exist_ok=True)

    raw_responses = {}
    for query in QUERIES:
        raw_responses[query["name"]] = fetch_works(api_key, query)

    results_a = raw_responses["query_a_relevance"].get("results", [])
    results_b = raw_responses["query_b_citations"].get("results", [])
    selected = select_balanced_seeds(results_a, results_b, MAX_SEEDS)

    raw_payload = {
        "queries": QUERIES,
        "counts": {
            "query_a_returned": len(results_a),
            "query_b_returned": len(results_b),
            "selected_deduplicated": len(selected),
        },
        "responses": raw_responses,
        "selected": selected,
    }

    with open(RAW_OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(raw_payload, f, ensure_ascii=False, indent=2)

    table_md = build_markdown_table(selected)
    with open(TABLE_OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(table_md)

    print(table_md, end="")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
