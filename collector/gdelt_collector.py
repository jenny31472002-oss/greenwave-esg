"""
Green Wave · GDELT Project Collector
Free global news event database — no API key required.
Uses a single combined query to avoid rate limiting.
"""
import hashlib
import os
from datetime import datetime, timezone
from urllib.parse import quote

try:
    import requests
except ImportError:
    requests = None

GDELT_BASE = "https://api.gdeltproject.org/api/v2/doc/doc"

THEMES = [
    "climate_change", "carbon_emissions", "environmental_regulation",
    "green_bonds", "esg_investing", "sustainability", "renewable_energy",
]


def _session():
    s = requests.Session()
    s.timeout = (15, 20)
    https_proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or ""
    http_proxy = os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy") or ""
    if https_proxy or http_proxy:
        s.proxies = {"http": http_proxy or https_proxy, "https": https_proxy or http_proxy}
    return s


def fetch_gdelt(max_articles=15):
    """Fetch ESG articles via a single GDELT query."""
    if requests is None:
        return []

    # Single combined query: theme:"climate_change" OR theme:"carbon_emissions" ...
    theme_query = " ".join(f'theme:"{t}"' for t in THEMES)
    query = quote(theme_query)

    url = (
        f"{GDELT_BASE}?"
        f"query={query}"
        f"&mode=ArtList"
        f"&maxrecords={max_articles}"
        f"&format=json"
        f"&timespan=7d"
        f"&sort=DateDesc"
    )

    try:
        session = _session()
        resp = session.get(url)
        if resp.status_code == 429:
            # Rate limited — try once more after a short wait
            import time
            time.sleep(5)
            resp = session.get(url)
        if resp.status_code == 429:
            print(f"[GDELT] Rate limited, skipping this run")
            return []
        if resp.status_code != 200:
            print(f"[GDELT] HTTP {resp.status_code}")
            return []

        data = resp.json()
        articles = data.get("articles", [])
        # Assign each article its best-matching theme
        entries = []
        for article in articles:
            title = (article.get("title") or "").strip()
            if not title:
                continue
            content_text = title + article.get("url", "")
            item_id = hashlib.md5(content_text.encode()).hexdigest()

            # Detect which theme this article best matches
            text = (title + " " + (article.get("summary") or "")).lower()
            theme = _best_theme(text)

            entries.append({
                "_id": item_id,
                "_source": "GDELT",
                "_source_group": "新闻聚合",
                "title": title,
                "summary": (article.get("summary") or "")[:300],
                "content": ((article.get("summary") or "") + "\n\nSource: GDELT Project")[:2000],
                "link": article.get("url", ""),
                "published": _parse_date(article.get("seendate", "")),
                "category": _map_theme(theme),
                "market": _detect_market(article.get("url", ""), article.get("summary", ""), title),
            })
        return entries
    except Exception as e:
        print(f"[GDELT] Error: {e}")
        return []


def _best_theme(text):
    """Find the best matching theme for article text."""
    t = text.lower()
    if any(kw in t for kw in ["carbon", "emission", "ghg", "co2"]):
        return "carbon_emissions"
    if any(kw in t for kw in ["regulation", "policy", "disclosure", "mandate", "law"]):
        return "environmental_regulation"
    if any(kw in t for kw in ["green bond", "sustainable finance", "esg investing", "sfdr"]):
        return "green_bonds"
    if any(kw in t for kw in ["solar", "wind", "renewable", "clean energy"]):
        return "renewable_energy"
    if any(kw in t for kw in ["esg", "sustainability", "sustainable"]):
        return "sustainability"
    return "climate_change"


def _map_theme(theme):
    mapping = {
        "climate_change": "新闻事件", "renewable_energy": "气候技术",
        "carbon_emissions": "碳市场", "environmental_regulation": "政策法规",
        "green_bonds": "转型金融", "esg_investing": "转型金融",
        "sustainability": "新闻事件", "carbon_tax": "碳市场",
        "net_zero": "政策法规", "biodiversity": "新闻事件",
    }
    return mapping.get(theme, "新闻事件")


def _detect_market(url, summary, title):
    text = (f"{url} {summary} {title}").lower()
    if any(kw in text for kw in ["china", "chinese", "beijing", "shanghai"]):
        return "🇨🇳 中国"
    if any(kw in text for kw in ["eu", "european", "europe", "germany", "france", "brussels"]):
        return "🇪🇺 欧盟"
    if any(kw in text for kw in ["singapore", "mas "]):
        return "🇸🇬 新加坡"
    if any(kw in text for kw in ["us ", "united states", "sec ", "california", "treasury"]):
        return "🇺🇸 美国"
    return "🌐 全球"


def _parse_date(seendate):
    if not seendate:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")
    try:
        s = str(seendate)
        if len(s) >= 8:
            return f"{s[:4]}-{s[4:6]}-{s[6:8]}"
    except Exception:
        pass
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")
