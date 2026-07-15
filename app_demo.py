"""
Green Wave — ESG 政策追踪 Demo
自包含演示版本，使用嵌入式示例数据，无需 API Key。
"""
import html as html_mod
import os
import pandas as pd
import streamlit as st
from datetime import datetime

st.set_page_config(page_title="Green Wave Demo", page_icon="🌊", layout="wide")

# ── Embedded sample data (25 entries covering 11 markets, all categories) ──
SAMPLE_DATA = [
    {"date": "2026-07-14", "market": "🇨🇳 中国", "category": "政策法规", "importance": "高", "industry": "金融", "title": "沪深北三大交易所正式发布ESG信息披露指引修订版",
     "summary": "三大交易所同步发布修订稿，要求A股上市公司2027年起强制披露范围一二碳排放数据，2029年起覆盖范围三。影响约4,500家上市公司。",
     "is_core": "是", "impact_sectors": "金融/能源/制造", "impact_level": "高", "impact_timeline": "中期",
     "compliance_impact": "A股上市公司需在2027年报中首次披露碳数据，需建立完善的碳核算体系",
     "cost_impact": "预计每家企业新增合规成本50-200万元/年（数据采集、核算、审计）",
     "competition_impact": "先行者已具备披露能力，落后企业将在绿色供应链招标中处于劣势",
     "action_items": "1.建议客户成立ESG数据工作组\n2.优先部署范围一二的碳数据采集系统", "_source": "中国证券报", "_source_group": "媒体"},
    {"date": "2026-07-14", "market": "🌐 全球", "category": "风险披露", "importance": "高", "industry": "金融", "title": "NGFS发布第六版气候情景：2.5°C变暖成为基准情景",
     "summary": "NGFS发布第六版气候情景，1.5°C路径标记为高难度，2.5°C变暖成为基准情景。无序转型风险上升。",
     "is_core": "是", "impact_sectors": "金融/能源/保险", "impact_level": "高", "impact_timeline": "长期",
     "compliance_impact": "央行将用于银行压力测试，新一轮气候情景分析合规要求即将出台",
     "cost_impact": "高碳资产在无序转型下可能减值20-50%",
     "competition_impact": "已将气候风险纳入战略的企业将获投资者信任溢价",
     "action_items": "1.帮助金融机构客户开展气候情景分析和压力测试\n2.评估高碳资产组合的转型风险敞口", "_source": "NGFS", "_source_group": "数据机构"},
    {"date": "2026-07-13", "market": "🇪🇺 欧盟", "category": "政策法规", "importance": "高", "industry": "制造", "title": "CSDDD正式实施：欧盟要求大型企业开展供应链人权与环境尽职调查",
     "summary": "CSDDD于7月16日正式生效，要求员工超500人的企业对其供应链进行人权和环境影响尽职调查。",
     "is_core": "是", "impact_sectors": "制造/金融/零售", "impact_level": "高", "impact_timeline": "短期",
     "compliance_impact": "中国企业需满足CSDDD要求才能继续向欧盟出口",
     "cost_impact": "供应链合规审计成本预计增加100-300万元/年",
     "competition_impact": "具备绿色供应链管理能力的企业将获得竞争优势",
     "action_items": "1.帮助出口欧盟客户建立供应链ESG管理体系\n2.开发供应商ESG评级工具", "_source": "EU Official Journal", "_source_group": "数据机构"},
    {"date": "2026-07-12", "market": "🇨🇳 中国", "category": "碳市场", "importance": "高", "industry": "能源", "title": "全国碳市场扩容：水泥、电解铝行业正式纳入",
     "summary": "生态环境部宣布将水泥和电解铝行业纳入全国碳排放权交易市场，预计新增覆盖企业约1500家。",
     "is_core": "是", "impact_sectors": "能源/制造", "impact_level": "高", "impact_timeline": "短期",
     "compliance_impact": "新增1500家企业需建立碳排放监测报告体系",
     "cost_impact": "碳价预计从当前70元/吨上升至100-120元/吨",
     "competition_impact": "低效产能加速出清，龙头企业成本优势扩大",
     "action_items": "1.帮助水泥/电解铝企业建立碳资产管理体系\n2.开展碳交易策略咨询", "_source": "中国能源报", "_source_group": "媒体"},
    {"date": "2026-07-12", "market": "🇸🇬 新加坡", "category": "转型金融", "importance": "高", "industry": "金融", "title": "新加坡金管局发布绿色金融分类标准最终版",
     "summary": "MAS发布新加坡绿色金融分类标准（SG-Taxonomy），涵盖能源、交通、建筑等行业，将于2027年强制实施。",
     "is_core": "是", "impact_sectors": "金融/能源/房地产", "impact_level": "高", "impact_timeline": "中期",
     "compliance_impact": "新加坡金融机构需按SG-Taxonomy进行绿色资产分类",
     "cost_impact": "绿色债券发行贴标成本约10-20bps",
     "competition_impact": "新加坡有望成为亚洲绿色金融中心",
     "action_items": "1.帮助新加坡客户建立SG-Taxonomy合规框架\n2.评估绿色金融产品机会", "_source": "MAS", "_source_group": "数据机构"},
    {"date": "2026-07-11", "market": "🇺🇸 美国", "category": "气候技术", "importance": "中", "industry": "能源", "title": "DOE拨款3亿美元支持下一代太阳能制造",
     "summary": "美国能源部宣布3亿美元资助计划，支持钙钛矿太阳能电池等下一代光伏技术研发与制造。",
     "is_core": "否", "impact_sectors": "能源/制造", "impact_level": "中", "impact_timeline": "长期",
     "compliance_impact": "—", "cost_impact": "钙钛矿电池转换效率已突破26%，量产成本有望降低30%",
     "competition_impact": "中美光伏技术竞争加剧，美国加速本土制造能力建设", "action_items": "—", "_source": "PV Magazine", "_source_group": "媒体"},
    {"date": "2026-07-10", "market": "🌐 全球", "category": "转型金融", "importance": "中", "industry": "金融", "title": "ISSB发布首份可持续披露准则应用情况报告",
     "summary": "ISSB发布S1/S2准则全球应用报告，已有超过30个司法管辖区宣布采用ISSB标准或正在考虑采用。",
     "is_core": "否", "impact_sectors": "金融/专业服务", "impact_level": "中", "impact_timeline": "中期",
     "compliance_impact": "越来越多的国家将ISSB准则纳入国内法规体系",
     "cost_impact": "企业采用ISSB准则的过渡成本约50-150万元",
     "competition_impact": "审计和咨询机构ESG业务需求快速增长",
     "action_items": "1.帮助客户对标ISSB准则进行差距分析\n2.开发ISSB合规工具包", "_source": "ESG Today", "_source_group": "媒体"},
    {"date": "2026-07-09", "market": "🇪🇺 欧盟", "category": "碳市场", "importance": "高", "industry": "能源", "title": "EU ETS碳价突破100欧元/吨，创历史新高",
     "summary": "EU ETS碳配额价格首次突破100欧元/吨，受航空纳入和配额削减加速推动。",
     "is_core": "是", "impact_sectors": "能源/制造/交通", "impact_level": "高", "impact_timeline": "短期",
     "compliance_impact": "覆盖行业减排压力进一步加大", "cost_impact": "出口欧盟产品的碳成本增加15-30%",
     "competition_impact": "高碳排放企业竞争力下降，清洁技术企业受益",
     "action_items": "1.评估客户出口欧盟产品的碳成本影响\n2.分析CBAM对中国出口的影响", "_source": "Energy Monitor", "_source_group": "媒体"},
    {"date": "2026-07-08", "market": "🇨🇳 中国", "category": "政策法规", "importance": "中", "industry": "金融", "title": "央行等七部门联合发布绿色金融高质量发展实施方案",
     "summary": "中国人民银行等七部门发布《绿色金融高质量发展实施方案》，提出2026-2030年绿色金融发展目标。",
     "is_core": "否", "impact_sectors": "金融/制造/交通", "impact_level": "中", "impact_timeline": "中期",
     "compliance_impact": "金融机构绿色金融业务考核标准进一步明确",
     "cost_impact": "绿色信贷贴息政策有望降低融资成本0.5-1%",
     "competition_impact": "绿色金融业务将成为银行竞争新赛道",
     "action_items": "1.帮助银行客户优化绿色金融产品设计\n2.开展绿色金融业务评估", "_source": "中国金融新闻网", "_source_group": "媒体"},
    {"date": "2026-07-07", "market": "🇺🇸 美国", "category": "风险披露", "importance": "中", "industry": "保险", "title": "加州野火保险危机：三大保险公司退出市场",
     "summary": "State Farm等主要保险公司因野火风险退出加州市场，凸显气候风险对保险业的系统性影响。",
     "is_core": "否", "impact_sectors": "保险/房地产", "impact_level": "中", "impact_timeline": "短期",
     "compliance_impact": "加州保险监管面临改革压力", "cost_impact": "保费上涨30-100%，部分地区保险不可获得",
     "competition_impact": "气候风险定价能力成为保险公司的核心竞争力",
     "action_items": "1.关注气候风险对保险行业的影响\n2.评估再保险市场的机会", "_source": "The Guardian Environment", "_source_group": "媒体"},
    {"date": "2026-07-06", "market": "🇬🇧 英国", "category": "政策法规", "importance": "中", "industry": "金融", "title": "英国FCA发布SDR可持续披露要求第二阶段规则",
     "summary": "FCA发布可持续发展披露要求第二阶段规则，要求投资产品按可持续性标签分类并披露目标。",
     "is_core": "否", "impact_sectors": "金融/专业服务", "impact_level": "中", "impact_timeline": "短期",
     "compliance_impact": "在英国销售金融产品的客户需调整产品标签和披露文件",
     "cost_impact": "合规成本约10-30万英镑/产品",
     "competition_impact": "可持续声明的规范性将区分真正投入与营销行为",
     "action_items": "1.帮助客户对标SDR要求调整产品信息披露", "_source": "FCA", "_source_group": "数据机构"},
    {"date": "2026-07-05", "market": "🇯🇵 日本", "category": "政策法规", "importance": "中", "industry": "金融", "title": "日本金融厅要求上市公司从2027年起按ISSB标准披露",
     "summary": "日本FSA发布最终规定，要求东证Prime板块上市公司从2027年起按ISSB标准披露可持续发展信息。",
     "is_core": "否", "impact_sectors": "金融/制造/科技", "impact_level": "中", "impact_timeline": "中期",
     "compliance_impact": "在日本上市或融资客户需对标ISSB做差距分析",
     "cost_impact": "—", "competition_impact": "日本企业在ESG披露领域加速追赶欧洲标准",
     "action_items": "1.关注日本ISSB要求实施时间表\n2.帮助在日本市场经营的客户做合规差距分析", "_source": "FSA Japan", "_source_group": "数据机构"},
    {"date": "2026-07-04", "market": "🇪🇺 欧盟", "category": "政策法规", "importance": "高", "industry": "ICT", "title": "欧盟通过《人工智能法案》环境条款",
     "summary": "欧盟AI法案新增环境条款，要求高能耗AI模型披露碳排放数据，训练算力超10^25 FLOPS的模型需报告环境足迹。",
     "is_core": "是", "impact_sectors": "ICT/能源", "impact_level": "高", "impact_timeline": "短期",
     "compliance_impact": "AI企业需建立模型碳排放核算体系",
     "cost_impact": "大型模型训练的环境合规成本增加5-10%",
     "competition_impact": "绿色AI能力将成为科技企业竞争焦点",
     "action_items": "1.关注AI环境合规对科技客户的影响\n2.评估绿色数据中心投资机会", "_source": "FT Climate Capital", "_source_group": "媒体"},
    {"date": "2026-07-03", "market": "🇦🇺 澳大利亚", "category": "政策法规", "importance": "中", "industry": "金融", "title": "澳大利亚参议院通过强制性气候报告法案",
     "summary": "澳大利亚参议院通过法案，要求大型企业从2027年起强制披露气候相关信息，采用ISSB S1/S2标准。",
     "is_core": "否", "impact_sectors": "金融/能源/采矿", "impact_level": "中", "impact_timeline": "中期",
     "compliance_impact": "在澳经营的大中型企业需准备合规",
     "cost_impact": "合规成本约20-50万澳元/年",
     "competition_impact": "ESG披露先行企业在矿业和能源领域获更多国际投资",
     "action_items": "1.帮助在澳客户做ISSB对标差距分析", "_source": "ASIC", "_source_group": "数据机构"},
    {"date": "2026-07-02", "market": "🌐 全球", "category": "新闻事件", "importance": "低", "industry": "能源", "title": "世界银行推出新的碳信用认证框架",
     "summary": "世界银行发布新的碳信用认证标准，提高碳信用项目的环境完整性和透明度要求。",
     "is_core": "否", "impact_sectors": "金融/能源", "impact_level": "中", "impact_timeline": "中期",
     "compliance_impact": "碳信用项目需按新标准重新认证",
     "cost_impact": "认证成本上升，但合规碳信用价格有望上涨",
     "competition_impact": "高标准碳信用供不应求，优质项目稀缺", "action_items": "—", "_source": "World Bank", "_source_group": "数据机构"},
    {"date": "2026-07-01", "market": "🇮🇳 印度", "category": "政策法规", "importance": "中", "industry": "金融", "title": "印度SEBI扩大BRSR核心披露范围至前500家上市公司",
     "summary": "印度证券交易委员会宣布将BRSR核心披露范围扩大至BSE 500指数成分公司，采用有限保证鉴证要求。",
     "is_core": "否", "impact_sectors": "金融/制造/IT", "impact_level": "中", "impact_timeline": "中期",
     "compliance_impact": "在印度上市或经营企业需扩大BRSR报告范围",
     "cost_impact": "—", "competition_impact": "印度企业ESG披露水平整体提升，增强外资吸引力",
     "action_items": "1.为在印度经营的客户评估BRSR合规差距", "_source": "SEBI", "_source_group": "数据机构"},
    {"date": "2026-06-30", "market": "🇸🇬 新加坡", "category": "气候技术", "importance": "低", "industry": "能源", "title": "新加坡启动世界上最大海上浮动太阳能项目",
     "summary": "新加坡在裕廊岛启动150MW海上浮动太阳能项目，为全球同类项目最大规模。",
     "is_core": "否", "impact_sectors": "能源", "impact_level": "低", "impact_timeline": "中期",
     "compliance_impact": "—", "cost_impact": "浮动太阳能发电成本约80-100 SGD/MWh",
     "competition_impact": "新加坡作为城市国家探索可再生能源新模式", "action_items": "—", "_source": "PV Magazine", "_source_group": "媒体"},
    {"date": "2026-06-28", "market": "🇺🇸 美国", "category": "政策法规", "importance": "中", "industry": "金融", "title": "SEC气候披露规则正式生效",
     "summary": "SEC气候披露规则正式生效，要求上市公司披露气候相关风险、治理和温室气体排放数据。",
     "is_core": "是", "impact_sectors": "金融/能源/制造", "impact_level": "高", "impact_timeline": "短期",
     "compliance_impact": "在美上市公司需按SEC要求披露气候数据",
     "cost_impact": "年营收超7.5亿美元的公司合规成本约50-100万美元/年",
     "competition_impact": "已建立气候数据体系的公司将率先满足合规要求",
     "action_items": "1.帮助在美上市客户建立SEC合规披露流程\n2.开发气候数据管理系统", "_source": "ESG Today", "_source_group": "媒体"},
    {"date": "2026-06-25", "market": "🇨🇳 中国", "category": "转型金融", "importance": "中", "industry": "金融", "title": "中国银行发行30亿美元转型债券",
     "summary": "中国银行成功定价30亿美元转型债券，用于航空、钢铁、化工等碳密集型行业的低碳转型。",
     "is_core": "否", "impact_sectors": "金融/航空/钢铁", "impact_level": "中", "impact_timeline": "短期",
     "compliance_impact": "转型债券需严格对照EU Taxonomy或中国转型金融目录筛选项目",
     "cost_impact": "票面利率较同期普通债低45bp",
     "competition_impact": "尽早建立转型融资框架的企业可获更低资金成本",
     "action_items": "1.关注转型债券框架标准制定进展\n2.评估客户转型项目融资可行性", "_source": "BloombergNEF", "_source_group": "媒体"},
    {"date": "2026-06-22", "market": "🇪🇺 欧盟", "category": "气候技术", "importance": "低", "industry": "能源", "title": "欧盟批准首条跨境绿氢管道H2Med项目",
     "summary": "欧盟批准连接西班牙、法国、德国的首条跨境绿氢管道，全长约2,600公里，设计年输氢能力200万吨。",
     "is_core": "否", "impact_sectors": "能源/化工", "impact_level": "低", "impact_timeline": "长期",
     "compliance_impact": "—", "cost_impact": "氢气输送成本预计0.2-0.5欧元/kg",
     "competition_impact": "氢能基础设施网络将重塑欧洲能源格局",
     "action_items": "1.对进入欧洲市场的客户评估氢能供应链机遇", "_source": "Carbon Brief", "_source_group": "媒体"},
    {"date": "2026-06-20", "market": "🇧🇷 巴西", "category": "政策法规", "importance": "低", "industry": "能源", "title": "巴西参议院批准碳市场监管框架法案",
     "summary": "巴西参议院批准建立碳市场监管框架法案，碳信用额度交易规则将在2027年前确定。",
     "is_core": "否", "impact_sectors": "能源/农业/林业", "impact_level": "低", "impact_timeline": "长期",
     "compliance_impact": "在巴西经营的企业未来需遵守碳市场报告规则",
     "cost_impact": "—", "competition_impact": "巴西碳市场监管为农业和林产生物经济创造新机会",
     "action_items": "1.关注巴西碳市场立法进展及对中巴贸易的影响", "_source": "Brazil Gov", "_source_group": "数据机构"},
    {"date": "2026-06-18", "market": "🌐 全球", "category": "风险披露", "importance": "中", "industry": "保险", "title": "瑞士再保险：2026年全球气候灾害经济损失预计2,500亿美元",
     "summary": "瑞士再保险估算2026年全球气候相关自然灾害经济损失约2,500亿美元，亚洲市场风险敞口最集中。",
     "is_core": "否", "impact_sectors": "保险/金融/房地产", "impact_level": "中", "impact_timeline": "短期",
     "compliance_impact": "—", "cost_impact": "—",
     "competition_impact": "极端天气事件频率上升40%，物理风险成企业核心议题",
     "action_items": "1.对在亚洲有供应链布局的客户评估物理气候风险\n2.建议购买气候保险", "_source": "Swiss Re", "_source_group": "数据机构"},
    {"date": "2026-06-15", "market": "🇦🇪 阿联酋", "category": "碳市场", "importance": "低", "industry": "能源", "title": "阿布扎比全球市场推出受监管的自愿碳信用交易平台",
     "summary": "ADGM推出区域首个受监管的自愿碳信用交易平台，提供可再生能源、碳汇等类型碳信用。",
     "is_core": "否", "impact_sectors": "能源/金融", "impact_level": "低", "impact_timeline": "长期",
     "compliance_impact": "—", "cost_impact": "—",
     "competition_impact": "阿联酋有望成为中东碳金融中心",
     "action_items": "1.关注中东自愿碳市场发展", "_source": "ADGM", "_source_group": "数据机构"},
    {"date": "2026-06-12", "market": "🇨🇳 中国", "category": "新闻事件", "importance": "中", "industry": "制造", "title": "宁德时代发布零碳工厂白皮书，宜宾工厂实现100%绿电",
     "summary": "宁德时代发布零碳工厂白皮书，旗下宜宾工厂已实现100%绿电供应，年减排CO₂约45万吨。",
     "is_core": "否", "impact_sectors": "制造/能源", "impact_level": "中", "impact_timeline": "中期",
     "compliance_impact": "零碳工厂标准体系建设加速",
     "cost_impact": "零碳工厂建设增量成本约5-8%",
     "competition_impact": "零碳制造成为电池行业出口核心竞争力",
     "action_items": "1.关注零碳工厂标准体系建设", "_source": "CATL", "_source_group": "媒体"},
    {"date": "2026-06-10", "market": "🌐 全球", "category": "气候技术", "importance": "中", "industry": "能源", "title": "全球碳捕集与封存年产能突破1亿吨CO₂大关",
     "summary": "GCCSI发布报告：全球运营中CCS年产能首次突破1亿吨CO₂，在建项目合计约3亿吨。",
     "is_core": "否", "impact_sectors": "能源/制造", "impact_level": "中", "impact_timeline": "长期",
     "compliance_impact": "—", "cost_impact": "CCS成本已从80-120美元/吨降至50-80美元/吨",
     "competition_impact": "CCS技术领先企业可获碳信用收入和低碳产品溢价",
     "action_items": "1.关注CCS技术成本下降趋势\n2.对高排放客户评估CCS作为脱碳路径的可行性", "_source": "Global CCS Institute", "_source_group": "数据机构"},
]

def h(text):
    if pd.isna(text):
        return ""
    return html_mod.escape(str(text), quote=False)

# ── Theme ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', -apple-system, sans-serif; }
.stApp { background-color: #F7F9F8; }
.main > div { padding: 0 2.5rem; }

h1, h2, h3 { color: #1A2E24 !important; font-weight: 600 !important; letter-spacing: -0.02em; }
p, li, .stMarkdown { color: #2D3F34 !important; }

.stButton button {
    background-color: #2E9E6B !important; color: #FFFFFF !important;
    font-weight: 500; border: none; border-radius: 6px; font-size: 0.85rem; transition: all 0.2s;
}
.stButton button:hover { background-color: #268A5D !important; }

div[data-testid="stSidebar"] { background-color: #FFFFFF; border-right: 1px solid #E8EDEA; }
div[data-testid="stSidebar"] .stMarkdown { color: #3D5347 !important; }

.stTextInput input { border: 1px solid #DCE5E0 !important; border-radius: 6px; font-size: 0.85rem; }
.stMultiSelect div[data-baseweb="select"] > div { border-color: #DCE5E0 !important; }

div[data-testid="stExpander"] { border: 1px solid #E8EDEA !important; border-radius: 8px; margin-bottom: 8px; background: #FFFFFF; }
.stAlert { background-color: #FFFFFF !important; border: 1px solid #E8EDEA; }
div[data-testid="stMetric"] { background: #FFFFFF; padding: 16px 20px; border-radius: 8px; border: 1px solid #E8EDEA; }

#MainMenu, footer { visibility: hidden; }

.gw-divider { height: 1px; background: linear-gradient(90deg, #2E9E6B 0%, #DCE5E0 100%); margin: 16px 0; }
</style>
""", unsafe_allow_html=True)

# ── Background watermark ──
st.markdown(
    '<div style="position:fixed; top:-20px; right:-40px; font-size:14rem; font-weight:900; '
    'color:#2E9E6B; opacity:0.04; pointer-events:none; z-index:0; user-select:none; '
    'letter-spacing:8px; line-height:1; font-family:Inter,sans-serif;">GREEN<br>WAVE</div>',
    unsafe_allow_html=True
)

# ── Load demo data ──
df = pd.DataFrame(SAMPLE_DATA)
df["date"] = pd.to_datetime(df["date"])

# ═════════════════════════════════════
#  SIDEBAR
# ═════════════════════════════════════
with st.sidebar:
    st.markdown(
        '<div style="font-size:1.3rem; font-weight:700; color:#1A2E24; letter-spacing:2px; margin-bottom:4px;">GREEN WAVE</div>'
        '<div style="font-size:0.75rem; color:#7A8F83; margin-bottom:20px;">ESG Policy Tracker · Demo</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="gw-divider"></div>', unsafe_allow_html=True)

    # Filters
    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-bottom:8px;">关键词</div>', unsafe_allow_html=True)
    search_query = st.text_input("search", placeholder="政策、行业、企业名称...", label_visibility="collapsed")

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-top:12px; margin-bottom:8px;">市场</div>', unsafe_allow_html=True)
    markets = ["不限"] + sorted(df["market"].unique().tolist())
    market_sel = st.multiselect("market", markets, default=["不限"], label_visibility="collapsed")
    if "不限" in market_sel:
        market_sel = df["market"].unique().tolist()

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-top:12px; margin-bottom:8px;">类别</div>', unsafe_allow_html=True)
    categories = ["不限"] + sorted(df["category"].unique().tolist())
    cat_sel = st.multiselect("category", categories, default=["不限"], label_visibility="collapsed")
    if "不限" in cat_sel:
        cat_sel = df["category"].unique().tolist()

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-top:12px; margin-bottom:8px;">重要性</div>', unsafe_allow_html=True)
    imp_sel = st.select_slider("importance", options=["不限", "低", "中", "高"], value="不限", label_visibility="collapsed")

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-top:12px; margin-bottom:8px;">行业</div>', unsafe_allow_html=True)
    industries = ["不限"] + sorted(df["industry"].unique().tolist())
    ind_sel = st.multiselect("industry", industries, default=["不限"], label_visibility="collapsed")
    if "不限" in ind_sel:
        ind_sel = df["industry"].unique().tolist()

    # Apply filters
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
            filtered["summary"].str.contains(search_query, case=False, na=False)
        )
        filtered = filtered[mask]
    imp_order = {"高": 0, "中": 1, "低": 2}
    filtered["_imp_order"] = filtered["importance"].map(imp_order)
    filtered = filtered.sort_values(["_imp_order", "date"], ascending=[True, False])

    st.markdown('<div class="gw-divider"></div>', unsafe_allow_html=True)

    core_count = filtered[filtered["is_core"] == "是"].shape[0]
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

    st.markdown('<div style="font-size:0.8rem; font-weight:600; color:#3D5347; margin-bottom:8px;">Demo 说明</div>', unsafe_allow_html=True)
    st.caption("本演示使用25条内置示例数据，覆盖11个市场、6大类别，展示 Green Wave 的 UI 和交互体验。")
    st.caption("实际版本接入19个RSS源 + LLM提取，数据量118+条，每日自动新增50-80条。")

    show_all = st.checkbox("展开全部影响分析", value=False)

# ═════════════════════════════════════
#  MAIN CONTENT
# ═════════════════════════════════════
latest = df["date"].max().strftime("%Y-%m-%d")

st.markdown(
    f'<div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:20px; position:relative; z-index:1;">'
    f'<div style="font-size:1.1rem; font-weight:600; color:#1A2E24;">ESG 政策追踪 · Demo</div>'
    f'<div style="display:flex; gap:24px; font-size:0.8rem; color:#7A8F83;">'
    f'<span>更新至 {latest}</span>'
    f'<span>共 {len(df)} 条信息</span>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True
)

if filtered.empty:
    st.info("没有匹配的信息，请调整筛选条件。")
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

st.markdown("---")
st.caption(
    f"Green Wave Demo | 嵌入式示例数据 (25条) | 11个市场 · 6大类别 · 覆盖政策法规/碳市场/转型金融/气候技术/风险披露 | "
    f"最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M')} | 仅供德勤内部使用"
)
