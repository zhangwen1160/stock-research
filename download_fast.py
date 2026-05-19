"""
快速获取A股数据 - 使用批量接口
"""
import akshare as ak
import pandas as pd
import os
import time

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

print("=" * 50)
print("快速获取A股市场数据")
print("=" * 50)

# 1. 获取全量A股实时行情 (包含涨跌幅)
print("\n[1/6] 获取A股全量实时行情...")
spot = ak.stock_zh_a_spot_em()
spot.to_csv(f"{output_dir}/spot_all.csv", index=False, encoding='utf-8-sig')
print(f"  共 {len(spot)} 只股票")
if '涨跌幅' in spot.columns:
    pos = (spot['涨跌幅'] > 0).sum()
    neg = (spot['涨跌幅'] < 0).sum()
    zero = (spot['涨跌幅'] == 0).sum()
    print(f"  上涨: {pos} | 下跌: {neg} | 平盘: {zero}")
if '总市值' in spot.columns:
    total_market_cap = spot['总市值'].sum()
    print(f"  总市值: {total_market_cap/1e12:.2f} 万亿")
time.sleep(0.5)

# 2. 获取指数日线数据
print("\n[2/6] 获取指数日线数据...")
indices = {
    'sh000001': '上证指数', 'sz399001': '深证成指', 'sz399006': '创业板指',
    'sh000688': '科创50', 'sh000300': '沪深300', 'sh000905': '中证500',
}
index_data = []
for code, name in indices.items():
    try:
        df = ak.stock_zh_index_daily(symbol=code)
        df = df[df['date'] >= '2026-01-01']
        df['指数代码'] = code
        df['指数名称'] = name
        df.rename(columns={'date': '日期'}, inplace=True)
        index_data.append(df)
        print(f"  {name}: {len(df)} 条")
    except Exception as e:
        print(f"  {name}: 错误 - {e}")
    time.sleep(0.3)

if index_data:
    pd.concat(index_data, ignore_index=True).to_csv(
        f"{output_dir}/index_daily.csv", index=False, encoding='utf-8-sig')

# 3. 获取板块列表和日线数据
print("\n[3/6] 获取行业板块数据...")
sector_list = ak.stock_board_industry_name_em()
sector_list.to_csv(f"{output_dir}/industry_sectors.csv", index=False, encoding='utf-8-sig')
print(f"  行业板块: {len(sector_list)} 个")

# 获取前50个主要板块的日线
sector_daily = []
for _, row in sector_list.head(50).iterrows():
    try:
        df = ak.stock_board_industry_hist_em(
            symbol=row['板块名称'], period="日k",
            start_date="20260101", end_date="20261231", adjust="")
        if len(df) > 0:
            df['板块名称'] = row['板块名称']
            sector_daily.append(df)
    except:
        pass
    time.sleep(0.05)

if sector_daily:
    pd.concat(sector_daily, ignore_index=True).to_csv(
        f"{output_dir}/sector_daily.csv", index=False, encoding='utf-8-sig')
    print(f"  板块日线: {len(sector_daily)} 个板块")

# 4. 获取概念板块数据
print("\n[4/6] 获取概念板块...")
concept_list = ak.stock_board_concept_name_em()
concept_list.to_csv(f"{output_dir}/concept_sectors.csv", index=False, encoding='utf-8-sig')
print(f"  概念板块: {len(concept_list)} 个")

# 5. 获取资金流向
print("\n[5/6] 获取资金流向...")
try:
    fund_flow = ak.stock_market_fund_flow()
    fund_flow.to_csv(f"{output_dir}/market_fund_flow.csv", index=False, encoding='utf-8-sig')
    print(f"  市场资金流向已保存")
except Exception as e:
    print(f"  资金流向: {e}")

try:
    stock_fund = ak.stock_individual_fund_flow_rank(indicator="今日")
    stock_fund.to_csv(f"{output_dir}/stock_fund_flow.csv", index=False, encoding='utf-8-sig')
    print(f"  个股资金流向: {len(stock_fund)} 条")
except Exception as e:
    print(f"  个股资金流向: {e}")

# 6. 获取龙虎榜数据
print("\n[6/6] 获取龙虎榜数据...")
try:
    lhb = ak.stock_lhb_detail_em(date=pd.Timestamp.now().strftime('%Y%m%d'))
    lhb.to_csv(f"{output_dir}/lhb.csv", index=False, encoding='utf-8-sig')
    print(f"  龙虎榜: {len(lhb)} 条")
except:
    try:
        lhb = ak.stock_sina_lhb_detail_daily(trade_date=pd.Timestamp.now().strftime('%Y%m%d'))
        lhb.to_csv(f"{output_dir}/lhb.csv", index=False, encoding='utf-8-sig')
    except:
        print("  龙虎榜数据不可用")

print("\n" + "=" * 50)
print("数据获取完成!")
print("=" * 50)
