"""
A股全面分析并生成HTML+PPTX报告
"""
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime

data_dir = "c:/Users/86176/WorkBuddy/stock_data"
output_dir = "c:/Users/86176/WorkBuddy/reports"
os.makedirs(output_dir, exist_ok=True)

today_str = datetime.now().strftime('%Y-%m-%d')

print("加载数据...")
spot = pd.read_csv(f"{data_dir}/spot_all.csv")
index_df = pd.read_csv(f"{data_dir}/index_daily.csv")
index_df['日期'] = pd.to_datetime(index_df['日期'])

try:
    sector_daily = pd.read_csv(f"{data_dir}/sector_daily.csv")
    sector_daily['日期'] = pd.to_datetime(sector_daily['日期'])
except:
    sector_daily = None

try:
    stock_fund = pd.read_csv(f"{data_dir}/stock_fund_flow.csv")
except:
    stock_fund = None

try:
    concept_list = pd.read_csv(f"{data_dir}/concept_sectors.csv")
except:
    concept_list = None

# ==========================================
# 分析计算
# ==========================================

def calc_ma(series, period):
    return series.rolling(window=period, min_periods=1).mean()

def calc_rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(window=period, min_periods=1).mean()
    loss = (-delta.clip(upper=0)).rolling(window=period, min_periods=1).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)

def calc_macd(series, fast=12, slow=26, signal=9):
    ema_fast = series.ewm(span=fast, min_periods=1).mean()
    ema_slow = series.ewm(span=slow, min_periods=1).mean()
    macd = ema_fast - ema_slow
    macd_signal = macd.ewm(span=signal, min_periods=1).mean()
    macd_hist = (macd - macd_signal) * 2
    return macd, macd_signal, macd_hist

# --- 大盘分析 ---
index_analysis = {}
for idx_name in ['上证指数', '深证成指', '创业板指', '科创50', '沪深300']:
    sub = index_df[index_df['指数名称'] == idx_name].sort_values('日期')
    if len(sub) < 5:
        continue
    
    close = pd.Series(sub['close'].values)
    dates = sub['日期'].values
    
    first = close.iloc[0]
    latest = close.iloc[-1]
    ytd_return = (latest / first - 1) * 100
    high = close.max()
    low = close.min()
    max_dd = (close / close.cummax() - 1).min() * 100
    
    volatility = close.pct_change().std() * np.sqrt(252) * 100
    returns_arr = close.pct_change().dropna()
    sharpe = returns_arr.mean() / returns_arr.std() * np.sqrt(252) if returns_arr.std() > 0 else 0
    
    # 技术指标
    ma5 = calc_ma(close, 5).iloc[-1]
    ma10 = calc_ma(close, 10).iloc[-1]
    ma20 = calc_ma(close, 20).iloc[-1]
    ma60 = calc_ma(close, 60).iloc[-1] if len(close) >= 60 else np.nan
    rsi = calc_rsi(close).iloc[-1]
    macd_val, macd_sig, macd_hist = calc_macd(close)
    
    # 均线形态
    if ma5 > ma10 > ma20:
        ma_status = "多头排列"
    elif ma5 < ma10 < ma20:
        ma_status = "空头排列"
    else:
        ma_status = "交叉震荡"
    
    # RSI 状态
    if rsi > 70:
        rsi_status = "超买"
    elif rsi < 30:
        rsi_status = "超卖"
    else:
        rsi_status = "中性"
    
    # MACD 状态
    macd_status = "金叉" if macd_val.iloc[-1] > macd_sig.iloc[-1] else "死叉"
    
    # 评分
    score = 50
    if '多头' in ma_status:
        score += 15
    elif '空头' in ma_status:
        score -= 15
    if rsi > 70:
        score -= 10
    elif rsi < 30:
        score += 10
    if '金叉' in macd_status:
        score += 10
    else:
        score -= 10
    score = max(0, min(100, score))
    
    if score >= 70:
        signal = "强烈看多"
    elif score >= 55:
        signal = "偏多"
    elif score >= 45:
        signal = "中性震荡"
    elif score >= 30:
        signal = "偏空"
    else:
        signal = "强烈看空"
    
    # 近30日涨跌
    if len(close) >= 21:
        month_ret = (latest / close.iloc[-min(21, len(close))] - 1) * 100
    else:
        month_ret = 0
    
    # 成交量
    vol_last5 = sub['volume'].tail(5).mean()
    vol_last20 = sub['volume'].tail(min(20, len(sub))).mean()
    vol_ratio = vol_last5 / vol_last20 if vol_last20 > 0 else 1
    
    # KDJ
    low_n = sub['low'].rolling(9, min_periods=1).min()
    high_n = sub['high'].rolling(9, min_periods=1).max()
    rsv = (sub['close'] - low_n) / (high_n - low_n + 0.0001) * 100
    k = rsv.ewm(com=2, min_periods=1).mean()
    d = k.ewm(com=2, min_periods=1).mean()
    j = 3 * k - 2 * d
    
    # Bollinger
    bb_mid = calc_ma(close, 20)
    bb_std = close.rolling(20, min_periods=1).std()
    bb_upper = bb_mid + 2 * bb_std
    bb_lower = bb_mid - 2 * bb_std
    
    trend_up = latest > ma20
    trend_str = "上升趋势" if trend_up else "下降趋势"
    
    index_analysis[idx_name] = {
        '收盘': latest,
        '年初至今涨跌幅': ytd_return,
        '近30日涨跌幅': month_ret,
        '区间最高': high,
        '区间最低': low,
        '最大回撤': max_dd,
        '年化波动率': volatility,
        '夏普比率': sharpe,
        'MA5': ma5, 'MA10': ma10, 'MA20': ma20, 'MA60': ma60,
        '均线形态': ma_status,
        'RSI': rsi, 'RSI状态': rsi_status,
        'MACD': macd_val.iloc[-1], 'MACD_Signal': macd_sig.iloc[-1],
        'MACD状态': macd_status,
        'K': k.iloc[-1], 'D': d.iloc[-1], 'J': j.iloc[-1],
        '布林上轨': bb_upper.iloc[-1], '布林中轨': bb_mid.iloc[-1], '布林下轨': bb_lower.iloc[-1],
        '量比': vol_ratio,
        '综合评分': score, '信号': signal,
        '趋势': trend_str,
        '上涨天数': (close.pct_change().dropna() > 0).sum(),
        '下跌天数': (close.pct_change().dropna() < 0).sum(),
        '最新日期': pd.Timestamp(dates[-1]).strftime('%Y-%m-%d')
    }

# --- 板块分析 ---
sector_analysis = []
if sector_daily is not None:
    for name, group in sector_daily.groupby('板块名称'):
        group = group.sort_values('日期')
        if len(group) < 2:
            continue
        first = group.iloc[0]['收盘']
        last = group.iloc[-1]['收盘']
        ret = (last / first - 1) * 100
        sector_analysis.append({'板块': name, '涨跌幅': ret, '最新收盘': last})
    
    sector_df = pd.DataFrame(sector_analysis).sort_values('涨跌幅', ascending=False)
else:
    sector_df = pd.DataFrame(columns=['板块', '涨跌幅'])

# --- 个股分析 (基于spot数据) ---
stock_cols = spot.columns.tolist()
code_col = '代码' if '代码' in stock_cols else stock_cols[0]
name_col = '名称' if '名称' in stock_cols else stock_cols[1]
price_col = '最新价' if '最新价' in stock_cols else stock_cols[2] if len(stock_cols) > 2 else None
change_col = '涨跌幅' if '涨跌幅' in stock_cols else stock_cols[3] if len(stock_cols) > 3 else None
vol_col = '成交量' if '成交量' in stock_cols else stock_cols[4] if len(stock_cols) > 4 else None
amount_col = '成交额' if '成交额' in stock_cols else stock_cols[5] if len(stock_cols) > 5 else None
pe_col = '市盈率-动态' if '市盈率-动态' in stock_cols else stock_cols[6] if len(stock_cols) > 6 else None
mcap_col = '总市值' if '总市值' in stock_cols else stock_cols[7] if len(stock_cols) > 7 else None

spot_analysis = spot.copy()
if change_col:
    spot_analysis = spot_analysis.sort_values(change_col, ascending=False)

# 统计
if change_col:
    up_count = (spot[change_col] > 0).sum()
    down_count = (spot[change_col] < 0).sum()
    zero_count = (spot[change_col] == 0).sum()
    stock_stats = {
        '总数': len(spot), '上涨': up_count, '下跌': down_count, '平盘': zero_count,
        '上涨比例': up_count / len(spot) * 100,
        '平均涨跌幅': spot[change_col].mean(),
        '中位数涨跌幅': spot[change_col].median(),
    }
else:
    stock_stats = {}

# 总市值
if mcap_col:
    total_mcap = spot[mcap_col].sum()
else:
    total_mcap = 0

# --- 科技股 ---
tech_keywords = ['科技', '软件', '半导体', '芯片', '通信', '电子', '计算机', '互联网',
                 '人工智能', 'AI', '数据', '云计算', '5G', '6G', '物联网', '区块链',
                 '机器人', '自动化', '新能源', '光伏', '锂电', '电池', '智能', '量子',
                 '光刻', '算力', '大模型']

tech_mask = spot[name_col].apply(lambda x: any(kw in str(x) for kw in tech_keywords))
tech_stocks = spot[tech_mask].copy()
if change_col:
    tech_stocks = tech_stocks.sort_values(change_col, ascending=False)

tech_analysis = {
    '数量': len(tech_stocks),
}
if change_col and len(tech_stocks) > 0:
    tech_analysis['平均涨跌幅'] = tech_stocks[change_col].mean()
    tech_analysis['中位数涨跌幅'] = tech_stocks[change_col].median()
    tech_analysis['上涨数量'] = (tech_stocks[change_col] > 0).sum()
    tech_analysis['上涨比例'] = tech_analysis['上涨数量'] / len(tech_stocks) * 100

# --- 概念板块 ---
hot_concepts = []
if concept_list is not None and len(concept_list) > 0:
    cc_cols = concept_list.columns
    if '涨跌幅' in cc_cols:
        hot_concepts = concept_list.nlargest(10, '涨跌幅')[
            ['板块名称', '涨跌幅', '领涨股票'] if '领涨股票' in cc_cols else ['板块名称', '涨跌幅']
        ].to_dict('records')
    else:
        hot_concepts = concept_list.head(10)[cc_cols[:3]].to_dict('records')

# --- 资金流向 ---
fund_top_in = []
fund_top_out = []
if stock_fund is not None:
    fc = stock_fund.columns.tolist()
    in_col = None
    for c in fc:
        if '净流入' in str(c) or '净额' in str(c):
            in_col = c
            break
    if in_col:
        sorted_fund = stock_fund.sort_values(in_col, ascending=False)
        fund_top_in = sorted_fund.head(10)[fc[:3] + [in_col]].to_dict('records')
        fund_top_out = sorted_fund.tail(10)[fc[:3] + [in_col]].to_dict('records')

print("分析计算完成!")

# ==========================================
# 保存分析结果
# ==========================================
analysis_data = {
    'report_date': today_str,
    'index_analysis': {k: {kk: (float(vv) if isinstance(vv, (np.floating, np.integer)) else str(vv) if isinstance(vv, np.bool_) else vv) 
                            for kk, vv in v.items()} for k, v in index_analysis.items()},
    'sector_top10': sector_df.head(10).to_dict('records') if len(sector_df) > 0 else [],
    'sector_bottom10': sector_df.tail(10).to_dict('records') if len(sector_df) > 0 else [],
    'stock_stats': {k: (float(v) if isinstance(v, (np.floating, np.integer)) else v) for k, v in stock_stats.items()},
    'total_market_cap': float(total_mcap),
    'tech_analysis': {k: (float(v) if isinstance(v, (np.floating, np.integer)) else v) for k, v in tech_analysis.items()},
    'hot_concepts': hot_concepts,
    'fund_top_in': fund_top_in,
    'fund_top_out': fund_top_out,
}

with open(f"{output_dir}/analysis_data.json", 'w', encoding='utf-8') as f:
    json.dump(analysis_data, f, ensure_ascii=False, indent=2, default=str)

# 保存Top涨幅股和Top跌幅股
if change_col:
    top_cols = [code_col, name_col, price_col, change_col]
    if vol_col: top_cols.append(vol_col)
    if amount_col: top_cols.append(amount_col)
    if pe_col: top_cols.append(pe_col)
    if mcap_col: top_cols.append(mcap_col)
    existing_cols = [c for c in top_cols if c in spot_analysis.columns]
    
    spot_analysis[existing_cols].head(50).to_csv(
        f"{output_dir}/top_gainers.csv", index=False, encoding='utf-8-sig')
    spot_analysis[existing_cols].tail(50).to_csv(
        f"{output_dir}/top_losers.csv", index=False, encoding='utf-8-sig')
    tech_stocks[existing_cols].head(30).to_csv(
        f"{output_dir}/tech_stocks.csv", index=False, encoding='utf-8-sig')

# 保存指数技术指标表
tech_summary = []
for idx_name, info in index_analysis.items():
    tech_summary.append({
        '指数': idx_name, '收盘': info['收盘'], 'YTD%': info['年初至今涨跌幅'],
        '均线形态': info['均线形态'], 'RSI': info['RSI'], 'MACD': info['MACD状态'],
        'KDJ_K': info['K'], 'KDJ_D': info['D'], '信号': info['信号'],
        '评分': info['综合评分'], '趋势': info['趋势']
    })
pd.DataFrame(tech_summary).to_csv(f"{output_dir}/tech_summary.csv", index=False, encoding='utf-8-sig')

print(f"分析结果已保存到 {output_dir}")
print("Done!")
