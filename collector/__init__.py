"""
Green Wave · Main Collector
Orchestrates RSS + NewsAPI + GDELT + Ember → LLM extraction → CSV storage.
"""
import csv
import os
from datetime import datetime
from collector.rss_collector import fetch_all as fetch_rss
from collector.gdelt_collector import fetch_gdelt
from collector.newsapi_collector import fetch_newsapi
from collector.ember_collector import fetch_ember
from collector.llm_extractor import extract

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
CSV_PATH = os.path.join(DATA_DIR, "esg_data.csv")

FIELDS = [
    "date", "market", "category", "importance", "industry",
    "title", "summary", "content", "source_url", "is_core",
    "impact_sectors", "impact_level", "impact_timeline",
    "compliance_impact", "cost_impact", "competition_impact", "action_items",
    "_source", "_source_group",
]

# Which collectors to enable (toggle with env vars)
# GDELT/Ember/NewsAPI may be blocked in some regions
ENABLED_COLLECTORS = {
    "rss": True,
    "gdelt": os.environ.get("ENABLE_GDELT", "").lower() in ("1", "true", "yes"),
    "newsapi": os.environ.get("NEWSAPI_KEY", "") != "",
    "ember": os.environ.get("ENABLE_EMBER", "").lower() in ("1", "true", "yes"),
}


def run(max_per_source=4):
    """
    Main entry point: fetch all sources → LLM extract → merge → save.
    Returns (new_count, total_count, source_breakdown).
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    # 1. Fetch from all enabled sources
    all_raw = []
    source_counts = {}

    if ENABLED_COLLECTORS["rss"]:
        print(f"[Collector] Fetching RSS feeds (max {max_per_source}/source)...")
        rss = fetch_rss(max_per_source=max_per_source)
        all_raw.extend(rss)
        source_counts["RSS"] = len(rss)

    if ENABLED_COLLECTORS["gdelt"]:
        print(f"[Collector] Fetching GDELT...")
        gdelt = fetch_gdelt(max_articles=2)
        all_raw.extend(gdelt)
        source_counts["GDELT"] = len(gdelt)

    if ENABLED_COLLECTORS["newsapi"]:
        print(f"[Collector] Fetching NewsAPI...")
        newsapi = fetch_newsapi(max_per_keyword=2)
        all_raw.extend(newsapi)
        source_counts["NewsAPI"] = len(newsapi)

    if ENABLED_COLLECTORS["ember"]:
        print(f"[Collector] Fetching Ember Climate...")
        ember = fetch_ember(max_entries=3)
        all_raw.extend(ember)
        source_counts["Ember"] = len(ember)

    print(f"[Collector] Got {len(all_raw)} total raw entries: {source_counts}")

    # 2. Dedup early against existing CSV
    existing_ids = set()
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                dedup_key = row.get("title", "").strip()[:80]
                if dedup_key:
                    existing_ids.add(dedup_key)

    all_raw = [e for e in all_raw if e.get("title", "").strip()[:80] not in existing_ids]
    print(f"[Collector] {len(all_raw)} new entries after dedup")

    # 3. Extract structured data via LLM (or rule-based fallback)
    structured = []
    for i, entry in enumerate(all_raw):
        print(f"[Collector] Extracting {i+1}/{len(all_raw)}: {entry['title'][:50]}...")
        result = extract(entry)
        result["date"] = entry.get("published", datetime.now().strftime("%Y-%m-%d"))
        result["source_url"] = entry.get("link", "")
        result["_source"] = entry.get("_source", "")
        result["_source_group"] = entry.get("_source_group", "")
        structured.append(result)

    # 4. Load existing data for final merge
    existing_rows = []
    existing_ids = set()
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing_rows.append(row)
                dedup_key = row.get("title", "").strip()[:80]
                if dedup_key:
                    existing_ids.add(dedup_key)

    # 5. Merge new entries (dedup by title)
    new_count = 0
    for entry in structured:
        dedup_key = entry.get("title", "").strip()[:80]
        if dedup_key and dedup_key not in existing_ids:
            existing_ids.add(dedup_key)
            existing_rows.append(entry)
            new_count += 1
        elif not dedup_key:
            existing_rows.append(entry)
            new_count += 1

    # 6. Sort by date desc
    existing_rows.sort(key=lambda r: r.get("date", ""), reverse=True)

    # 7. Save
    with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(existing_rows)

    print(f"[Collector] Done: +{new_count} new, {len(existing_rows)} total entries")
    return new_count, len(existing_rows), source_counts


def reset_data():
    """Remove all auto-collected data (keep initial seed data backup)."""
    if os.path.exists(CSV_PATH):
        bak = CSV_PATH.replace(".csv", f"_bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        os.rename(CSV_PATH, bak)
        print(f"[Collector] Backed up to {bak}")


if __name__ == "__main__":
    run()
