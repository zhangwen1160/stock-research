"""
获取大盘指数数据和板块数据
"""
import akshare as ak
import pandas as pd
import os

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

print("1. 获取大盘指数日线数据...")
indices = {
    'sh000001': '上证指数', 'sz399001': '深证成指', 'sz399006': '创业板指',
    'sh000688': '科创50', 'sh000300': '沪深300', 'sh000905': '中证500',
    'sz399293': '创业大盘'
}

index_data = []
for code, name in indices.items():
    try:
        df = ak.stock_zh_index_daily(symbol=code)
        # Use qfq (前复权) for indices
        df = df[df['date'] >= '2026-01-01']
        df['指数代码'] = code
        df['指数名称'] = name
        df.rename(columns={'date': '日期'}, inplace=True)
        index_data.append(df)
        print(f"  {name}: {len(df)} 条记录")
    except Exception as e:
        print(f"  {name}: 错误 - {e}")

if index_data:
    combined = pd.concat(index_data, ignore_index=True)
    combined.to_csv(f"{output_dir}/index_daily.csv", index=False, encoding='utf-8-sig')
    print(f"指数数据已保存, 共 {len(combined)} 条")

print("\n2. 获取行业板块数据...")
try:
    sector_df = ak.stock_board_industry_name_em()
    sector_df.to_csv(f"{output_dir}/industry_sectors.csv", index=False, encoding='utf-8-sig')
    print(f"行业板块: {len(sector_df)} 个")
except Exception as e:
    print(f"行业板块错误: {e}")

print("\n3. 获取概念板块...")
try:
    concept_df = ak.stock_board_concept_name_em()
    concept_df.to_csv(f"{output_dir}/concept_sectors.csv", index=False, encoding='utf-8-sig')
    print(f"概念板块: {len(concept_df)} 个")
except Exception as e:
    print(f"概念板块错误: {e}")

print("\n4. 获取行业板块日线数据...")
sectors_top = sector_df.head(30)  # 前30个行业
sector_daily = []
for _, row in sectors_top.iterrows():
    code = row['板块代码']
    name = row['板块名称']
    try:
        df = ak.stock_board_industry_hist_em(symbol=name, period="日k", 
                                              start_date="20260101", end_date="20261231",
                                              adjust="")
        if len(df) > 0:
            df['板块代码'] = code
            df['板块名称'] = name
            sector_daily.append(df)
    except:
        pass

if sector_daily:
    combined = pd.concat(sector_daily, ignore_index=True)
    combined.to_csv(f"{output_dir}/sector_daily.csv", index=False, encoding='utf-8-sig')
    print(f"行业板块日线数据已保存, 共 {len(combined)} 条")

print("\n5. 获取资金流向数据...")
try:
    fund_flow = ak.stock_market_fund_flow()
    fund_flow.to_csv(f"{output_dir}/market_fund_flow.csv", index=False, encoding='utf-8-sig')
    print(f"市场资金流向已保存")
except Exception as e:
    print(f"资金流向错误: {e}")

print("\n6. 获取个股资金流向...")
try:
    stock_fund_flow = ak.stock_individual_fund_flow_rank(indicator="今日")
    stock_fund_flow.to_csv(f"{output_dir}/stock_fund_flow.csv", index=False, encoding='utf-8-sig')
    print(f"个股资金流向已保存, 共 {len(stock_fund_flow)} 条")
except Exception as e:
    print(f"个股资金流向错误: {e}")

print("\nDone!")
