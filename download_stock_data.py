"""
下载A股全量日线数据 (2026-01-01 至今)
"""
import akshare as ak
import pandas as pd
from datetime import datetime
import os
import time

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

print("1. 获取A股股票列表...")
stock_list = ak.stock_zh_a_spot_em()
stock_list = stock_list[['代码', '名称']]
print(f"共 {len(stock_list)} 只股票")

print("2. 下载日线数据 (2026-01-01 至今)...")
all_data = []
failed = 0
total = len(stock_list)

for i, (_, row) in enumerate(stock_list.iterrows()):
    code = row['代码']
    name = row['名称']
    try:
        df = ak.stock_zh_a_hist(symbol=code, period="daily", 
                                start_date="20260101", end_date="20261231",
                                adjust="qfq")
        if len(df) > 0:
            df['代码'] = code
            df['名称'] = name
            all_data.append(df)
    except Exception as e:
        failed += 1
    if (i + 1) % 500 == 0:
        print(f"  进度: {i+1}/{total}, 失败: {failed}")
    time.sleep(0.05)

if all_data:
    combined = pd.concat(all_data, ignore_index=True)
    combined.to_csv(f"{output_dir}/all_stocks_daily.csv", index=False, encoding='utf-8-sig')
    print(f"\n完成! 共 {len(all_data)} 只股票, 失败 {failed} 只")
    print(f"数据形状: {combined.shape}")
    print(f"日期范围: {combined['日期'].min()} ~ {combined['日期'].max()}")
    print(f"已保存: {output_dir}/all_stocks_daily.csv")
else:
    print("没有获取到任何数据!")
