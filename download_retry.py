"""
带重试的数据下载
"""
import akshare as ak
import pandas as pd
import os
import time
import warnings
warnings.filterwarnings('ignore')

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

def retry_get(func, name, max_retries=3, **kwargs):
    for i in range(max_retries):
        try:
            result = func(**kwargs)
            print(f"[OK] {name} ({len(result) if hasattr(result, '__len__') else 'done'})")
            return result
        except Exception as e:
            print(f"[{i+1}/{max_retries}] {name} 失败: {str(e)[:80]}")
            if i < max_retries - 1:
                time.sleep(3)
    print(f"[FAIL] {name}")
    return None

# 1. Spot行情
print("[1] A股行情...")
spot = retry_get(ak.stock_zh_a_spot_em, "spot_all")
if spot is not None:
    spot.to_csv(f"{output_dir}/spot_all.csv", index=False, encoding='utf-8-sig')

# 2. 板块列表
print("[2] 行业板块...")
sec = retry_get(ak.stock_board_industry_name_em, "industry_sectors")
if sec is not None:
    sec.to_csv(f"{output_dir}/industry_sectors.csv", index=False, encoding='utf-8-sig')

# 3. 概念板块
print("[3] 概念板块...")
con = retry_get(ak.stock_board_concept_name_em, "concept_sectors")
if con is not None:
    con.to_csv(f"{output_dir}/concept_sectors.csv", index=False, encoding='utf-8-sig')

# 4. 资金流向
print("[4] 个股资金流向...")
sflow = retry_get(ak.stock_individual_fund_flow_rank, "fund_flow", indicator="今日")
if sflow is not None:
    sflow.to_csv(f"{output_dir}/stock_fund_flow.csv", index=False, encoding='utf-8-sig')

# 5. 板块日线
if sec is not None:
    print("[5] 板块日线 (前10个)...")
    sec_daily = []
    for _, row in sec.head(10).iterrows():
        try:
            df = ak.stock_board_industry_hist_em(
                symbol=row['板块名称'], period="日k",
                start_date="20260101", end_date="20261231", adjust="")
            if len(df) > 0:
                df['板块名称'] = row['板块名称']
                sec_daily.append(df)
        except: pass
        time.sleep(0.1)
    if sec_daily:
        pd.concat(sec_daily).to_csv(f"{output_dir}/sector_daily.csv", index=False, encoding='utf-8-sig')
        print(f"   -> {len(sec_daily)} 个板块")

print("\n最终文件:")
for f in sorted(os.listdir(output_dir)):
    sz = os.path.getsize(os.path.join(output_dir, f))
    print(f"  {f} ({sz/1024:.1f}KB)")
