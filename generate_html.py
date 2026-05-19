"""
生成HTML分析报告
"""
import json
import os
import pandas as pd
import numpy as np
from datetime import datetime

data_dir = "c:/Users/86176/WorkBuddy/stock_data"
output_dir = "c:/Users/86176/WorkBuddy/reports"

# 加载分析数据
with open(f"{output_dir}/analysis_data.json", 'r', encoding='utf-8') as f:
    data = json.load(f)

today_str = data['report_date']
indices = data['index_analysis']

# 加载个股数据
try:
    top_gainers = pd.read_csv(f"{output_dir}/top_gainers.csv").head(20).to_dict('records')
except:
    top_gainers = []
try:
    top_losers = pd.read_csv(f"{output_dir}/top_losers.csv").head(20).to_dict('records')
except:
    top_losers = []
try:
    tech_stocks = pd.read_csv(f"{output_dir}/tech_stocks.csv").head(20).to_dict('records')
except:
    tech_stocks = []

def format_num(v, fmt='.2f'):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return 'N/A'
    if fmt == '.2f':
        return f"{float(v):.2f}"
    elif fmt == '.1f':
        return f"{float(v):.1f}"
    return v

def signal_color(signal):
    if '看多' in str(signal):
        return '#e74c3c'
    elif '看空' in str(signal):
        return '#27ae60'
    elif '偏多' in str(signal):
        return '#e67e22'
    elif '偏空' in str(signal):
        return '#2ecc71'
    return '#95a5a6'

def change_class(val):
    try:
        v = float(val)
        if v > 0: return 'pos'
        elif v < 0: return 'neg'
    except:
        pass
    return ''

# 生成HTML
html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>A股市场全面分析报告 - {today_str}</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: "Microsoft YaHei", "PingFang SC", sans-serif; background: #f5f6fa; color: #2c3e50; line-height: 1.6; }}
.container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}

.header {{ background: linear-gradient(135deg, #1a237e 0%, #283593 50%, #3949ab 100%); color: white; padding: 40px; border-radius: 12px; margin-bottom: 30px; text-align: center; }}
.header h1 {{ font-size: 2em; margin-bottom: 10px; }}
.header .date {{ opacity: 0.8; font-size: 1.1em; }}
.header .disclaimer {{ opacity: 0.6; font-size: 0.8em; margin-top: 10px; }}

.section {{ background: white; border-radius: 12px; padding: 30px; margin-bottom: 25px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); }}
.section h2 {{ font-size: 1.5em; margin-bottom: 20px; padding-bottom: 10px; border-bottom: 3px solid #3949ab; color: #1a237e; }}

.grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
.grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; }}
.grid-4 {{ display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 15px; }}

.card {{ background: #f8f9fa; border-radius: 10px; padding: 20px; border: 1px solid #e9ecef; }}
.card h3 {{ font-size: 1.1em; color: #3949ab; margin-bottom: 12px; }}

.stat-row {{ display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid #eee; }}
.stat-label {{ color: #7f8c8d; }}
.stat-value {{ font-weight: 600; }}

.pos {{ color: #e74c3c; }}
.neg {{ color: #27ae60; }}
.neutral {{ color: #95a5a6; }}

.signal-badge {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-weight: bold; font-size: 0.9em; color: white; }}

table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
th {{ background: #1a237e; color: white; padding: 10px 12px; text-align: left; font-size: 0.9em; }}
td {{ padding: 8px 12px; border-bottom: 1px solid #eee; font-size: 0.9em; }}
tr:hover {{ background: #f0f0f5; }}

.chart-bar {{ display: inline-block; height: 16px; background: #3949ab; border-radius: 3px; vertical-align: middle; }}
.bar-red {{ background: #e74c3c; }}
.bar-green {{ background: #27ae60; }}

.summary-box {{ background: linear-gradient(135deg, #e8eaf6, #c5cae9); border-radius: 10px; padding: 25px; margin: 20px 0; }}
.summary-box h3 {{ color: #1a237e; margin-bottom: 10px; }}

.tag {{ display: inline-block; padding: 3px 10px; border-radius: 15px; font-size: 0.8em; margin: 2px; }}
.tag-up {{ background: #fdecea; color: #e74c3c; }}
.tag-down {{ background: #e8f5e9; color: #27ae60; }}

.footer {{ text-align: center; padding: 30px; color: #95a5a6; font-size: 0.85em; }}
</style>
</head>
<body>
<div class="container">

<div class="header">
    <h1>A股市场全面分析报告</h1>
    <div class="date">报告日期: {today_str}</div>
    <div class="disclaimer">* 本报告基于公开市场数据生成，仅供参考，不构成投资建议</div>
</div>

<!-- 一、大盘分析 -->
<div class="section">
    <h2>一、大盘指数分析 (Market Overview)</h2>
    <div class="grid-3">
'''

for idx_name in ['上证指数', '深证成指', '创业板指', '科创50', '沪深300', '中证500']:
    if idx_name not in indices:
        continue
    info = indices[idx_name]
    sig_col = signal_color(info['信号'])
    
    html += f'''
        <div class="card">
            <h3>{idx_name}</h3>
            <div style="text-align:center; margin:10px 0;">
                <span style="font-size:2em; font-weight:bold;">{format_num(info['收盘'])}</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">年初至今</span>
                <span class="stat-value {change_class(info['年初至今涨跌幅'])}">{float(info['年初至今涨跌幅']):+.2f}%</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">近30日</span>
                <span class="stat-value {change_class(info['近30日涨跌幅'])}">{float(info['近30日涨跌幅']):+.2f}%</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">最大回撤</span>
                <span class="stat-value neg">{float(info['最大回撤']):.2f}%</span>
            </div>
            <div class="stat-row">
                <span class="stat-label">综合评分</span>
                <span class="stat-value">{info['综合评分']}/100</span>
            </div>
            <div style="text-align:center; margin-top:10px;">
                <span class="signal-badge" style="background:{sig_col};">{info['信号']}</span>
            </div>
        </div>
    '''

html += '''
    </div>
</div>

<!-- 二、技术分析 -->
<div class="section">
    <h2>二、技术指标分析 (Technical Analysis)</h2>
    <table>
    <thead>
        <tr>
            <th>指数</th><th>均线形态</th><th>RSI(14)</th><th>MACD</th>
            <th>KDJ(K/D/J)</th><th>布林带</th><th>量比</th><th>趋势</th><th>信号</th>
        </tr>
    </thead>
    <tbody>
'''

for idx_name in ['上证指数', '深证成指', '创业板指', '科创50', '沪深300']:
    if idx_name not in indices:
        continue
    info = indices[idx_name]
    ma_fmt = info['均线形态']
    rsi_v = float(info['RSI'])
    macd_st = info['MACD状态']
    kdj = f"{float(info['K']):.1f}/{float(info['D']):.1f}/{float(info['J']):.1f}"
    bb = f"{float(info['布林上轨']):.0f}/{float(info['布林中轨']):.0f}/{float(info['布林下轨']):.0f}"
    vol_r = float(info['量比'])
    trend = info['趋势']
    sig = info['信号']
    sig_col = signal_color(sig)
    
    rsi_color = 'pos' if rsi_v > 70 else ('neg' if rsi_v < 30 else 'neutral')
    
    html += f'''
        <tr>
            <td><strong>{idx_name}</strong></td>
            <td>{ma_fmt}</td>
            <td class="{rsi_color}">{rsi_v:.1f}</td>
            <td>{macd_st}</td>
            <td>{kdj}</td>
            <td>{bb}</td>
            <td>{vol_r:.2f}</td>
            <td>{trend}</td>
            <td><span class="signal-badge" style="background:{sig_col}; font-size:0.8em;">{sig}</span></td>
        </tr>
    '''

html += '''
    </tbody>
    </table>
</div>

<!-- 三、板块分析 -->
<div class="section">
    <h2>三、板块分析 (Sector Analysis)</h2>
    <div class="grid-2">
        <div>
            <h3 style="color:#e74c3c;">涨幅前10 板块</h3>
            <table>
            <thead><tr><th>#</th><th>板块</th><th>涨跌幅</th></tr></thead>
            <tbody>
'''

for i, s in enumerate(data['sector_top10'][:10]):
    chg = float(s['涨跌幅'])
    html += f'<tr><td>{i+1}</td><td>{s["板块"]}</td><td class="{change_class(chg)}">{chg:+.2f}%</td></tr>'

html += '''
            </tbody>
            </table>
        </div>
        <div>
            <h3 style="color:#27ae60;">跌幅前10 板块</h3>
            <table>
            <thead><tr><th>#</th><th>板块</th><th>涨跌幅</th></tr></thead>
            <tbody>
'''

for i, s in enumerate(data['sector_bottom10'][:10]):
    chg = float(s['涨跌幅'])
    html += f'<tr><td>{i+1}</td><td>{s["板块"]}</td><td class="{change_class(chg)}">{chg:+.2f}%</td></tr>'

html += '''
            </tbody>
            </table>
        </div>
    </div>
</div>

<!-- 四、个股涨跌分析 -->
<div class="section">
    <h2>四、个股涨跌幅分析 (Stock Performance)</h2>
    
    <div class="grid-4" style="margin-bottom:20px;">
'''

stats = data['stock_stats']
html += f'''
        <div class="card" style="text-align:center;">
            <div style="font-size:0.9em; color:#7f8c8d;">A股总数</div>
            <div style="font-size:2em; font-weight:bold;">{stats['总数']}</div>
        </div>
        <div class="card" style="text-align:center;">
            <div style="font-size:0.9em; color:#e74c3c;">上涨家数</div>
            <div style="font-size:2em; font-weight:bold; color:#e74c3c;">{stats['上涨']}</div>
            <div style="font-size:0.8em; color:#e74c3c;">{stats['上涨比例']:.1f}%</div>
        </div>
        <div class="card" style="text-align:center;">
            <div style="font-size:0.9em; color:#27ae60;">下跌家数</div>
            <div style="font-size:2em; font-weight:bold; color:#27ae60;">{stats['下跌']}</div>
            <div style="font-size:0.8em; color:#27ae60;">{(stats['下跌']/stats['总数']*100):.1f}%</div>
        </div>
        <div class="card" style="text-align:center;">
            <div style="font-size:0.9em; color:#7f8c8d;">平均涨跌幅</div>
            <div style="font-size:2em; font-weight:bold;" class="{change_class(stats['平均涨跌幅'])}">{float(stats['平均涨跌幅']):+.2f}%</div>
        </div>
    </div>
    
    <div class="grid-2">
        <div>
            <h3 style="color:#e74c3c;">涨幅TOP20</h3>
            <table>
            <thead><tr><th>代码</th><th>名称</th><th>涨跌幅</th><th>最新价</th></tr></thead>
            <tbody>
'''

for row in top_gainers:
    code = row.get('代码', '')
    name = row.get('名称', '')
    chg = row.get('涨跌幅', 0)
    price = row.get('最新价', '')
    html += f'<tr><td>{code}</td><td>{name}</td><td class="pos">{float(chg):+.2f}%</td><td>{price}</td></tr>'

html += '''
            </tbody>
            </table>
        </div>
        <div>
            <h3 style="color:#27ae60;">跌幅TOP20</h3>
            <table>
            <thead><tr><th>代码</th><th>名称</th><th>涨跌幅</th><th>最新价</th></tr></thead>
            <tbody>
'''

for row in top_losers:
    code = row.get('代码', '')
    name = row.get('名称', '')
    chg = row.get('涨跌幅', 0)
    price = row.get('最新价', '')
    html += f'<tr><td>{code}</td><td>{name}</td><td class="neg">{float(chg):+.2f}%</td><td>{price}</td></tr>'

html += '''
            </tbody>
            </table>
        </div>
    </div>
</div>

<!-- 五、科技股专题 -->
<div class="section">
    <h2>五、科技股专题分析 (Tech Stocks Focus)</h2>
'''

tech = data['tech_analysis']
html += f'''
    <div class="grid-3" style="margin-bottom:20px;">
        <div class="card" style="text-align:center;">
            <div style="font-size:0.9em; color:#7f8c8d;">科技股数量</div>
            <div style="font-size:2em; font-weight:bold;">{tech['数量']}</div>
        </div>
        <div class="card" style="text-align:center;">
            <div style="font-size:0.9em; color:#7f8c8d;">平均涨跌幅</div>
            <div style="font-size:2em; font-weight:bold;" class="{change_class(tech.get('平均涨跌幅', 0))}">{float(tech.get('平均涨跌幅', 0)):+.2f}%</div>
        </div>
        <div class="card" style="text-align:center;">
            <div style="font-size:0.9em; color:#7f8c8d;">上涨比例</div>
            <div style="font-size:2em; font-weight:bold;">{float(tech.get('上涨比例', 0)):.1f}%</div>
        </div>
    </div>
'''

if tech_stocks:
    html += '''
    <h3 style="color:#3949ab;">科技股涨跌幅TOP20</h3>
    <table>
    <thead><tr><th>代码</th><th>名称</th><th>涨跌幅</th><th>最新价</th></tr></thead>
    <tbody>
    '''
    for row in tech_stocks[:20]:
        code = row.get('代码', '')
        name = row.get('名称', '')
        chg = row.get('涨跌幅', 0)
        price = row.get('最新价', '')
        html += f'<tr><td>{code}</td><td>{name}</td><td class="{change_class(chg)}">{float(chg):+.2f}%</td><td>{price}</td></tr>'
    html += '</tbody></table>'

html += '''
</div>

<!-- 六、资金流向 -->
<div class="section">
    <h2>六、资金流向分析 (Fund Flow)</h2>
    <div class="grid-2">
        <div>
            <h3 style="color:#e74c3c;">主力净流入TOP10</h3>
            <table>
            <thead><tr><th>代码</th><th>名称</th><th>净流入</th></tr></thead>
            <tbody>
'''

for row in data['fund_top_in'][:10]:
    keys = list(row.keys())
    code = row.get(keys[0], '') if len(keys) > 0 else ''
    name = row.get(keys[1], '') if len(keys) > 1 else ''
    net = row.get(keys[-1], '') if len(keys) > 2 else ''
    html += f'<tr><td>{code}</td><td>{name}</td><td class="pos">{net}</td></tr>'

html += '''
            </tbody>
            </table>
        </div>
        <div>
            <h3 style="color:#27ae60;">主力净流出TOP10</h3>
            <table>
            <thead><tr><th>代码</th><th>名称</th><th>净流出</th></tr></thead>
            <tbody>
'''

for row in data['fund_top_out'][:10]:
    keys = list(row.keys())
    code = row.get(keys[0], '') if len(keys) > 0 else ''
    name = row.get(keys[1], '') if len(keys) > 1 else ''
    net = row.get(keys[-1], '') if len(keys) > 2 else ''
    html += f'<tr><td>{code}</td><td>{name}</td><td class="neg">{net}</td></tr>'

html += '''
            </tbody>
            </table>
        </div>
    </div>
</div>

<!-- 七、热点概念 -->
<div class="section">
    <h2>七、市场热点概念 (Market Hotspots)</h2>
'''

if data['hot_concepts']:
    html += '<div style="display:flex; flex-wrap:wrap; gap:8px;">'
    for c in data['hot_concepts']:
        name = c.get('板块名称', '') or c.get(list(c.keys())[0], '')
        html += f'<span class="tag tag-up">{name}</span>'
    html += '</div>'
else:
    html += '<p>暂无热点概念数据</p>'

html += '''
</div>

<!-- 八、投资策略 -->
<div class="section">
    <h2>八、投资策略建议 (Investment Strategy)</h2>
'''

# 计算总体评分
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
    strategy_color = "#e74c3c"
elif avg_score >= 40:
    advice = [
        "市场处于震荡格局，建议中性仓位 (40-60%)",
        "精选个股，关注低估值蓝筹",
        "适度参与结构性机会，控制单只股票仓位",
        "建议配置：50% 防御 + 30% 均衡 + 20% 进攻",
        "高抛低吸，波段操作为主"
    ]
    strategy_color = "#e67e22"
else:
    advice = [
        "市场偏弱，建议以防御为主 (20-40%)",
        "关注高股息、低波动品种",
        "耐心等待市场企稳信号出现",
        "建议配置：70% 防御现金 + 20% 债券 + 10% 逆势品种",
        "严格止损，控制回撤"
    ]
    strategy_color = "#2ecc71"

html += f'''
    <div class="summary-box">
        <h3>综合评分: {avg_score:.1f}/100</h3>
        <div style="display:flex; height:8px; background:#e0e0e0; border-radius:4px; margin:10px 0;">
            <div style="width:{avg_score}%; height:100%; background:{strategy_color}; border-radius:4px;"></div>
        </div>
    </div>
    <div class="grid-2">
        <div>
            <h3>策略建议</h3>
            <ol style="padding-left:20px;">
'''

for a in advice:
    html += f'<li style="margin:8px 0;">{a}</li>'

html += '''
            </ol>
        </div>
        <div>
            <h3>风险提示</h3>
            <ul style="padding-left:20px; color:#e74c3c;">
                <li style="margin:8px 0;">以上分析基于历史数据和技术指标，不构成投资建议</li>
                <li style="margin:8px 0;">市场有风险，投资需谨慎</li>
                <li style="margin:8px 0;">建议设置止损位，单个标的止损线5-8%</li>
                <li style="margin:8px 0;">分散投资，避免单只股票过度集中</li>
                <li style="margin:8px 0;">关注政策面和消息面变化</li>
            </ul>
        </div>
    </div>
</div>

<div class="footer">
    <p>A股市场全面分析报告 | 生成时间: {today_str}</p>
    <p>数据来源: 东方财富 | 分析工具: Python + AKShare</p>
    <p>免责声明: 本报告仅供研究参考，不构成任何投资建议</p>
</div>

</div>
</body>
</html>'''

with open(f"{output_dir}/A股分析报告_{today_str}.html", 'w', encoding='utf-8') as f:
    f.write(html)

print(f"HTML报告已生成: {output_dir}/A股分析报告_{today_str}.html")
