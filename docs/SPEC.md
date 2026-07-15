# Green Wave — ESG 政策追踪与影响分析平台

**版本**: 2.1  
**目标用户**: 德勤中国香港 ESG 咨询部门  
**核心功能**: 多源 ESG 政策/新闻聚合 → LLM 结构化提取 → 影响分析 → 可视化展示

---

## 1. 项目架构

```
┌─────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                    │
│  app.py  ←  st.cache_data(ttl=300) ← data/esg_data.csv │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────┐
│                   Collector Pipeline                     │
│  collector/__init__.py (orchestrator)                    │
│    ├── rss_collector.py     (19 RSS feeds)              │
│    ├── gdelt_collector.py   (GDELT Project, disabled)   │
│    ├── newsapi_collector.py (NewsAPI, needs API key)     │
│    ├── ember_collector.py   (Ember Climate, disabled)   │
│    └── llm_extractor.py     (Groq + rule-based fallback)│
└─────────────────────────────────────────────────────────┘
```

### 数据流

```
RSS/GDELT/NewsAPI/Ember
       │
       ▼
  raw entries (list[dict])
       │
       ▼
  Dedup against existing CSV (by title[:80])
       │
       ▼
  LLM Extraction (Groq Llama 3.3 70B)  ──fail──→  Rule-based fallback
       │                                            (keyword matching)
       ▼
  Structured entry with 18 fields
       │
       ▼
  Merge with existing CSV → Sort by date DESC
       │
       ▼
  CSV Storage (data/esg_data.csv)
       │
       ▼
  Streamlit UI ← cache_data(ttl=300)
```

---

## 2. 数据模型

### CSV Schema (20 字段)

| 字段 | 类型 | 说明 | 示例 |
|------|------|------|------|
| `date` | date | 发布日期 | `2026-07-14` |
| `market` | str | 市场区域 | `🇨🇳 中国`, `🇪🇺 欧盟`, `🇸🇬 新加坡`, `🇺🇸 美国`, `🇯🇵 日本`, `🇬🇧 英国`, `🇦🇺 澳大利亚`, `🇮🇳 印度`, `🇧🇷 巴西`, `🇦🇪 阿联酋`, `🌐 全球` |
| `category` | str | 分类 | `政策法规`, `碳市场`, `转型金融`, `气候技术`, `新闻事件`, `风险披露` |
| `importance` | str | 重要性 | `高`, `中`, `低` |
| `industry` | str | 影响行业 | `金融`, `能源`, `制造`, `交通`, `ICT`, `保险`, `化工`, `农业`, `房地产`, `建筑`, `专业服务`, `有色金属`, `林业`, `消费`, `时尚`, `医药` |
| `title` | str | 标题 | |
| `summary` | str | 中文摘要 (≤300字) | |
| `content` | str | 原文内容 (≤2000字) | |
| `source_url` | str | 来源链接 | |
| `is_core` | str | 核心关注 | `是`, `否` |
| `impact_sectors` | str | 影响行业 (用 `/` 分隔) | `金融/能源/制造` |
| `impact_level` | str | 影响程度 | `高`, `中`, `低` |
| `impact_timeline` | str | 时间维度 | `短期`, `中期`, `长期` |
| `compliance_impact` | str | 合规影响分析 | |
| `cost_impact` | str | 成本与财务影响 | |
| `competition_impact` | str | 竞争格局影响 | |
| `action_items` | str | 行动建议 (用 `\n` 分隔) | |
| `_source` | str | 来源名称 | `Carbon Brief`, `ESG Today` |
| `_source_group` | str | 来源分组 | `媒体`, `新闻聚合`, `数据机构` |

---

## 3. 数据采集模块

### 3.1 RSS 采集器 (`rss_collector.py`)

**19 个 RSS 源**，按类别分组：

| 类别 | 源 | 市场 |
|------|-----|------|
| **ESG/气候新闻** | Carbon Brief, ESG Today, Edie, Climate Home News, Inside Climate News, The Guardian Environment, Sustainability Times, Earth.org | 🌐 全球 |
| **气候技术/能源** | PV Magazine, CleanTechnica, Solar Power World, Energy Storage News, Energy Monitor | 🌐 全球 |
| **政策研究** | Green Central Banking, FT Climate Capital, China Dialogue (中文) | 🌐/🇨🇳 |
| **绿色金融** | BloombergNEF, Responsible Investor, ImpactAlpha | 🌐 全球 |

每次采集每个源取 `max_per_source` 条（默认 4 条），约 50-80 条/次。

### 3.2 GDELT 采集器 (`gdelt_collector.py`)

- 数据源: GDELT Project Doc API (v2)
- 免费，无需 API Key
- 单次组合查询 `theme:"climate_change" OR theme:"carbon_emissions" OR ...`
- 支持 HTTP 代理配置
- 429 限时重试 (5s sleep)
- **默认关闭**，需设置 `ENABLE_GDELT=1`

### 3.3 NewsAPI 采集器 (`newsapi_collector.py`)

- 数据源: NewsAPI `/v2/everything`
- 免费版 100 次/天
- 11 组 ESG 关键词查询
- 支持 HTTP 代理
- **默认关闭**，需设置 `NEWSAPI_KEY`

### 3.4 Ember Climate 采集器 (`ember_collector.py`)

- 数据源: Ember Climate API
- 免费，无需 API Key
- 三个接口: 电力排放 / 碳价 / 风光发电
- 从中国 IP 直连 SSL 被阻断，需代理
- **默认关闭**，需设置 `ENABLE_EMBER=1`

### 3.5 LLM 提取器 (`llm_extractor.py`)

使用 Groq 平台的 Llama 3.3-70B 模型进行结构化信息抽取：

- 输入: 原始文章的 title + summary + content
- 输出: JSON 包含 11 个结构化字段
- 超时: 120s
- Temperature: 0.2 (高确定性)
- **降级策略**: 当 Groq 不可用 / 超时 / API Key 为空时，自动切换为基于关键词的规则提取

---

## 4. 前端应用 (`app.py`)

### 4.1 技术栈

- **Streamlit** — 快速搭建数据型 Web 应用
- **Pandas** — 数据处理与过滤
- **无状态后端** — 全部数据存储在 `data/esg_data.csv`

### 4.2 UI 布局

```
┌──────────────┬──────────────────────────────────────────┐
│  侧边栏        │  主内容区域                              │
│              │                                          │
│  GREEN WAVE  │  ESG 政策追踪         更新至 2026-07-14   │
│  ─────────── │  ─────────────────────────────────────── │
│  关键词搜索   │  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐       │
│  市场筛选     │  │总信息│ │高重要│ │核心  │ │覆盖  │       │
│  类别筛选     │  └─────┘ └─────┘ └─────┘ └─────┘       │
│  重要性筛选   │                                          │
│  行业筛选     │  ┌─────────────────────────────────┐     │
│              │  │ [高] 2026-07-14 🇨🇳 中国 政策法规  │     │
│  筛选结果 N条 │  │ 沪深北三大交易所正式发布ESG...     │     │
│  核心信息 M条  │  │ ▾ 影响分析                      │     │
│  ───────────  │  └─────────────────────────────────┘     │
│  数据采集      │                                          │
│  [立即采集]   │  ┌─────────────────────────────────┐     │
│  19 RSS 源    │  │ 更多卡片...                      │     │
│  采集频率     │  └─────────────────────────────────┘     │
│  ☐ 展开全部   │                                          │
└──────────────┴──────────────────────────────────────────┘
```

### 4.3 设计风格

- **品牌色**: `#2E9E6B` (Green Wave 绿) 为主色，搭配 `#1A2E24` 深绿黑
- **字体**: Inter (Google Fonts)
- **背景**: `#F7F9F8` 浅灰绿
- **卡片**: 白色背景，圆角 8px，1px 边框
- **核心卡片**: `#2E9E6B` 边框 + `#F4F9F6` 背景
- **重要性色标**: 高 `#D94A4A` / 中 `#E8A838` / 低 `#7A8F83`
- **背景水印**: "GREEN WAVE" 大字，14rem，4% 透明度

### 4.4 筛选功能

| 筛选器 | 类型 | 说明 |
|--------|------|------|
| 关键词 | text input | 搜索 title / summary / content / impact_sectors |
| 市场 | multi-select | 11 个市场，默认全部 |
| 类别 | multi-select | 6 个类别，默认全部 |
| 重要性 | slider | 高 / 中 / 低 |
| 行业 | multi-select | 15+ 行业，默认全部 |
| 排序 | auto | 重要性(高→低) → 日期(新→旧) |

### 4.5 影响分析展开面板

每条卡片可展开查看：

- **影响行业** / **影响程度** / **时间维度**
- **合规影响** — 具体到哪个法规/政策
- **成本影响** — 量化财务影响
- **竞争格局影响** — 谁受益/谁受损
- **行动建议** — 面向德勤客户的可操作建议
- **来源链接** — 跳转到原文

---

## 5. 演示版本 (`app_demo.py`)

内置 18 条示例数据，无需 API Key 即可展示 UI 和交互逻辑。适用于：

- 向客户演示产品概念
- 本地开发调试
- 无网络环境展示

---

## 6. 部署

### 6.1 本地运行

```bash
pip install -r requirements.txt

# 生产版本
streamlit run app.py

# 演示版本 (无需API Key)
streamlit run app_demo.py
```

### 6.2 环境变量 (可选)

```bash
export GROQ_API_KEY="gsk_xxx"           # LLM 提取 (推荐)
export NEWSAPI_KEY="xxx"                 # NewsAPI (可选)
export ENABLE_GDELT=1                    # GDELT (可选)
export ENABLE_EMBER=1                    # Ember (可选)
export HTTPS_PROXY="http://127.0.0.1:7890"  # 代理 (可选)
```

### 6.3 环境要求

- Python ≥ 3.10
- 依赖: `streamlit`, `pandas`, `feedparser`, `requests`, `groq`

### 6.4 首次使用

点击左侧「立即采集」按钮，系统自动从 19 个 RSS 源抓取 ESG 信息并通过 LLM 进行结构化提取。

### 6.5 数据规模

| 指标 | 数量 |
|------|------|
| 默认数据量 | ~118 条 |
| 每次采集新增 | 50-80 条 |
| 覆盖市场 | 11 个 |
| 数据来源 | 19 RSS + 3 备用 API |
| 日期范围 | 近期 3-4 个月 |

---

## 7. 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.1 | 2026-07 | 数据扩充至 118 条，覆盖 11 个市场；导入 `generate_data.py` 快速生成方案 |
| 2.0 | 2026-07 | 全新 UI 设计：品牌化界面、卡片式布局、影响分析展开面板、背景水印、19 RSS 源 |
| 1.0 | 2026-06 | 初始版本：基本数据采集 + 简单列表展示 |

## 8. 未来规划

- [ ] 定时自动采集（cron job 或 Streamlit scheduling）
- [ ] 数据趋势图表（按时间/类别/市场的统计）
- [ ] 邮件摘要推送
- [ ] PDF / Excel 报告导出
- [ ] 多语言支持（英文界面）
- [ ] 从 CSV 迁移到 SQLite 数据库
- [ ] 接入更多免费数据源（UNFCCC、World Bank API）
