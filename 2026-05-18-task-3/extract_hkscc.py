"""提取4只持仓股2025年起香港中央结算持股变动数据"""
import json
import subprocess
import sys

RUN_PY = r"C:\Users\86176\.workbuddy\skills\ftshare-market-data\run.py"

stocks = {
    "神火股份": "000933.SZ",
    "云铝股份": "000807.SZ", 
    "中国铝业": "601600.SH",
    "视源股份": "002841.SZ",
}

all_data = {}

for name, code in stocks.items():
    result = subprocess.run(
        [sys.executable, RUN_PY, "stock-holder-ten", "--stock_code", code],
        capture_output=True, text=True, timeout=30
    )
    data = json.loads(result.stdout)
    all_data[name] = data["items"]

# Extract HKSCC data from 2025 onwards

print("=" * 100)
print(f"{'股票':<10} {'报告期':<14} {'持股数(股)':<18} {'持股比例':<10} {'增减股数':<16} {'变动类型':<8} {'变动比例':<10}")
print("=" * 100)

summary = []

for name, items in all_data.items():
    for item in items:
        pub_date = item["publish_date"]
        if pub_date < "2025-01-01":
            continue
        for holder in item["fen_holders"]:
            hname = holder["shareholder_name"]
            # 匹配香港中央结算（含H股/A股区分）
            if "香港中央结算" in hname:
                # 对于中国铝业，只取A股的
                if name == "中国铝业" and "(H股)" in hname:
                    continue
                # 对于中国铝业，取A股标记
                label = hname
                if name == "中国铝业":
                    label = "香港中央结算(A股)"
                
                ratio = float(holder["share_ratio"])
                shares = int(holder["shareholding"])
                change = int(holder["change_shares"])
                ctype = holder["change_type"]
                cpct = holder["change_percentage"]
                if cpct and cpct != "None" and cpct != "null":
                    cpct_val = float(cpct)
                else:
                    cpct_val = None
                
                change_display = f"{change:+,}"
                if cpct_val is not None:
                    pct_display = f"{cpct_val:+.2f}%"
                else:
                    pct_display = "-"
                
                print(f"{name:<10} {pub_date:<14} {shares:>16,}  {ratio:>7.2f}%  {change_display:>14}  {ctype:<8} {pct_display}")
                
                summary.append({
                    "name": name,
                    "date": pub_date,
                    "shares": shares,
                    "ratio": ratio,
                    "change": change,
                    "type": ctype,
                    "cpct": pct_display
                })

print("=" * 100)

# Output as JSON for easy processing
print("\n---JSON---")
print(json.dumps(summary, ensure_ascii=False, indent=2))
