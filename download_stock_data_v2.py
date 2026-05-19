"""
下载A股全量日线数据 (2026-01-01 至今) - 修复版
"""
import akshare as ak
import pandas as pd
import os
import time

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

print("1. 获取A股股票列表...")
stock_list = ak.stock_zh_a_spot_em()
stock_list = stock_list[['代码', '名称']]
print(f"共 {len(stock_list)} 只股票")

batch_size = 100
batches = [stock_list[i:i+batch_size] for i in range(0, len(stock_list), batch_size)]
print(f"分批下载, 共 {len(batches)} 批, 每批 {batch_size} 只")

all_data = []
failed = 0

for batch_idx, batch in enumerate(batches):
    for _, row in batch.iterrows():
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
        except Exception:
            failed += 1
        time.sleep(0.03)

    # Save checkpoint after each batch
    if all_data:
        temp = pd.concat(all_data, ignore_index=True)
        temp.to_csv(f"{output_dir}/all_stocks_daily_partial.csv", index=False, encoding='utf-8-sig')

    progress = min((batch_idx + 1) * batch_size, len(stock_list))
    print(f"  进度: {progress}/{len(stock_list)}, 批次 {batch_idx+1}/{len(batches)}, 成功: {len(all_data)}, 失败: {failed}")

if all_data:
    combined = pd.concat(all_data, ignore_index=True)
    combined.to_csv(f"{output_dir}/all_stocks_daily.csv", index=False, encoding='utf-8-sig')
    print(f"\n完成! 成功 {len(all_data)} 只, 失败 {failed} 只")
    print(f"数据形状: {combined.shape}")
    print(f"日期范围: {combined['日期'].min()} ~ {combined['日期'].max()}")
else:
    print("没有获取到任何数据!")
