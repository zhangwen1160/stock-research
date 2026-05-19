"""
A股全面分析报告生成器
包含：大盘分析、板块分析、技术分析、资金流向、热点概念、风险评估、投资策略
"""
import pandas as pd
import numpy as np
import os
import json
from datetime import datetime

data_dir = "c:/Users/86176/WorkBuddy/stock_data"
output_dir = "c:/Users/86176/WorkBuddy/reports"
os.makedirs(output_dir, exist_ok=True)

print("=" * 60)
print("A股市场全面分析报告")
print(f"报告日期: {datetime.now().strftime('%Y-%m-%d')}")
print("=" * 60)

# ============================================================
# 一、大盘分析
# ============================================================
print("\n" + "=" * 60)
print("一、大盘分析 (Market Overview)")
print("=" * 60)

index_df = pd.read_csv(f"{data_dir}/index_daily.csv")
index_df['日期'] = pd.to_datetime(index_df['日期'])

for idx_name in ['上证指数', '深证成指', '创业板指', '科创50', '沪深300']:
    sub = index_df[index_df['指数名称'] == idx_name].sort_values('日期')
    if len(sub) == 0:
        continue
    
    latest = sub.iloc[-1]
    first = sub.iloc[0]
    period_return = (latest['close'] / first['close'] - 1) * 100
    month_ago = sub[sub['日期'] <= sub['日期'].max() - pd.Timedelta(days=30)]
    if len(month_ago) > 0:
        month_return = (latest['close'] / month_ago.iloc[-1]['close'] - 1) * 100
    else:
        month_return = 0
    
    high = sub['close'].max()
    low = sub['close'].min()
    drawdown = (latest['close'] / high - 1) * 100
    
    vol_avg = sub['volume'].mean()
    
    print(f"\n{idx_name}:")
    print(f"  最新收盘: {latest['close']:.2f}")
    print(f"  年初至今涨跌幅: {period_return:+.2f}%")
    print(f"  近30日涨跌幅: {month_return:+.2f}%")
    print(f"  区间最高: {high:.2f}")
    print(f"  区间最低: {low:.2f}")
    print(f"  最大回撤: {drawdown:+.2f}%")
    print(f"  区间振幅: {(high/low - 1) * 100:.2f}%")
    print(f"  日均成交量: {vol_avg/1e8:.2f}亿手")

# ============================================================
# 二、板块分析
# ============================================================
print("\n" + "=" * 60)
print("二、板块分析 (Sector Analysis)")
print("=" * 60)

try:
    sector_df = pd.read_csv(f"{data_dir}/sector_daily.csv")
    sector_df['日期'] = pd.to_datetime(sector_df['日期'])
    
    # 计算各板块收益率
    sector_returns = []
    for name, group in sector_df.groupby('板块名称'):
        group = group.sort_values('日期')
        if len(group) >= 2:
            ret = (group.iloc[-1]['收盘'] / group.iloc[0]['收盘'] - 1) * 100
            sector_returns.append({'板块': name, '年初至今涨跌幅': ret})
    
    sector_ret_df = pd.DataFrame(sector_returns).sort_values('年初至今涨跌幅', ascending=False)
    
    print("\n涨幅前10板块:")
    for _, row in sector_ret_df.head(10).iterrows():
        print(f"  {row['板块']}: {row['年初至今涨跌幅']:+.2f}%")
    
    print("\n跌幅前10板块:")
    for _, row in sector_ret_df.tail(10).iterrows():
        print(f"  {row['板块']}: {row['年初至今涨跌幅']:+.2f}%")
    
except Exception as e:
    print(f"板块分析出错: {e}")

# ============================================================
# 三、技术分析 (重点)
# ============================================================
print("\n" + "=" * 60)
print("三、技术分析 (Technical Analysis)")
print("=" * 60)

def calc_ma(series, period):
    return series.rolling(window=period).mean()

def calc_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def calc_macd(series, fast=12, slow=26, signal=9):
    ema_fast = series.ewm(span=fast).mean()
    ema_slow = series.ewm(span=slow).mean()
    macd = ema_fast - ema_slow
    macd_signal = macd.ewm(span=signal).mean()
    macd_hist = macd - macd_signal
    return macd, macd_signal, macd_hist

def calc_bollinger(series, period=20, std=2):
    ma = series.rolling(window=period).mean()
    std_dev = series.rolling(window=period).std()
    upper = ma + std * std_dev
    lower = ma - std * std_dev
    return upper, ma, lower

def calc_kdj(df, period=9):
    low_min = df['最低'].rolling(window=period).min()
    high_max = df['最高'].rolling(window=period).max()
    rsv = (df['收盘'] - low_min) / (high_max - low_min) * 100
    k = rsv.ewm(com=2).mean()
    d = k.ewm(com=2).mean()
    j = 3 * k - 2 * d
    return k, d, j

# 对各指数进行技术分析
print("\n各指数技术指标 (最新交易日):")
for idx_name in ['上证指数', '深证成指', '创业板指', '科创50']:
    sub = index_df[index_df['指数名称'] == idx_name].sort_values('日期')
    if len(sub) < 30:
        continue
    
    close = sub['close'].values
    dates = sub['日期'].values
    latest_close = close[-1]
    
    ma5 = calc_ma(pd.Series(close), 5).iloc[-1]
    ma10 = calc_ma(pd.Series(close), 10).iloc[-1]
    ma20 = calc_ma(pd.Series(close), 20).iloc[-1]
    ma60 = calc_ma(pd.Series(close), 60).iloc[-1] if len(close) >= 60 else np.nan
    
    rsi = calc_rsi(pd.Series(close)).iloc[-1]
    macd, macd_signal, macd_hist = calc_macd(pd.Series(close))
    upper, mid, lower = calc_bollinger(pd.Series(close))
    k, d, j = calc_kdj(sub)
    
    # 成交量分析
    vol_5 = sub['volume'].tail(5).mean()
    vol_20 = sub['volume'].tail(20).mean()
    vol_ratio = vol_5 / vol_20 if vol_20 > 0 else 1
    
    print(f"\n{idx_name} (收盘: {latest_close:.2f}):")
    print(f"  MA5: {ma5:.2f} | MA10: {ma10:.2f} | MA20: {ma20:.2f} | MA60: {ma60:.2f if not np.isnan(ma60) else 'N/A'}")
    print(f"  均线形态: {'多头排列' if ma5 > ma10 > ma20 else '空头排列' if ma5 < ma10 < ma20 else '交叉震荡'}")
    print(f"  RSI(14): {rsi:.1f} ({'超买' if rsi > 70 else '超卖' if rsi < 30 else '中性'})")
    print(f"  MACD: {macd.iloc[-1]:.2f} | Signal: {macd_signal.iloc[-1]:.2f} | Hist: {macd_hist.iloc[-1]:.2f}")
    print(f"  MACD状态: {'金叉' if macd.iloc[-1] > macd_signal.iloc[-1] else '死叉'}")
    print(f"  布林带: 上轨 {upper.iloc[-1]:.2f} | 中轨 {mid.iloc[-1]:.2f} | 下轨 {lower.iloc[-1]:.2f}")
    print(f"  KDJ: K={k.iloc[-1]:.1f} D={d.iloc[-1]:.1f} J={j.iloc[-1]:.1f}")
    print(f"  成交量: 近5日均量/20日均量 = {vol_ratio:.2f}")
    print(f"  最新日期: {pd.Timestamp(dates[-1]).strftime('%Y-%m-%d')}")

# ============================================================
# 四、资金流向分析
# ============================================================
print("\n" + "=" * 60)
print("四、资金流向分析 (Fund Flow Analysis)")
print("=" * 60)

try:
    fund_flow = pd.read_csv(f"{data_dir}/market_fund_flow.csv")
    print("\n市场资金流向:")
    for _, row in fund_flow.iterrows():
        print(f"  {row.get('板块', row.iloc[0])}: 主力净流入 {row.get('主力净流入', row.iloc[1])}")
except Exception as e:
    print(f"资金流向数据不可用: {e}")

try:
    stock_fund = pd.read_csv(f"{data_dir}/stock_fund_flow.csv")
    if len(stock_fund) > 0:
        print(f"\n个股资金流向 TOP10 (净流入):")
        cols = stock_fund.columns.tolist()
        print(f"  列名: {cols}")
        for i, (_, row) in enumerate(stock_fund.head(10).iterrows()):
            code = row.get('代码', row.get(cols[1], ''))
            name = row.get('名称', row.get(cols[2], ''))
            net = row.get('主力净流入-净额', row.get(cols[-1] if len(cols) > 3 else cols[3], ''))
            print(f"  {code} {name}: {net}")
except Exception as e:
    print(f"个股资金流向数据不可用: {e}")

# ============================================================
# 五、个股涨幅分析 (基于个股数据)
# ============================================================
print("\n" + "=" * 60)
print("五、个股涨跌幅分析")
print("=" * 60)

try:
    stock_df = pd.read_csv(f"{data_dir}/all_stocks_daily.csv")
    stock_df['日期'] = pd.to_datetime(stock_df['日期'])
    
    # 计算每只股票的年初至今涨幅
    stock_returns = []
    for code, group in stock_df.groupby('代码'):
        group = group.sort_values('日期')
        if len(group) >= 2:
            name = group.iloc[-1]['名称']
            first_close = group.iloc[0]['收盘']
            last_close = group.iloc[-1]['收盘']
            buy_close_open = group.iloc[0]['开盘'] if '开盘' in group.columns else first_close
            ret = (last_close / first_close - 1) * 100
            stock_returns.append({
                '代码': code, '名称': name, 
                '年初至今涨跌幅': ret,
                '最新收盘': last_close
            })
    
    stock_ret_df = pd.DataFrame(stock_returns).sort_values('年初至今涨跌幅', ascending=False)
    
    print(f"\n共分析 {len(stock_ret_df)} 只股票")
    print(f"\n涨幅前20:")
    for _, row in stock_ret_df.head(20).iterrows():
        print(f"  {row['代码']} {row['名称']}: {row['年初至今涨跌幅']:+.2f}% (最新: {row['最新收盘']})")
    
    print(f"\n跌幅前20:")
    for _, row in stock_ret_df.tail(20).iterrows():
        print(f"  {row['代码']} {row['名称']}: {row['年初至今涨跌幅']:+.2f}% (最新: {row['最新收盘']})")
    
    # 统计分布
    up_count = (stock_ret_df['年初至今涨跌幅'] > 0).sum()
    down_count = (stock_ret_df['年初至今涨跌幅'] <= 0).sum()
    print(f"\n涨跌分布: 上涨 {up_count} 只 ({up_count/len(stock_ret_df)*100:.1f}%) | 下跌 {down_count} 只 ({down_count/len(stock_ret_df)*100:.1f}%)")
    
    # 按涨跌幅区间统计
    bins = [-100, -50, -30, -20, -10, -5, 0, 5, 10, 20, 30, 50, 100, 1000]
    labels = ['<-50%', '-50~-30%', '-30~-20%', '-20~-10%', '-10~-5%', '-5~0%', '0~5%', '5~10%', '10~20%', '20~30%', '30~50%', '50~100%', '>100%']
    stock_ret_df['区间'] = pd.cut(stock_ret_df['年初至今涨跌幅'], bins=bins, labels=labels)
    print("\n涨跌幅区间分布:")
    for label in labels:
        cnt = (stock_ret_df['区间'] == label).sum()
        pct = cnt / len(stock_ret_df) * 100 if len(stock_ret_df) > 0 else 0
        bar = '█' * int(pct * 2)
        print(f"  {label}: {cnt}只 ({pct:.1f}%) {bar}")

except Exception as e:
    print(f"个股分析出错: {e}")

# ============================================================
# 六、科技股专题分析
# ============================================================
print("\n" + "=" * 60)
print("六、科技股专题分析 (Tech Stocks Analysis)")
print("=" * 60)

tech_keywords = ['科技', '软件', '半导体', '芯片', '通信', '电子', '计算机', '互联网', 
                 '人工智能', 'AI', '数据', '云计算', '5G', '6G', '物联网', '区块链',
                 '机器人', '自动化', '新能源', '光伏', '锂电', '电池', '智能']

try:
    stock_ret_df = stock_ret_df.copy()
    tech_stocks = stock_ret_df[stock_ret_df['名称'].apply(
        lambda x: any(kw in str(x) for kw in tech_keywords)
    )]
    
    if len(tech_stocks) > 0:
        tech_stocks = tech_stocks.sort_values('年初至今涨跌幅', ascending=False)
        tech_up = (tech_stocks['年初至今涨跌幅'] > 0).sum()
        tech_avg = tech_stocks['年初至今涨跌幅'].mean()
        tech_med = tech_stocks['年初至今涨跌幅'].median()
        
        print(f"\n科技股数量: {len(tech_stocks)} 只")
        print(f"科技股平均涨幅: {tech_avg:+.2f}%")
        print(f"科技股中位数涨幅: {tech_med:+.2f}%")
        print(f"上涨科技股: {tech_up} 只 ({tech_up/len(tech_stocks)*100:.1f}%)")
        
        print(f"\n科技股涨幅前10:")
        for _, row in tech_stocks.head(10).iterrows():
            print(f"  {row['代码']} {row['名称']}: {row['年初至今涨跌幅']:+.2f}%")
        
        print(f"\n科技股跌幅前10:")
        for _, row in tech_stocks.tail(10).iterrows():
            print(f"  {row['代码']} {row['名称']}: {row['年初至今涨跌幅']:+.2f}%")
    else:
        print("未找到科技相关股票 (可能是数据尚未加载)")
except Exception as e:
    print(f"科技股分析出错: {e}")

# ============================================================
# 七、风险评估
# ============================================================
print("\n" + "=" * 60)
print("七、风险评估 (Risk Assessment)")
print("=" * 60)

for idx_name in ['上证指数', '创业板指', '科创50']:
    sub = index_df[index_df['指数名称'] == idx_name].sort_values('日期')
    if len(sub) < 10:
        continue
    
    close = sub['close'].values
    returns = np.diff(close) / close[:-1]
    
    volatility = np.std(returns) * np.sqrt(252) * 100  # 年化波动率
    max_drawdown = np.min(close / np.maximum.accumulate(close) - 1) * 100
    var_95 = np.percentile(returns, 5) * 100  # 95% VaR
    sharpe = np.mean(returns) / np.std(returns) * np.sqrt(252) if np.std(returns) > 0 else 0
    
    pos_days = (returns > 0).sum()
    neg_days = (returns < 0).sum()
    
    print(f"\n{idx_name}:")
    print(f"  年化波动率: {volatility:.2f}%")
    print(f"  最大回撤: {max_drawdown:+.2f}%")
    print(f"  95%日VaR: {var_95:+.2f}%")
    print(f"  年化夏普比率: {sharpe:.2f}")
    print(f"  上涨天数: {pos_days} | 下跌天数: {neg_days}")
    print(f"  涨跌比: {pos_days/max(neg_days,1):.2f}")

# ============================================================
# 八、投资策略建议
# ============================================================
print("\n" + "=" * 60)
print("八、投资策略建议 (Investment Strategy)")
print("=" * 60)

# 基于技术指标综合判断
signals = {}
for idx_name in ['上证指数', '创业板指', '科创50']:
    sub = index_df[index_df['指数名称'] == idx_name].sort_values('日期')
    if len(sub) < 60:
        continue
    
    close_vals = sub['close']
    close = pd.Series(close_vals.values, index=range(len(close_vals)))
    
    ma5_v = calc_ma(close, 5).iloc[-1]
    ma10_v = calc_ma(close, 10).iloc[-1]
    ma20_v = calc_ma(close, 20).iloc[-1]
    ma60_v = calc_ma(close, 60).iloc[-1]
    rsi_v = calc_rsi(close).iloc[-1]
    macd_v, macd_s, macd_h = calc_macd(close)
    upper_v, mid_v, lower_v = calc_bollinger(close)
    
    latest_price = close.iloc[-1]
    
    # 评分系统
    score = 50
    
    if ma5_v > ma10_v > ma20_v > ma60_v:
        score += 15  # 多头排列
    elif ma5_v < ma10_v < ma20_v < ma60_v:
        score -= 15  # 空头排列
    
    if rsi_v > 70:
        score -= 10  # 超买
    elif rsi_v < 30:
        score += 10  # 超卖
    
    if macd_v.iloc[-1] > macd_s.iloc[-1]:
        score += 10  # 金叉
    else:
        score -= 10  # 死叉
    
    if macd_h.iloc[-1] > macd_h.iloc[-2] if len(macd_h) > 1 else False:
        score += 5  # MACD柱增长
    
    if latest_price > upper_v.iloc[-1]:
        score -= 10  # 突破上轨(超买)
    elif latest_price < lower_v.iloc[-1]:
        score += 10  # 跌破下轨(超卖)
    
    score = max(0, min(100, score))
    
    if score >= 70:
        signal = "强烈看多"
    elif score >= 55:
        signal = "偏多"
    elif score >= 45:
        signal = "中性/震荡"
    elif score >= 30:
        signal = "偏空"
    else:
        signal = "强烈看空"
    
    signals[idx_name] = {'score': score, 'signal': signal}
    print(f"\n{idx_name}: 综合评分 {score}/100 - {signal}")

# 整体建议
print("\n" + "-" * 40)
print("综合投资策略建议:")
print("-" * 40)

avg_score = np.mean([s['score'] for s in signals.values()])
if avg_score >= 60:
    print("1. 整体市场偏强，建议维持较高仓位 (60-80%)")
    print("2. 重点关注强势板块中的龙头股")
    print("3. 科技股和成长股具有较好机会")
elif avg_score >= 40:
    print("1. 市场处于震荡格局，建议中性仓位 (40-60%)")
    print("2. 精选个股，关注低估值蓝筹")
    print("3. 适度参与结构性机会，控制单只股票仓位")
else:
    print("1. 市场偏弱，建议以防御为主 (20-40%)")
    print("2. 关注高股息、低波动品种")
    print("3. 耐心等待市场企稳信号出现")

print("\n4. 风险提示: 以上分析基于历史数据和技术指标，不构成投资建议")
print("5. 建议设置止损位，单个标的止损线建议5-8%")

print("\n" + "=" * 60)
print("分析完成!")
print(f"输出目录: {output_dir}")
print("=" * 60)

# 保存分析结果JSON
analysis_result = {
    'report_date': datetime.now().strftime('%Y-%m-%d'),
    'signals': signals,
    'tech_stocks_count': len(tech_stocks) if 'tech_stocks' in dir() else 0,
    'total_stocks_analyzed': len(stock_ret_df) if 'stock_ret_df' in dir() else 0
}
with open(f"{output_dir}/analysis_result.json", 'w') as f:
    json.dump(analysis_result, f, ensure_ascii=False, indent=2, default=str)
