"""
Green Wave · NewsAPI Collector
Fetches ESG news via NewsAPI (free tier: 100 requests/day).
Requires NEWSAPI_KEY environment variable.
Supports HTTP_PROXY/HTTPS_PROXY env vars for regions with restricted access.
"""
import hashlib
import os
from datetime import datetime, timedelta, timezone

try:
    import requests
except ImportError:
    requests = None

NEWSAPI_BASE = "https://newsapi.org/v2/everything"

ESG_KEYWORDS = [
    "ESG regulation", "climate policy", "carbon market",
    "sustainability disclosure", "green finance", "net zero",
    "carbon tax", "renewable energy policy", "SEC climate",
    "EU taxonomy", "carbon border adjustment",
]


def _session():
    """Create a requests session with optional proxy support."""
    s = requests.Session()
    s.timeout = (10, 15)
    https_proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or ""
    http_proxy = os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy") or ""
    if https_proxy or http_proxy:
        s.proxies = {
            "http": http_proxy or https_proxy,
            "https": https_proxy or http_proxy,
        }
    return s


def fetch_newsapi(max_per_keyword=2):
    """Fetch ESG news articles via NewsAPI."""
    if requests is None:
        print("[NewsAPI] requests not installed, skipping")
        return []

    api_key = os.environ.get("NEWSAPI_KEY", "")
    if not api_key:
        print("[NewsAPI] NEWSAPI_KEY not set, skipping")
        return []

    entries = []
    session = _session()
    seven_days_ago = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")

    for keyword in ESG_KEYWORDS[:5]:
        try:
            resp = session.get(NEWSAPI_BASE, params={
                "q": keyword,
                "from": seven_days_ago,
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": max_per_keyword,
                "apiKey": api_key,
            })

            if resp.status_code != 200:
                print(f"[NewsAPI] Error {resp.status_code}: {resp.text[:100]}")
                continue

            data = resp.json()
            articles = data.get("articles", [])
            for article in articles:
                title = (article.get("title") or "").strip()
                if not title or title == "[Removed]":
                    continue

                content_text = title + (article.get("url") or "")
                item_id = hashlib.md5(content_text.encode()).hexdigest()

                description = (article.get("description") or "")[:300]
                content = (article.get("content") or description or "")[:2000]

                source_name = "NewsAPI"
                source_article = article.get("source", {})
                if isinstance(source_article, dict) and source_article.get("name"):
                    source_name = f"NewsAPI/{source_article['name']}"

                entries.append({
                    "_id": item_id,
                    "_source": source_name,
                    "_source_group": "新闻聚合",
                    "title": title,
                    "summary": description,
                    "content": content,
                    "link": article.get("url", ""),
                    "published": (article.get("publishedAt") or "")[:10],
                    "category": _categorize(title, description),
                    "market": _detect_market(title, description),
                })
        except Exception as e:
            print(f"[NewsAPI] Error for '{keyword}': {e}")

    return entries


def _categorize(title, description):
    text = (title + " " + (description or "")).lower()
    if any(kw in text for kw in ["carbon price", "carbon market", "ets", "carbon tax", "碳市场", "碳价"]):
        return "碳市场"
    if any(kw in text for kw in ["policy", "regulation", "disclosure", "directive", "law", "法案", "政策", "合规"]):
        return "政策法规"
    if any(kw in text for kw in ["green bond", "sustainability bond", "transition finance", "esg investing", "绿色债券", "转型金融"]):
        return "转型金融"
    if any(kw in text for kw in ["renewable", "solar", "wind", "battery", "clean tech", "气候技术", "清洁能源"]):
        return "气候技术"
    if any(kw in text for kw in ["risk", "scandal", "violation", "lawsuit", "风险", "违规"]):
        return "风险披露"
    return "新闻事件"


def _detect_market(title, description):
    text = (title + " " + (description or "")).lower()
    if any(kw in text for kw in ["china", "chinese", "beijing", "shanghai"]):
        return "🇨🇳 中国"
    if any(kw in text for kw in ["eu", "european", "europe", "germany", "france"]):
        return "🇪🇺 欧盟"
    if any(kw in text for kw in ["singapore", "mas "]):
        return "🇸🇬 新加坡"
    if any(kw in text for kw in ["us ", "united states", "sec ", "federal", "california"]):
        return "🇺🇸 美国"
    return "🌐 全球"
