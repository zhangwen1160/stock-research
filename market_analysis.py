"""
Comprehensive A-share Market Analysis Report Generator
Analyzes index data, technical indicators, and market trends from 2026-01-01.
"""
import pandas as pd
import numpy as np
import json
from datetime import datetime
import os

DATA_DIR = r"c:\Users\86176\WorkBuddy\stock_data"
OUTPUT_DIR = r"c:\Users\86176\WorkBuddy\analysis"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_data():
    """Load all available market data."""
    data = {}
    
    # Index daily data
    idx_path = os.path.join(DATA_DIR, "index_daily.csv")
    if os.path.exists(idx_path):
        df = pd.read_csv(idx_path)
        df['日期'] = pd.to_datetime(df['日期'])
        data['index_daily'] = df
    
    # Market fund flow
    ff_path = os.path.join(DATA_DIR, "market_fund_flow.csv")
    if os.path.exists(ff_path):
        data['fund_flow'] = pd.read_csv(ff_path)
    
    return data


def analyze_index_performance(df):
    """Analyze performance for each index."""
    results = []
    index_codes = df['指数代码'].unique()
    
    for code in index_codes:
        sub = df[df['指数代码'] == code].sort_values('日期')
        if len(sub) < 2:
            continue
        
        name = sub['指数名称'].iloc[0]
        latest = sub.iloc[-1]
        first = sub.iloc[0]
        prev = sub.iloc[-2] if len(sub) > 1 else first
        
        # Overall return
        total_return = (latest['close'] - first['close']) / first['close'] * 100
        
        # Recent return (last 5/10/20 days)
        rd5 = None
        rd10 = None
        rd20 = None
        if len(sub) >= 5:
            rd5 = (latest['close'] - sub.iloc[-5]['close']) / sub.iloc[-5]['close'] * 100
        if len(sub) >= 10:
            rd10 = (latest['close'] - sub.iloc[-10]['close']) / sub.iloc[-10]['close'] * 100
        if len(sub) >= 20:
            rd20 = (latest['close'] - sub.iloc[-20]['close']) / sub.iloc[-20]['close'] * 100
        
        # Moving averages
        ma5 = sub['close'].rolling(5).mean().iloc[-1]
        ma10 = sub['close'].rolling(10).mean().iloc[-1]
        ma20 = sub['close'].rolling(20).mean().iloc[-1]
        ma60 = sub['close'].rolling(60).mean().iloc[-1] if len(sub) >= 60 else None
        
        # Daily change
        daily_chg = (latest['close'] - prev['close']) / prev['close'] * 100
        
        # High/Low range
        period_high = sub['high'].max()
        period_low = sub['low'].min()
        
        # Volume trend (average last 5 days vs average overall)
        avg_vol_5 = sub['volume'].tail(5).mean()
        avg_vol_all = sub['volume'].mean()
        vol_ratio = avg_vol_5 / avg_vol_all if avg_vol_all > 0 else 1
        
        # Volatility (20-day std of returns)
        returns = sub['close'].pct_change().dropna()
        volatility = returns.std() * np.sqrt(252) * 100 if len(returns) > 0 else 0
        
        results.append({
            '代码': code,
            '名称': name,
            '最新收盘': round(latest['close'], 2),
            '今日涨跌%': round(daily_chg, 2),
            '累计涨跌%': round(total_return, 2),
            '近5日%': round(rd5, 2) if rd5 is not None else None,
            '近10日%': round(rd10, 2) if rd10 is not None else None,
            '近20日%': round(rd20, 2) if rd20 is not None else None,
            'MA5': round(ma5, 2),
            'MA10': round(ma10, 2),
            'MA20': round(ma20, 2),
            'MA60': round(ma60, 2) if ma60 is not None else None,
            '期间最高': round(period_high, 2),
            '期间最低': round(period_low, 2),
            '量比(近5日)': round(vol_ratio, 2),
            '年化波动率%': round(volatility, 2),
            '数据天数': len(sub),
            '最新日期': str(sub['日期'].iloc[-1].date()),
            '起始日期': str(sub['日期'].iloc[0].date())
        })
    
    return pd.DataFrame(results)


def analyze_trend_signals(perf_df):
    """Generate trend signals based on moving averages and performance."""
    signals = []
    for _, row in perf_df.iterrows():
        signal = "NEUTRAL"
        score = 0
        
        # MA analysis
        close = row['最新收盘']
        mas = {'MA5': row.get('MA5'), 'MA10': row.get('MA10'), 
               'MA20': row.get('MA20'), 'MA60': row.get('MA60')}
        
        valid_mas = {k: v for k, v in mas.items() if v is not None and not np.isnan(v)}
        
        if valid_mas:
            # Price above MAs
            above_count = sum(1 for v in valid_mas.values() if close > v)
            mas_sorted = sorted(valid_mas.items(), key=lambda x: x[1])
            
            # Check MA alignment (short-term > medium-term > long-term)
            aligned = all(
                mas_sorted[i][1] >= mas_sorted[i+1][1] 
                for i in range(len(mas_sorted)-1)
            ) if len(mas_sorted) >= 2 else True
            
            if above_count >= 3 and aligned:
                signal = "STRONG_BULLISH"
                score = 5
            elif above_count >= 2:
                signal = "BULLISH"
                score = 3
            elif above_count == 0:
                signal = "STRONG_BEARISH"
                score = -5
            elif above_count == 1:
                signal = "BEARISH"
                score = -3
        
        # Recent momentum
        rd5 = row.get('近5日%')
        if rd5 is not None and not np.isnan(rd5):
            if rd5 > 3:
                score += 2
            elif rd5 > 0:
                score += 1
            elif rd5 < -3:
                score -= 2
            elif rd5 < 0:
                score -= 1
        
        # Normalize signal
        if score >= 4:
            signal = "STRONG_BULLISH"
        elif score >= 2:
            signal = "BULLISH"
        elif score >= 0:
            signal = "NEUTRAL"
        elif score >= -2:
            signal = "BEARISH"
        else:
            signal = "STRONG_BEARISH"
        
        signals.append({
            '代码': row['代码'],
            '名称': row['名称'],
            '信号': signal,
            '得分': score
        })
    
    return pd.DataFrame(signals)


def generate_market_summary(perf_df, signal_df):
    """Generate a comprehensive market summary."""
    lines = []
    lines.append("=" * 80)
    lines.append(f"  A股市场综合分析报告")
    lines.append(f"  生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 80)
    
    # Merge data
    merged = perf_df.merge(signal_df, on=['代码', '名称'])
    
    # Overall market sentiment
    signals = merged['信号'].value_counts()
    lines.append("\n## 一、市场情绪概况\n")
    lines.append(f"分析指数数量: {len(merged)}")
    for sig in ['STRONG_BULLISH', 'BULLISH', 'NEUTRAL', 'BEARISH', 'STRONG_BEARISH']:
        if sig in signals.index:
            emoji = {'STRONG_BULLISH': '🟢🟢', 'BULLISH': '🟢', 'NEUTRAL': '⚪', 
                     'BEARISH': '🔴', 'STRONG_BEARISH': '🔴🔴'}.get(sig, '')
            lines.append(f"  {emoji} {sig}: {signals[sig]} 个指数")
    
    # Index performance tables
    lines.append("\n## 二、主要指数表现\n")
    lines.append(f"{'指数名称':<12} {'收盘价':>8} {'累计涨跌%':>10} {'近5日%':>8} {'近20日%':>8} {'信号':<16}")
    lines.append("-" * 70)
    
    for _, row in merged.sort_values('累计涨跌%', ascending=False).iterrows():
        signal = row['信号']
        lines.append(
            f"{row['名称']:<12} {row['最新收盘']:>8.2f} "
            f"{row['累计涨跌%']:>+10.2f} {row['近5日%']:>+8.2f} "
            f"{row['近20日%']:>+8.2f} {signal:<16}"
        )
    
    # Technical analysis
    lines.append("\n## 三、技术面分析\n")
    
    for _, row in merged.iterrows():
        lines.append(f"\n### {row['名称']} ({row['代码']})")
        
        # Signal
        signal_str = {
            'STRONG_BULLISH': '强势看多 - 多项指标共振向上',
            'BULLISH': '偏多 - 多数指标偏多',
            'NEUTRAL': '中性 - 方向不明确',
            'BEARISH': '偏空 - 多数指标偏空',
            'STRONG_BEARISH': '强势看空 - 多项指标共振向下'
        }.get(row['信号'], '未知')
        lines.append(f"趋势判断: {signal_str}")
        
        # MA positions
        close = row['最新收盘']
        mas = []
        for ma_name in ['MA5', 'MA10', 'MA20', 'MA60']:
            val = row.get(ma_name)
            if val is not None and not np.isnan(val):
                relation = "上方" if close > val else "下方"
                mas.append(f"{ma_name}={val:.2f}(价格{relation})")
        if mas:
            lines.append(f"均线位置: {', '.join(mas)}")
        
        # Performance metrics
        lines.append(f"累计涨跌: {row['累计涨跌%']:+.2f}%")
        lines.append(f"期间最高: {row['期间最高']:.2f} | 最低: {row['期间最低']:.2f}")
        lines.append(f"年化波动率: {row['年化波动率%']:.2f}%")
        lines.append(f"量比(近5日): {row['量比(近5日)']:.2f}")
        lines.append(f"数据区间: {row['起始日期']} 至 {row['最新日期']}")
    
    # Volume analysis
    lines.append("\n## 四、成交量分析\n")
    for _, row in merged.iterrows():
        vol_ratio = row['量比(近5日)']
        vol_status = "放量" if vol_ratio > 1.2 else ("缩量" if vol_ratio < 0.8 else "正常")
        lines.append(f"  {row['名称']}: 近5日均量/总均量 = {vol_ratio:.2f} ({vol_status})")
    
    # Risk assessment
    lines.append("\n## 五、风险评估\n")
    volatility_rank = merged.sort_values('年化波动率%', ascending=False)
    for _, row in volatility_rank.iterrows():
        vol = row['年化波动率%']
        risk = "高" if vol > 25 else ("中" if vol > 15 else "低")
        lines.append(f"  {row['名称']}: 年化波动率 {vol:.2f}% - {risk}风险")
    
    # Summary and outlook
    lines.append("\n" + "=" * 80)
    lines.append("  免责声明: 本报告仅供参考，不构成投资建议。")
    lines.append("  投资有风险，入市需谨慎。")
    lines.append("=" * 80)
    
    return "\n".join(lines), merged


def main():
    print("开始生成A股市场分析报告...")
    
    data = load_data()
    if 'index_daily' not in data:
        print("错误: 未找到指数日线数据")
        return None
    
    df = data['index_daily']
    print(f"加载了 {len(df)} 条指数数据记录")
    
    # Performance analysis
    print("1. 分析指数表现...")
    perf = analyze_index_performance(df)
    
    # Trend signals
    print("2. 生成趋势信号...")
    signals = analyze_trend_signals(perf)
    
    # Generate report
    print("3. 生成分析报告...")
    report, merged = generate_market_summary(perf, signals)
    
    # Save report
    report_path = os.path.join(OUTPUT_DIR, "market_analysis_report.txt")
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"文本报告已保存: {report_path}")
    
    # Save data
    perf.to_csv(os.path.join(OUTPUT_DIR, "index_performance.csv"), index=False, encoding='utf-8-sig')
    signals.to_csv(os.path.join(OUTPUT_DIR, "index_signals.csv"), index=False, encoding='utf-8-sig')
    merged.to_csv(os.path.join(OUTPUT_DIR, "index_analysis_merged.csv"), index=False, encoding='utf-8-sig')
    
    # Save as JSON for HTML report
    merged_json = merged.to_dict(orient='records')
    json_path = os.path.join(OUTPUT_DIR, "analysis_data.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(merged_json, f, ensure_ascii=False, indent=2, default=str)
    print(f"分析数据已保存: {json_path}")
    
    print("\n" + report)
    
    return merged


if __name__ == '__main__':
    main()
