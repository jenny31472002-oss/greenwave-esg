"""
Green Wave · Ember Climate Collector
Fetches carbon market and electricity data from Ember's free API.
Supports HTTP_PROXY/HTTPS_PROXY env vars for regions with restricted access.
"""
import hashlib
import os
from datetime import datetime

try:
    import requests
except ImportError:
    requests = None

EMBER_API = "https://ember-api.ember-climate.org/api/v1"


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


def fetch_ember(max_entries=3):
    """Fetch latest carbon/energy data insights."""
    if requests is None:
        print("[Ember] requests not installed, skipping")
        return []

    entries = []
    session = _session()

    endpoints = [
        ("electricity-generation", "全球电力排放数据"),
        ("carbon-price", "碳市场价格数据"),
        ("wind-solar", "风光发电数据"),
    ]

    for endpoint, label in endpoints:
        try:
            url = f"{EMBER_API}/{endpoint}"
            resp = session.get(url, params={"limit": max_entries, "sort": "-date"})
            if resp.status_code != 200:
                print(f"[Ember] {endpoint} returned {resp.status_code}")
                continue
            data = resp.json()
            if not data or not isinstance(data, list):
                # Maybe wrapped in a 'data' key
                data = data if isinstance(data, list) else data.get("data", [])
            for record in data[:3]:
                title = _make_title(endpoint, record)
                summary = _make_summary(endpoint, record)
                content_text = title + str(record)
                item_id = hashlib.md5(content_text.encode()).hexdigest()

                entries.append({
                    "_id": item_id,
                    "_source": "Ember Climate",
                    "_source_group": "数据机构",
                    "title": title,
                    "summary": summary[:300],
                    "content": content_text[:2000],
                    "link": f"https://ember-climate.org/data/",
                    "published": record.get("date", datetime.now().strftime("%Y-%m-%d")),
                    "category": "碳市场",
                    "market": _region_to_market(record.get("region", record.get("country", ""))),
                })
        except Exception as e:
            print(f"[Ember] Error fetching {endpoint}: {e}")

    return entries


def _make_title(endpoint, record):
    region = record.get("region", record.get("country", "Global"))
    date = record.get("date", "")
    if endpoint == "carbon-price":
        price = record.get("price", record.get("value", "—"))
        return f"[Ember] {region} 碳价数据 ({date}): {price}"
    if endpoint == "electricity-generation":
        gen = record.get("generation", record.get("value", "—"))
        return f"[Ember] {region} 电力排放数据 ({date}): {gen}"
    return f"[Ember] {region} 能源数据 ({date})"


def _make_summary(endpoint, record):
    region = record.get("region", record.get("country", "全球"))
    date = record.get("date", "")
    if endpoint == "carbon-price":
        price = record.get("price", record.get("value", "N/A"))
        unit = record.get("unit", "EUR/tCO2")
        return f"{region} 碳价在 {date} 为 {price} {unit}"
    if endpoint == "electricity-generation":
        val = record.get("generation", record.get("value", "N/A"))
        return f"{region} 电力行业排放数据 ({date}): {val}"
    return f"{region} 能源气候数据 ({date})"


def _region_to_market(region):
    r = (region or "").lower()
    if r in ("eu", "european union"):
        return "🇪🇺 欧盟"
    if r in ("china", "cn"):
        return "🇨🇳 中国"
    if r in ("united states", "us", "usa"):
        return "🇺🇸 美国"
    if r in ("singapore", "sg"):
        return "🇸🇬 新加坡"
    return "🌐 全球"
