"""
Green Wave · LLM Extractor
Uses Groq (Llama 3.3) to extract structured ESG info + impact analysis from raw text.
"""
import json
import os

try:
    import groq
except ImportError:
    groq = None


def extract(raw_item):
    """
    Take a raw RSS item and return a structured ESG entry dict.
    Falls back to rule-based extraction if LLM is unavailable.
    """
    api_key = os.environ.get("GROQ_API_KEY", "")

    if groq is None or not api_key:
        return _rule_based(raw_item)

    prompt = f"""You are an ESG policy analyst. Analyze this news article and extract structured information.

## Raw Article
Title: {raw_item['title']}
Summary: {raw_item['summary'][:500]}
Content: {raw_item['content'][:1500]}

## Output Requirements
Return ONLY valid JSON (no markdown fences) with this structure:
{{
  "category": "政策法规|碳市场|转型金融|气候技术|新闻事件|风险披露",
  "market": "选择最匹配的一个:
    - 🇨🇳 中国 (if article is about China)
    - 🇪🇺 欧盟 (if about EU)
    - 🇸🇬 新加坡 (if about Singapore)
    - 🇺🇸 美国 (if about US)
    - 🌐 全球 (if global/multi-region)",
  "importance": "高|中|低  (based on impact scope and magnitude)",
  "industry": "金融|能源|制造|交通|ICT|保险|化工|农业|房地产|建筑|专业服务",
  "summary": "2-3 sentence Chinese summary of the key point",
  "is_core": "是|否  (是否为重点关注信息)",
  "impact_sectors": "受影响行业(用/分隔)",
  "impact_level": "高|中|低",
  "impact_timeline": "短期|中期|长期",
  "compliance_impact": "合规影响分析(若无则填—)",
  "cost_impact": "成本与财务影响(若无则填—)",
  "competition_impact": "竞争格局影响(若无则填—)",
  "action_items": "行动建议(多条用\\n分隔, 若无则填—)"
}}

## Language
Output in Chinese (market/industry labels in original form).
"""

    try:
        client = groq.Groq(api_key=api_key, timeout=120)
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=1500,
        )
        text = resp.choices[0].message.content.strip()
        # Strip markdown fences
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        result = json.loads(text)
        # Merge with raw data
        return {
            **raw_item,
            "category": result.get("category", raw_item["category"]),
            "market": result.get("market", raw_item["market"]),
            "importance": result.get("importance", "中"),
            "industry": result.get("industry", "金融"),
            "summary": result.get("summary", raw_item["summary"])[:300],
            "is_core": result.get("is_core", "否"),
            "impact_sectors": result.get("impact_sectors", "—"),
            "impact_level": result.get("impact_level", "中"),
            "impact_timeline": result.get("impact_timeline", "短期"),
            "compliance_impact": result.get("compliance_impact", "—"),
            "cost_impact": result.get("cost_impact", "—"),
            "competition_impact": result.get("competition_impact", "—"),
            "action_items": result.get("action_items", "—"),
        }
    except Exception as e:
        print(f"[LLM] Extraction failed: {e}")
        return _rule_based(raw_item)


def _rule_based(raw_item):
    """Simple rule-based extraction for when LLM is unavailable."""
    title = raw_item["title"].lower()
    summary = raw_item["summary"].lower()

    # Market detection
    market = raw_item["market"]
    if any(kw in title or kw in summary for kw in ["中国", "china", "beijing", "shanghai", "chinese"]):
        market = "🇨🇳 中国"
    elif any(kw in title or kw in summary for kw in ["eu", "european", "europe", "germany", "france", "欧盟", "欧洲"]):
        market = "🇪🇺 欧盟"
    elif any(kw in title or kw in summary for kw in ["singapore", "singapour", "新加坡"]):
        market = "🇸🇬 新加坡"
    elif any(kw in title or kw in summary for kw in ["us", "united states", "sec", "california", "美国"]):
        market = "🇺🇸 美国"

    # Category detection
    cat = raw_item["category"]
    if any(kw in title for kw in ["carbon price", "碳价", "碳市场", "ccer", "ets", "carbon market"]):
        cat = "碳市场"
    elif any(kw in title for kw in ["policy", "regulation", "disclosure", "directive", "法案", "政策", "指引", "准则"]):
        cat = "政策法规"
    elif any(kw in title for kw in ["green bond", "sustainability bond", "transition finance", "绿色债券", "转型金融"]):
        cat = "转型金融"

    # Importance
    imp = "中"
    if any(kw in title for kw in ["breakthrough", "new policy", "mandatory", "强制", "正式发布", "突破"]):
        imp = "高"
    elif any(kw in title for kw in ["update", "progress", "report", "更新", "报告"]):
        imp = "低"

    return {
        **raw_item,
        "category": cat,
        "market": market,
        "importance": imp,
        "industry": "金融",
        "summary": raw_item["summary"],
        "is_core": "是" if imp == "高" else "否",
        "impact_sectors": "—",
        "impact_level": "中",
        "impact_timeline": "短期",
        "compliance_impact": "—",
        "cost_impact": "—",
        "competition_impact": "—",
        "action_items": "—",
    }
