"""
下载A股全量日线数据 - 增强重试版
"""
import akshare as ak
import pandas as pd
import os
import time
import random

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

def get_stock_list(max_retries=5):
    """带重试获取股票列表"""
    for attempt in range(max_retries):
        try:
            stock_list = ak.stock_zh_a_spot_em()
            stock_list = stock_list[['代码', '名称']]
            return stock_list
        except Exception as e:
            wait = 2 ** attempt + random.uniform(1, 3)
            print(f"  获取股票列表失败 (尝试 {attempt+1}/{max_retries}), 等待 {wait:.1f}s: {e}")
            time.sleep(wait)
    raise Exception("无法获取股票列表")

def download_single_stock(code, name, max_retries=3):
    """下载单只股票数据"""
    for attempt in range(max_retries):
        try:
            df = ak.stock_zh_a_hist(symbol=code, period="daily",
                                    start_date="20260101", end_date="20261231",
                                    adjust="qfq")
            if len(df) > 0:
                df['代码'] = code
                df['名称'] = name
            return df
        except Exception:
            if attempt < max_retries - 1:
                time.sleep(1 + random.uniform(0, 2))
    return pd.DataFrame()

print("1. 获取A股股票列表...")
stock_list = get_stock_list()
print(f"  共 {len(stock_list)} 只股票")

batch_size = 50
batches = [stock_list[i:i+batch_size] for i in range(0, len(stock_list), batch_size)]
print(f"  分 {len(batches)} 批下载, 每批 {batch_size} 只")

all_data = []
failed = 0

for batch_idx, batch in enumerate(batches):
    for _, row in batch.iterrows():
        code = row['代码']
        name = row['名称']
        df = download_single_stock(code, name)
        if len(df) > 0:
            all_data.append(df)
        else:
            failed += 1
        time.sleep(0.1)  # 增加延迟避免限流

    # 每批保存检查点
    if all_data:
        temp = pd.concat(all_data, ignore_index=True)
        temp.to_csv(f"{output_dir}/all_stocks_daily_partial.csv", index=False, encoding='utf-8-sig')

    progress = min((batch_idx + 1) * batch_size, len(stock_list))
    print(f"  进度: {progress}/{len(stock_list)}, 成功: {len(all_data)}, 失败: {failed}")

    # 批次间休息
    if batch_idx < len(batches) - 1:
        time.sleep(2)

if all_data:
    combined = pd.concat(all_data, ignore_index=True)
    combined.to_csv(f"{output_dir}/all_stocks_daily.csv", index=False, encoding='utf-8-sig')
    print(f"\n  完成! 成功 {len(all_data)} 只, 失败 {failed} 只")
    print(f"  数据形状: {combined.shape}")
    if '日期' in combined.columns:
        print(f"  日期范围: {combined['日期'].min()} ~ {combined['日期'].max()}")
else:
    print("  没有获取到任何数据!")
