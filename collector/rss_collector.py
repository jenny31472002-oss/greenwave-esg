"""
Green Wave · RSS Feed Collector
Pulls ESG news from reliable RSS sources including regulatory bodies.
"""
import feedparser
import hashlib
import re
from datetime import datetime
from email.utils import parsedate_to_datetime

RSS_SOURCES = [
    # ── ESG & Climate News (media) ──
    {
        "name": "Carbon Brief",
        "url": "https://www.carbonbrief.org/feed/",
        "category": "新闻事件",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "ESG Today",
        "url": "https://www.esgtoday.com/feed/",
        "category": "新闻事件",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Edie",
        "url": "https://www.edie.net/feed/",
        "category": "新闻事件",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Climate Home News",
        "url": "https://www.climatechangenews.com/feed/",
        "category": "新闻事件",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Inside Climate News",
        "url": "https://insideclimatenews.org/feed/",
        "category": "新闻事件",
        "market": "🇺🇸 美国",
        "source_group": "媒体",
    },
    {
        "name": "The Guardian Environment",
        "url": "https://www.theguardian.com/environment/rss",
        "category": "新闻事件",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Sustainability Times",
        "url": "https://www.sustainability-times.com/feed/",
        "category": "转型金融",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Earth.org",
        "url": "https://earth.org/feed/",
        "category": "新闻事件",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    # ── Climate Tech & Energy ──
    {
        "name": "PV Magazine",
        "url": "https://www.pv-magazine.com/feed/",
        "category": "气候技术",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "CleanTechnica",
        "url": "https://cleantechnica.com/feed/",
        "category": "气候技术",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Solar Power World",
        "url": "https://www.solarpowerworldonline.com/feed/",
        "category": "气候技术",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Energy Storage News",
        "url": "https://www.energy-storage.news/feed/",
        "category": "气候技术",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Energy Monitor",
        "url": "https://www.energymonitor.ai/feed/",
        "category": "碳市场",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    # ── Policy & Research ──
    {
        "name": "Green Central Banking",
        "url": "https://greencentralbanking.com/feed/",
        "category": "政策法规",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "FT Climate Capital",
        "url": "https://www.ft.com/climate-capital?format=rss",
        "category": "政策法规",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "China Dialogue (中)",
        "url": "https://chinadialogue.net/zh/feed/",
        "category": "政策法规",
        "market": "🇨🇳 中国",
        "source_group": "媒体",
    },
    # ── Green Finance & Investment ──
    {
        "name": "BloombergNEF",
        "url": "https://about.bnef.com/feed/",
        "category": "转型金融",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "Responsible Investor",
        "url": "https://www.responsible-investor.com/feed/",
        "category": "转型金融",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
    {
        "name": "ImpactAlpha",
        "url": "https://impactalpha.com/feed/",
        "category": "转型金融",
        "market": "🌐 全球",
        "source_group": "媒体",
    },
]


def fetch_all(max_per_source=5):
    """Fetch recent entries from all RSS sources."""
    entries = []
    for source in RSS_SOURCES:
        try:
            feed = feedparser.parse(source["url"])
            count = 0
            for entry in feed.entries:
                if count >= max_per_source:
                    break
                content_text = (entry.get("title", "") + entry.get("link", ""))
                item_id = hashlib.md5(content_text.encode()).hexdigest()

                entries.append({
                    "_id": item_id,
                    "_source": source["name"],
                    "_source_group": source.get("source_group", ""),
                    "title": entry.get("title", "").strip(),
                    "summary": _clean_html(entry.get("summary", "") or entry.get("description", ""))[:300],
                    "content": _clean_html(
                        entry.get("content", [{}])[0].get("value", "")
                        if entry.get("content")
                        else (entry.get("summary", "") or "")
                    )[:2000],
                    "link": entry.get("link", ""),
                    "published": _parse_date(entry),
                    "category": source["category"],
                    "market": source["market"],
                })
                count += 1
        except Exception as e:
            print(f"[RSS] Error fetching {source['name']}: {e}")
    return entries


def _clean_html(text):
    """Basic HTML tag removal."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_date(entry):
    """Parse published date from RSS entry."""
    for field in ["published", "updated", "created"]:
        val = entry.get(field)
        if val:
            try:
                return parsedate_to_datetime(val).strftime("%Y-%m-%d")
            except Exception:
                pass
    return datetime.now().strftime("%Y-%m-%d")
