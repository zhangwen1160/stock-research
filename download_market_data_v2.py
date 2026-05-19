"""
获取大盘指数数据和板块数据 - 修复版
"""
import akshare as ak
import pandas as pd
import os
import time

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

def safe_request(func, *args, max_retries=3, **kwargs):
    """带重试的请求"""
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt < max_retries - 1:
                wait = 2 ** attempt
                print(f"  重试 {attempt+1}/{max_retries} (等待{wait}s): {e}")
                time.sleep(wait)
            else:
                raise

print("=" * 60)
print("1. 获取大盘指数日线数据...")
indices = {
    'sh000001': '上证指数', 'sz399001': '深证成指', 'sz399006': '创业板指',
    'sh000688': '科创50', 'sh000300': '沪深300', 'sh000905': '中证500',
    'sz399293': '创业大盘'
}

index_data = []
for code, name in indices.items():
    try:
        df = safe_request(ak.stock_zh_index_daily, symbol=code)
        df['date'] = pd.to_datetime(df['date']).dt.date
        df = df[df['date'] >= pd.to_datetime('2026-01-01').date()]
        if len(df) > 0:
            df['指数代码'] = code
            df['指数名称'] = name
            df.rename(columns={'date': '日期'}, inplace=True)
            index_data.append(df)
            print(f"  {name}: {len(df)} 条")
        else:
            print(f"  {name}: 无2026年数据")
    except Exception as e:
        print(f"  {name}: 错误 - {e}")

if index_data:
    combined = pd.concat(index_data, ignore_index=True)
    combined.to_csv(f"{output_dir}/index_daily.csv", index=False, encoding='utf-8-sig')
    print(f"  指数数据已保存, 共 {len(combined)} 条")
else:
    print("  WARNING: 未获取到指数数据")

print("\n2. 获取行业板块数据...")
sector_df = None
for attempt in range(3):
    try:
        sector_df = safe_request(ak.stock_board_industry_name_em)
        if sector_df is not None and len(sector_df) > 0:
            sector_df.to_csv(f"{output_dir}/industry_sectors.csv", index=False, encoding='utf-8-sig')
            print(f"  行业板块: {len(sector_df)} 个")
            break
    except Exception as e:
        print(f"  尝试 {attempt+1}: {e}")
        time.sleep(3)

print("\n3. 获取概念板块...")
for attempt in range(3):
    try:
        concept_df = safe_request(ak.stock_board_concept_name_em)
        if concept_df is not None and len(concept_df) > 0:
            concept_df.to_csv(f"{output_dir}/concept_sectors.csv", index=False, encoding='utf-8-sig')
            print(f"  概念板块: {len(concept_df)} 个")
            break
    except Exception as e:
        print(f"  尝试 {attempt+1}: {e}")
        time.sleep(3)

print("\n4. 获取资金流向数据...")
for attempt in range(3):
    try:
        fund_flow = safe_request(ak.stock_market_fund_flow)
        if fund_flow is not None and len(fund_flow) > 0:
            fund_flow.to_csv(f"{output_dir}/market_fund_flow.csv", index=False, encoding='utf-8-sig')
            print(f"  市场资金流向已保存, 共 {len(fund_flow)} 条")
            break
    except Exception as e:
        print(f"  尝试 {attempt+1}: {e}")
        time.sleep(3)

print("\n5. 获取个股资金流向...")
for attempt in range(3):
    try:
        stock_fund_flow = safe_request(ak.stock_individual_fund_flow_rank, indicator="今日")
        if stock_fund_flow is not None and len(stock_fund_flow) > 0:
            stock_fund_flow.to_csv(f"{output_dir}/stock_fund_flow.csv", index=False, encoding='utf-8-sig')
            print(f"  个股资金流向已保存, 共 {len(stock_fund_flow)} 条")
            break
    except Exception as e:
        print(f"  尝试 {attempt+1}: {e}")
        time.sleep(3)

print("\nDone!")
