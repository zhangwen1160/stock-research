"""
Download A-share market data for analysis reports.
"""
import akshare as ak
import pandas as pd
import os
import time

output_dir = "c:/Users/86176/WorkBuddy/stock_data"
os.makedirs(output_dir, exist_ok=True)

# 1. Spot data (all A-share stocks with current prices)
print("1. Downloading spot data (all A-shares)...")
try:
    spot = ak.stock_zh_a_spot_em()
    spot.to_csv(f"{output_dir}/spot_all.csv", index=False, encoding='utf-8-sig')
    print(f"   Saved: {len(spot)} stocks")
except Exception as e:
    print(f"   Error: {e}")

# 2. Concept sectors
print("\n2. Downloading concept sectors...")
try:
    concept = ak.stock_board_concept_name_em()
    concept.to_csv(f"{output_dir}/concept_sectors.csv", index=False, encoding='utf-8-sig')
    print(f"   Saved: {len(concept)} concepts")
except Exception as e:
    print(f"   Error: {e}")

# 3. Industry sector daily data (top 30 sectors)
print("\n3. Downloading industry sector daily data...")
try:
    industry = ak.stock_board_industry_name_em()
    print(f"   Found {len(industry)} industries, downloading top 30...")
    
    sectors_top = industry.head(30)
    sector_daily = []
    failed = 0
    for i, (_, row) in enumerate(sectors_top.iterrows()):
        name = row['板块名称']
        try:
            df = ak.stock_board_industry_hist_em(symbol=name, period="日k", 
                                                  start_date="20260101", end_date="20261231",
                                                  adjust="")
            if len(df) > 0:
                df['板块名称'] = name
                sector_daily.append(df)
        except Exception as e:
            failed += 1
        
        if (i + 1) % 5 == 0:
            print(f"   Progress: {i+1}/30, failed: {failed}")
        time.sleep(0.1)
    
    if sector_daily:
        combined = pd.concat(sector_daily, ignore_index=True)
        combined.to_csv(f"{output_dir}/sector_daily.csv", index=False, encoding='utf-8-sig')
        print(f"   Saved: {len(sector_daily)} sectors, {len(combined)} rows")
    else:
        print("   No sector data downloaded")
except Exception as e:
    print(f"   Error: {e}")

# 4. Individual stock fund flow
print("\n4. Downloading stock fund flow data...")
try:
    fund_flow = ak.stock_individual_fund_flow_rank(indicator="今日")
    fund_flow.to_csv(f"{output_dir}/stock_fund_flow.csv", index=False, encoding='utf-8-sig')
    print(f"   Saved: {len(fund_flow)} stocks")
except Exception as e:
    print(f"   Error: {e}")

print("\nAll downloads complete!")
print(f"Files in {output_dir}:")
for f in sorted(os.listdir(output_dir)):
    size = os.path.getsize(os.path.join(output_dir, f))
    print(f"  {f}: {size:,} bytes")
