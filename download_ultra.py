"""
极速数据下载 - 只获取必要数据
"""
import akshare as ak
import pandas as pd
import os
import warnings
warnings.filterwarnings('ignore')

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

print("极速下载中...")

# 1. Spot数据 - 含涨跌幅和最新价
print("[1] 获取A股行情...")
spot = ak.stock_zh_a_spot_em()
spot.to_csv(f"{output_dir}/spot_all.csv", index=False, encoding='utf-8-sig')
print(f"   -> {len(spot)} 只股票, spot_all.csv")

# 2. 指数日线 (已存在则跳过)
print("[2] 获取指数数据...")
if not os.path.exists(f"{output_dir}/index_daily.csv"):
    import time
    indices = {'sh000001': '上证指数', 'sz399001': '深证成指', 'sz399006': '创业板指',
               'sh000688': '科创50', 'sh000300': '沪深300', 'sh000905': '中证500'}
    idx_list = []
    for code, name in indices.items():
        try:
            df = ak.stock_zh_index_daily(symbol=code)
            df = df[df['date'] >= '2026-01-01']
            df['指数代码'], df['指数名称'] = code, name
            idx_list.append(df)
            time.sleep(0.1)
        except: pass
    if idx_list:
        pd.concat(idx_list).rename(columns={'date':'日期'}).to_csv(
            f"{output_dir}/index_daily.csv", index=False, encoding='utf-8-sig')
    print(f"   -> {len(idx_list)} 个指数")
else:
    df = pd.read_csv(f"{output_dir}/index_daily.csv")
    print(f"   -> 已存在, {len(df)} 条")

# 3. 板块列表
print("[3] 获取板块...")
try:
    sectors = ak.stock_board_industry_name_em()
    sectors.to_csv(f"{output_dir}/industry_sectors.csv", index=False, encoding='utf-8-sig')
    print(f"   -> {len(sectors)} 个行业板块")
except: print("   跳过")

# 4. 概念板块
print("[4] 获取概念...")
try:
    concepts = ak.stock_board_concept_name_em()
    concepts.to_csv(f"{output_dir}/concept_sectors.csv", index=False, encoding='utf-8-sig')
    print(f"   -> {len(concepts)} 个概念板块")
except: print("   跳过")

# 5. 资金流向
print("[5] 获取资金流向...")
try:
    fflow = ak.stock_market_fund_flow()
    fflow.to_csv(f"{output_dir}/market_fund_flow.csv", index=False, encoding='utf-8-sig')
    print(f"   -> 市场资金流向 OK")
except: print("   跳过")

try:
    sflow = ak.stock_individual_fund_flow_rank(indicator="今日")
    sflow.to_csv(f"{output_dir}/stock_fund_flow.csv", index=False, encoding='utf-8-sig')
    print(f"   -> 个股资金流向 {len(sflow)}条")
except: print("   跳过")

# 6. 板块日线 - 只取前15个主要板块
print("[6] 获取主要板块日线 (15个)...")
import time
secs = sectors.head(15)
sec_daily = []
for _, row in secs.iterrows():
    try:
        df = ak.stock_board_industry_hist_em(
            symbol=row['板块名称'], period="日k",
            start_date="20260101", end_date="20261231", adjust="")
        if len(df) > 0:
            df['板块名称'] = row['板块名称']
            sec_daily.append(df)
    except: pass
    time.sleep(0.05)
if sec_daily:
    pd.concat(sec_daily).to_csv(f"{output_dir}/sector_daily.csv", index=False, encoding='utf-8-sig')
    print(f"   -> {len(sec_daily)} 个板块日线")
else:
    print("   -> 暂无板块日线数据")

print("\n完成! 文件列表:")
for f in os.listdir(output_dir):
    size = os.path.getsize(os.path.join(output_dir, f))
    print(f"  {f} ({size/1024:.1f}KB)")
