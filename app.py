"""
Green Wave — ESG 政策追踪与影响分析平台
德勤中国香港 · ESG 咨询部门内部工具
"""
import os
import sys
import html as html_mod
import pandas as pd
import streamlit as st
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

def h(text):
    if pd.isna(text):
        return ""
    return html_mod.escape(str(text), quote=False)

st.set_page_config(page_title="Green Wave", page_icon="🌊", layout="wide")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CSV_PATH = os.path.join(DATA_DIR, "esg_data.csv")

@st.cache_data(ttl=300)
def load_data():
    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
        df["date"] = pd.to_datetime(df["date"])
        return df
    return pd.DataFrame()

def run_collector():
    try:
        from collector import run as collect
        new, total, source_counts = collect(max_per_source=5)
        st.cache_data.clear()
        detail = " | ".join(f"{k}: {v}" for k, v in source_counts.items() if v > 0)
        return f"采集完成: +{new} 条新信息, 共 {total} 条 ({detail})"
    except Exception as e:
        return f"采集失败: {e}"

df = load_data()

# ─── Theme ───
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, sans-serif;
}

.stApp {
    background-color: #F7F9F8;
}

.main > div {
    padding: 0 2.5rem;
}

h1, h2, h3 {
    color: #1A2E24 !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em;
}

p, li, .stMarkdown {
    color: #2D3F34 !important;
}

.stButton button {
    background-color: #2E9E6B !important;
    color: #FFFFFF !important;
    font-weight: 500;
    border: none;
    border-radius: 6px;
    font-size: 0.85rem;
    transition: all 0.2s;
}
.stButton button:hover { background-color: #268A5D !important; }

div[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E8EDEA;
}
div[data-testid="stSidebar"] .stMarkdown { color: #3D5347 !important; }

.stTextInput input {
    border: 1px solid #DCE5E0 !important;
    border-radius: 6px;
    font-size: 0.85rem;
}
.stMultiSelect div[data-baseweb="select"] > div { border-color: #DCE5E0 !important; }

div[data-testid="stExpander"] {
    border: 1px solid #E8EDEA !important;
    border-radius: 8px;
    margin-bottom: 8px;
    background: #FFFFFF;
}

.stAlert {
    background-color: #FFFFFF !important;
    border: 1px solid #E8EDEA;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 16px 20px;
    border-radius: 8px;
    border: 1px solid #E8EDEA;
}

/* Hide hamburger menu and footer */
#MainMenu, footer { visibility: hidden; }

/* Custom divider */
.gw-divider {
    height: 1px;
    background: linear-gradient(90deg, #2E9E6B 0%, #DCE5E0 100%);
    margin: 16px 0;
}
</style>
""", unsafe_allow_html=True)

# ═════════════════════════════════════
#  SIDEBAR
# ═════════════════════════════════════
with st.sidebar:
    # Brand in sidebar
    st.markdown(
        '<div style="font-size:1.3rem; font-weight:700; color:#1A2E24; letter-spacing:2px; margin-bottom:4px;">GREEN WAVE</div>'
        '<div style="font-size:0.75rem; color:#7A8F83; margin-bottom:20px;">ESG Policy Tracker</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="gw-divider"></div>', unsafe_allow_html=True)

    # Filters
    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-bottom:8px;">关键词</div>', unsafe_allow_html=True)
    search_query = st.text_input("search", placeholder="政策、行业、企业名称...", label_visibility="collapsed")

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-top:12px; margin-bottom:8px;">市场</div>', unsafe_allow_html=True)
    markets = ["不限"] + sorted(df["market"].unique().tolist()) if not df.empty else ["不限"]
    market_sel = st.multiselect("market", markets, default=["不限"], label_visibility="collapsed")
    if "不限" in market_sel:
        market_sel = df["market"].unique().tolist() if not df.empty else []

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-top:12px; margin-bottom:8px;">类别</div>', unsafe_allow_html=True)
    categories = ["不限"] + sorted(df["category"].unique().tolist()) if not df.empty else ["不限"]
    cat_sel = st.multiselect("category", categories, default=["不限"], label_visibility="collapsed")
    if "不限" in cat_sel:
        cat_sel = df["category"].unique().tolist() if not df.empty else []

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-top:12px; margin-bottom:8px;">重要性</div>', unsafe_allow_html=True)
    imp_sel = st.select_slider("importance", options=["不限", "低", "中", "高"], value="不限", label_visibility="collapsed")

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-top:12px; margin-bottom:8px;">行业</div>', unsafe_allow_html=True)
    industries = ["不限"] + sorted(df["industry"].unique().tolist()) if not df.empty else ["不限"]
    ind_sel = st.multiselect("industry", industries, default=["不限"], label_visibility="collapsed")
    if "不限" in ind_sel:
        ind_sel = df["industry"].unique().tolist() if not df.empty else []

    # Apply filters
    if not df.empty:
        filtered = df[
            df["market"].isin(market_sel) &
            df["category"].isin(cat_sel) &
            df["industry"].isin(ind_sel)
        ]
        if imp_sel != "不限":
            filtered = filtered[filtered["importance"] == imp_sel]
        if search_query:
            mask = (
                filtered["title"].str.contains(search_query, case=False, na=False) |
                filtered["summary"].str.contains(search_query, case=False, na=False) |
                filtered["content"].str.contains(search_query, case=False, na=False) |
                filtered["impact_sectors"].str.contains(search_query, case=False, na=False)
            )
            filtered = filtered[mask]
        imp_order = {"高": 0, "中": 1, "低": 2}
        filtered["_imp_order"] = filtered["importance"].map(imp_order)
        filtered = filtered.sort_values(["_imp_order", "date"], ascending=[True, False])
    else:
        filtered = pd.DataFrame()

    st.markdown('<div class="gw-divider"></div>', unsafe_allow_html=True)

    # Results count
    core_count = filtered[filtered["is_core"] == "是"].shape[0] if not filtered.empty else 0
    st.markdown(
        f'<div style="display:flex; justify-content:space-between; font-size:0.85rem;">'
        f'<span style="color:#7A8F83;">筛选结果</span>'
        f'<span style="color:#2E9E6B; font-weight:600;">{len(filtered)} 条</span>'
        f'</div>',
        unsafe_allow_html=True
    )
    if core_count:
        st.markdown(
            f'<div style="display:flex; justify-content:space-between; font-size:0.8rem; margin-top:4px;">'
            f'<span style="color:#7A8F83;">核心信息</span>'
            f'<span style="color:#2E9E6B;">{core_count} 条</span>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown('<div class="gw-divider"></div>', unsafe_allow_html=True)

    # Data collection
    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-bottom:8px;">数据采集</div>', unsafe_allow_html=True)

    if st.button("立即采集", use_container_width=True, type="primary"):
        with st.spinner("正在抓取 RSS + LLM 提取..."):
            msg = run_collector()
        st.success(msg)
        st.rerun()

    st.caption("19 RSS 源 | 50+ 条/次")

    sched = st.selectbox("frequency", ["关闭", "每6小时", "每12小时", "每天"], index=0, label_visibility="collapsed", key="sched")
    show_all = st.checkbox("展开全部影响分析", value=False)

# ═════════════════════════════════════
#  MAIN CONTENT
# ═════════════════════════════════════

# Background brand watermark
st.markdown(
    '<div style="position:fixed; top:-20px; right:-40px; font-size:14rem; font-weight:900; '
    'color:#2E9E6B; opacity:0.04; pointer-events:none; z-index:0; user-select:none; '
    'letter-spacing:8px; line-height:1; font-family:Inter,sans-serif;">GREEN<br>WAVE</div>',
    unsafe_allow_html=True
)

# Minimal header bar
if not df.empty:
    latest = df["date"].max().strftime("%Y-%m-%d")
else:
    latest = "—"

st.markdown(
    f'<div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:20px; position:relative; z-index:1;">'
    f'<div style="font-size:1.1rem; font-weight:600; color:#1A2E24;">ESG 政策追踪</div>'
    f'<div style="display:flex; gap:24px; font-size:0.8rem; color:#7A8F83;">'
    f'<span>更新至 {latest}</span>'
    f'<span>共 {len(df)} 条信息</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

if filtered.empty:
    if not df.empty:
        st.info("没有匹配的信息，请调整筛选条件。")
    else:
        st.info("暂无数据。点击左侧「立即采集」从 RSS 源获取最新 ESG 信息。")
    st.stop()

# Stats row
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("总信息数", len(filtered))
with c2:
    st.metric("高重要性", filtered[filtered["importance"]=="高"].shape[0])
with c3:
    st.metric("核心关注", core_count)
with c4:
    st.metric("覆盖市场", f'{filtered["market"].nunique()} 个')

st.markdown('<div style="margin:8px 0 16px 0;"></div>', unsafe_allow_html=True)

# ── Render cards ──
for _, row in filtered.iterrows():
    is_core = str(row.get("is_core", "")).strip() == "是"
    imp = str(row.get("importance", "中")).strip()
    imp_color = {"高": "#D94A4A", "中": "#E8A838", "低": "#7A8F83"}.get(imp, "#7A8F83")
    card_border = "2px solid #2E9E6B" if is_core else "1px solid #E8EDEA"
    card_bg = "#F4F9F6" if is_core else "#FFFFFF"

    date_str = pd.to_datetime(row["date"]).strftime("%Y-%m-%d") if pd.notna(row["date"]) else "—"

    tags = "".join([
        f'<span style="background:{imp_color}15; color:{imp_color}; padding:1px 8px; border-radius:3px; font-size:0.7rem; font-weight:500;">{h(imp)}</span>',
        f'<span style="color:#7A8F83; font-size:0.75rem;">{h(date_str)}</span>',
        f'<span style="color:#7A8F83; font-size:0.75rem;">{h(row.get("market", "—"))}</span>',
        f'<span style="background:#E8EDEA; color:#3D5347; padding:1px 8px; border-radius:3px; font-size:0.7rem;">{h(row.get("category", "—"))}</span>',
        f'<span style="background:#E8EDEA; color:#3D5347; padding:1px 8px; border-radius:3px; font-size:0.7rem;">{h(row.get("industry", "—"))}</span>',
        f'<span style="color:#A8B8AD; font-size:0.7rem;">{h(source)}</span>' if (source := row.get("_source", "")) else '',
    ])

    st.markdown(
        f'<div style="border:{card_border}; border-radius:8px; background:{card_bg}; '
        f'padding:18px 22px; margin-bottom:10px;">'
        f'<div style="display:flex; align-items:center; gap:8px; margin-bottom:10px; flex-wrap:wrap;">{tags}</div>'
        f'<div style="font-size:1rem; font-weight:600; color:#1A2E24; margin-bottom:6px; line-height:1.4;">'
        f'{"<span style=color:#2E9E6B;>●</span> " if is_core else ""}{h(row["title"])}</div>'
        f'<div style="font-size:0.85rem; color:#3D5347; line-height:1.5;">{h(row.get("summary", ""))[:300]}</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # Impact analysis expander
    with st.expander("影响分析", expanded=show_all):
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            st.markdown(f"**影响行业**: {h(row.get('impact_sectors', '—'))}")
        with sc2:
            il = str(row.get("impact_level", "中")).strip()
            st.markdown(f"**影响程度**: {'高' if il=='高' else '中' if il=='中' else '低'} {il}")
        with sc3:
            st.markdown(f"**时间维度**: {h(row.get('impact_timeline', '—'))}")

        st.markdown("---")
        ia1, ia2 = st.columns(2)
        with ia1:
            st.markdown("**合规影响**")
            st.caption(h(row.get("compliance_impact", "—")) if str(row.get("compliance_impact", "—")) != "—" else "暂无显著合规影响")
            st.markdown("**成本影响**")
            st.caption(h(row.get("cost_impact", "—")) if str(row.get("cost_impact", "—")) != "—" else "暂无显著成本影响")
        with ia2:
            st.markdown("**竞争格局影响**")
            st.caption(h(row.get("competition_impact", "—")) if str(row.get("competition_impact", "—")) != "—" else "暂无显著竞争格局影响")

        st.markdown("---")
        st.markdown("**行动建议**")
        actions = str(row.get("action_items", "—"))
        if actions and actions != "—":
            for act in actions.split("\\n"):
                act = act.strip()
                if act:
                    st.markdown(f"- {h(act)}")
        else:
            st.caption("暂无具体行动建议")

        link = row.get("source_url", row.get("link", ""))
        if link and str(link).startswith("http"):
            st.caption(f"来源: [{link}]({link})")

st.markdown("---")
st.caption(
    f"Green Wave | 数据来源: RSS 19个源 (Carbon Brief, ESG Today, FT, BloombergNEF, 中外对话等) | "
    f"最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M')} | 仅供德勤内部使用"
)
