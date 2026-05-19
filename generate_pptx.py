"""
生成PPTX分析报告
"""
import json
import os
import pandas as pd
import numpy as np
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.chart import XL_CHART_TYPE

data_dir = "c:/Users/86176/WorkBuddy/stock_data"
output_dir = "c:/Users/86176/WorkBuddy/reports"

# 加载数据
with open(f"{output_dir}/analysis_data.json", 'r', encoding='utf-8') as f:
    data = json.load(f)

today_str = data['report_date']
indices = data['index_analysis']

# 颜色
DARK_BLUE = RGBColor(0x1A, 0x23, 0x7E)
MEDIUM_BLUE = RGBColor(0x39, 0x49, 0xAB)
LIGHT_BLUE = RGBColor(0xE8, 0xEA, 0xF6)
RED = RGBColor(0xE7, 0x4C, 0x3C)
GREEN = RGBColor(0x27, 0xAE, 0x60)
ORANGE = RGBColor(0xE6, 0x7E, 0x22)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x2C, 0x3E, 0x50)
GRAY = RGBColor(0x95, 0xA5, 0xA6)

def change_color(val):
    try:
        if float(val) > 0: return RED
        if float(val) < 0: return GREEN
    except: pass
    return BLACK

def add_slide_bg(slide, color=WHITE):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def set_slide_title(slide, title_text, subtitle_text=None):
    # Title
    txBox = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.6))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = DARK_BLUE
    
    # Underline
    line = slide.shapes.add_shape(
        1, Inches(0.5), Inches(0.95), Inches(2), Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = MEDIUM_BLUE
    line.line.fill.background()
    
    if subtitle_text:
        txBox2 = slide.shapes.add_textbox(Inches(0.5), Inches(1.0), Inches(9), Inches(0.4))
        tf2 = txBox2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = subtitle_text
        p2.font.size = Pt(12)
        p2.font.color.rgb = GRAY

def add_text_card(slide, left, top, width, height, title, items, bg_color=None):
    if bg_color is None:
        bg_color = RGBColor(0xF8, 0xF9, 0xFA)
    
    shape = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = RGBColor(0xE0, 0xE0, 0xE0)
    shape.line.width = Pt(1)
    
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.15)
    tf.margin_right = Inches(0.15)
    tf.margin_top = Inches(0.1)
    
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = MEDIUM_BLUE
    
    for item in items:
        p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(9)
        p.font.color.rgb = BLACK
        p.space_after = Pt(2)

def add_table(slide, left, top, width, height, headers, rows, font_size=9):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), 
                                         Inches(left), Inches(top), 
                                         Inches(width), Inches(height))
    table = table_shape.table
    
    # Headers
    for j, header in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = header
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.size = Pt(font_size)
            paragraph.font.bold = True
            paragraph.font.color.rgb = WHITE
            paragraph.alignment = PP_ALIGN.CENTER
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK_BLUE
    
    # Data rows
    for i, row_data in enumerate(rows):
        for j, val in enumerate(row_data):
            cell = table.cell(i + 1, j)
            cell.text = str(val)
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(font_size - 1)
                paragraph.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
                # Color numbers
                if j >= 2:  # number columns
                    try:
                        v = float(str(val).replace('%', '').replace('+', ''))
                        if v > 0:
                            paragraph.font.color.rgb = RED
                        elif v < 0:
                            paragraph.font.color.rgb = GREEN
                    except:
                        pass
            if i % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_BLUE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ==========================================
# Slide 1: 封面
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
add_slide_bg(slide, DARK_BLUE)

txBox = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(11), Inches(2))
tf = txBox.text_frame
p = tf.paragraphs[0]
p.text = "A股市场全面分析报告"
p.font.size = Pt(40)
p.font.bold = True
p.font.color.rgb = WHITE
p.alignment = PP_ALIGN.CENTER

txBox2 = slide.shapes.add_textbox(Inches(1), Inches(3), Inches(11), Inches(1))
tf2 = txBox2.text_frame
p2 = tf2.paragraphs[0]
p2.text = f"报告日期: {today_str}"
p2.font.size = Pt(18)
p2.font.color.rgb = RGBColor(0xB0, 0xBE, 0xC5)
p2.alignment = PP_ALIGN.CENTER

txBox3 = slide.shapes.add_textbox(Inches(1), Inches(4), Inches(11), Inches(1.5))
tf3 = txBox3.text_frame
contents = [
    "一、大盘指数分析",
    "二、技术指标分析",
    "三、板块分析",
    "四、个股涨跌幅分析",
    "五、科技股专题分析",
    "六、资金流向分析",
    "七、市场热点概念",
    "八、投资策略建议"
]
for item in contents:
    p = tf3.add_paragraph()
    p.text = item
    p.font.size = Pt(14)
    p.font.color.rgb = RGBColor(0xCF, 0xD8, 0xDC)
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(8)

txBox4 = slide.shapes.add_textbox(Inches(1), Inches(6.5), Inches(11), Inches(0.5))
tf4 = txBox4.text_frame
p4 = tf4.paragraphs[0]
p4.text = "数据来源: 东方财富 | 分析工具: Python + AKShare | 仅供研究参考"
p4.font.size = Pt(10)
p4.font.color.rgb = RGBColor(0x78, 0x90, 0x9C)
p4.alignment = PP_ALIGN.CENTER

# ==========================================
# Slide 2: 大盘指数概览
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "一、大盘指数概览", f"数据截止: {today_str}")

# 指数卡片
idx_names = ['上证指数', '深证成指', '创业板指', '科创50', '沪深300', '中证500']
for col, idx_name in enumerate(idx_names[:6]):
    if idx_name not in indices:
        continue
    info = indices[idx_name]
    left = 0.5 + col * 2.1
    
    items = [
        f"收盘: {float(info['收盘']):.2f}",
        f"年初至今: {float(info['年初至今涨跌幅']):+.2f}%",
        f"近30日: {float(info['近30日涨跌幅']):+.2f}%",
        f"最大回撤: {float(info['最大回撤']):.2f}%",
        f"波动率: {float(info['年化波动率']):.2f}%",
        f"夏普比率: {float(info['夏普比率']):.2f}",
        f"信号: {info['信号']} (评分{info['综合评分']})"
    ]
    add_text_card(slide, left, 1.5, 2.0, 2.5, idx_name, items)

# ==========================================
# Slide 3: 技术指标分析
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "二、技术指标分析", "各指数多维度技术指标概览")

headers = ['指数', '均线形态', 'RSI', 'MACD', 'KDJ(K/D/J)', '布林带', '量比', '信号']
rows = []
for idx_name in idx_names:
    if idx_name not in indices:
        continue
    info = indices[idx_name]
    kdj = f"{float(info['K']):.0f}/{float(info['D']):.0f}/{float(info['J']):.0f}"
    bb = f"{float(info['布林上轨']):.0f}/{float(info['布林中轨']):.0f}/{float(info['布林下轨']):.0f}"
    rows.append([
        idx_name, info['均线形态'], f"{float(info['RSI']):.1f}", 
        info['MACD状态'], kdj, bb,
        f"{float(info['量比']):.2f}", info['信号']
    ])

add_table(slide, 0.5, 1.5, 12, 3.5, headers, rows, font_size=10)

# 技术说明
txBox = slide.shapes.add_textbox(Inches(0.5), Inches(5.5), Inches(12), Inches(1.5))
tf = txBox.text_frame
tf.word_wrap = True
notes = [
    "RSI(14): >70 超买 / <30 超卖 | MACD: 金叉看涨 / 死叉看跌",
    "布林带: 价格接近上轨超买 / 接近下轨超卖 | 量比: >1.5放量 / <0.5缩量",
    "KDJ: J线>100超买 / J线<0超卖 | 均线多头排列 → 上升趋势"
]
for note in notes:
    p = tf.add_paragraph()
    p.text = note
    p.font.size = Pt(9)
    p.font.color.rgb = GRAY

# ==========================================
# Slide 4: 板块分析
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "三、板块分析")

# 左: 涨幅前10
headers1 = ['#', '板块', '涨跌幅']
rows1 = []
for i, s in enumerate(data['sector_top10'][:10]):
    rows1.append([str(i+1), s['板块'], f"{float(s['涨跌幅']):+.2f}%"])
add_table(slide, 0.5, 1.5, 5.5, 4.5, headers1, rows1)

# 右: 跌幅前10
headers2 = ['#', '板块', '涨跌幅']
rows2 = []
for i, s in enumerate(data['sector_bottom10'][:10]):
    rows2.append([str(i+1), s['板块'], f"{float(s['涨跌幅']):+.2f}%"])
add_table(slide, 6.5, 1.5, 5.5, 4.5, headers2, rows2)

# ==========================================
# Slide 5: 个股涨跌幅分析
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "四、个股涨跌幅分析")

stats = data['stock_stats']

# 统计卡片
stat_items = [
    f"总数: {stats['总数']}",
    f"上涨: {stats['上涨']} ({stats['上涨比例']:.1f}%)",
    f"下跌: {stats['下跌']} ({(stats['下跌']/stats['总数']*100):.1f}%)",
    f"平盘: {stats['平盘']}",
    f"平均涨跌幅: {float(stats['平均涨跌幅']):+.2f}%",
    f"中位数涨跌幅: {float(stats['中位数涨跌幅']):+.2f}%"
]
add_text_card(slide, 0.5, 1.5, 12, 1.2, "市场概况", stat_items)

# 加载个股数据
try:
    top_gainers = pd.read_csv(f"{output_dir}/top_gainers.csv").head(15)
    top_losers = pd.read_csv(f"{output_dir}/top_losers.csv").head(15)
    
    # 涨幅TOP15
    gain_cols = top_gainers.columns.tolist()
    code_c = gain_cols[0] if len(gain_cols) > 0 else '代码'
    name_c = gain_cols[1] if len(gain_cols) > 1 else '名称'
    chg_c = gain_cols[3] if len(gain_cols) > 3 else gain_cols[2]
    price_c = gain_cols[2] if len(gain_cols) > 2 else '最新价'
    
    h1 = ['#', '代码', '名称', '涨跌幅', '最新价']
    r1 = []
    for i, (_, row) in enumerate(top_gainers.iterrows()):
        r1.append([str(i+1), row[code_c], row[name_c], 
                   f"{float(row[chg_c]):+.2f}%", row[price_c]])
    add_table(slide, 0.5, 3.0, 5.5, 4.0, h1, r1)
    
    # 跌幅TOP15
    r2 = []
    for i, (_, row) in enumerate(top_losers.iterrows()):
        r2.append([str(i+1), row[code_c], row[name_c],
                   f"{float(row[chg_c]):+.2f}%", row[price_c]])
    add_table(slide, 6.5, 3.0, 5.5, 4.0, ['#', '代码', '名称', '涨跌幅', '最新价'], r2)
except Exception as e:
    print(f"个股表格错误: {e}")

# ==========================================
# Slide 6: 科技股专题
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "五、科技股专题分析")

tech = data['tech_analysis']
tech_items = [
    f"科技股数量: {tech['数量']} 只",
    f"平均涨跌幅: {float(tech.get('平均涨跌幅', 0)):+.2f}%",
    f"中位数涨跌幅: {float(tech.get('中位数涨跌幅', 0)):+.2f}%",
    f"上涨数量: {tech.get('上涨数量', 0)} ({float(tech.get('上涨比例', 0)):.1f}%)"
]
add_text_card(slide, 0.5, 1.5, 5, 2.0, "科技股概览", tech_items)

try:
    tech_df = pd.read_csv(f"{output_dir}/tech_stocks.csv").head(20)
    tc = tech_df.columns.tolist()
    tcode = tc[0] if len(tc) > 0 else '代码'
    tname = tc[1] if len(tc) > 1 else '名称'
    tchg = tc[3] if len(tc) > 3 else tc[2]
    tprice = tc[2] if len(tc) > 2 else '最新价'
    
    tr = []
    for i, (_, row) in enumerate(tech_df.iterrows()):
        tr.append([str(i+1), row[tcode], row[tname],
                   f"{float(row[tchg]):+.2f}%", row[tprice]])
    add_table(slide, 6.5, 1.5, 5.5, 5.0, ['#', '代码', '名称', '涨跌幅', '最新价'], tr)
except Exception as e:
    print(f"科技股表格错误: {e}")

# ==========================================
# Slide 7: 资金流向
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "六、资金流向分析")

if data['fund_top_in']:
    fund_headers = ['代码', '名称', '净流入(元)']
    fund_rows_in = []
    for row in data['fund_top_in'][:10]:
        keys = list(row.keys())
        fund_rows_in.append([
            row.get(keys[0], ''), row.get(keys[1], ''),
            row.get(keys[-1], '')
        ])
    add_table(slide, 0.5, 1.5, 5.5, 4.0, fund_headers, fund_rows_in)
    
    fund_rows_out = []
    for row in data['fund_top_out'][:10]:
        keys = list(row.keys())
        fund_rows_out.append([
            row.get(keys[0], ''), row.get(keys[1], ''),
            row.get(keys[-1], '')
        ])
    add_table(slide, 6.5, 1.5, 5.5, 4.0, fund_headers, fund_rows_out)

# ==========================================
# Slide 8: 热点概念
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "七、市场热点概念")

if data['hot_concepts']:
    concept_items = []
    for c in data['hot_concepts'][:15]:
        name = c.get('板块名称', '') or c.get(list(c.keys())[0], '')
        chg = c.get('涨跌幅', '')
        if chg:
            concept_items.append(f"{name}: {chg}")
        else:
            concept_items.append(name)
    
    add_text_card(slide, 0.5, 1.5, 6, 4.0, "近期热点概念", concept_items)

# ==========================================
# Slide 9: 投资策略
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "八、投资策略建议")

scores = [v['综合评分'] for v in indices.values()]
avg_score = sum(scores) / len(scores) if scores else 50

if avg_score >= 60:
    advice = [
        "整体市场偏强，建议维持较高仓位 (60-80%)",
        "重点关注强势板块中的龙头股",
        "科技股和成长股具有较好机会",
        "建议配置：60% 核心资产 + 40% 成长股",
        "维持趋势跟踪策略，顺势而为"
    ]
    s_color = RED
elif avg_score >= 40:
    advice = [
        "市场处于震荡格局，建议中性仓位 (40-60%)",
        "精选个股，关注低估值蓝筹",
        "适度参与结构性机会，控制单只股票仓位",
        "建议配置：50% 防御 + 30% 均衡 + 20% 进攻",
        "高抛低吸，波段操作为主"
    ]
    s_color = ORANGE
else:
    advice = [
        "市场偏弱，建议以防御为主 (20-40%)",
        "关注高股息、低波动品种",
        "耐心等待市场企稳信号出现",
        "建议配置：70% 防御现金 + 20% 债券 + 10% 逆势品种",
        "严格止损，控制回撤"
    ]
    s_color = GREEN

# 评分展示
txBox = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(5), Inches(1.5))
tf = txBox.text_frame
p = tf.paragraphs[0]
p.text = f"综合评分: {avg_score:.1f}/100"
p.font.size = Pt(24)
p.font.bold = True
p.font.color.rgb = s_color

add_text_card(slide, 0.5, 2.5, 6, 3.0, "策略建议", advice)

risk_items = [
    "以上分析基于历史数据，不构成投资建议",
    "市场有风险，投资需谨慎",
    "建议止损线: 5-8%",
    "分散投资，避免过度集中",
    "关注政策面和消息面变化",
    "控制杠杆，合理配置资产"
]
add_text_card(slide, 7, 2.5, 5.5, 3.0, "风险提示", risk_items)

# ==========================================
# Slide 10: 指数信号汇总
# ==========================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_slide_bg(slide)
set_slide_title(slide, "附录: 各指数信号汇总")

headers_sum = ['指数', '收盘', 'YTD%', '均线', 'RSI', 'MACD', 'KDJ-K', '布林上轨', '趋势', '信号', '评分']
rows_sum = []
for idx_name in idx_names:
    if idx_name not in indices:
        continue
    info = indices[idx_name]
    rows_sum.append([
        idx_name, 
        f"{float(info['收盘']):.0f}", 
        f"{float(info['年初至今涨跌幅']):+.1f}%",
        info['均线形态'][:4],
        f"{float(info['RSI']):.0f}",
        info['MACD状态'][:2],
        f"{float(info['K']):.0f}",
        f"{float(info['布林上轨']):.0f}",
        info['趋势'][:2],
        info['信号'],
        str(int(info['综合评分']))
    ])

add_table(slide, 0.5, 1.5, 12, 3.0, headers_sum, rows_sum, font_size=8)

# ==========================================
# 保存
# ==========================================
pptx_path = f"{output_dir}/A股分析报告_{today_str}.pptx"
prs.save(pptx_path)
print(f"PPTX报告已生成: {pptx_path}")
