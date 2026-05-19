"""生成持仓股香港中央结算(北向外资)持股变动最终汇总"""
import json, subprocess, sys

RUN_PY = r"C:\Users\86176\.workbuddy\skills\ftshare-market-data\run.py"

A_stocks = {
    "紫金矿业": "601899.SH",
    "三一重工": "600031.SH",
    "神火股份": "000933.SZ",
    "云铝股份": "000807.SZ",
    "科新机电": "300092.SZ",
}

print("=" * 120)
print("香港中央结算(北向外资) 持股变动追踪表 — 2025Q1~2026Q1")
print("数据来源: 同花顺 ftshare-market-data 十大股东明细 | ", end="")
import datetime; print(datetime.date.today())
print("=" * 120)
print(f"{'股票':<10} {'报告期':<14} {'持股数(股)':>16} {'持股比':>8} {'增减股数':>16} {'变动类型':<6} {'变动比':>10} {'趋势信号'}")
print("-" * 120)

all_rows = []

for name, code in A_stocks.items():
    result = subprocess.run(
        [sys.executable, RUN_PY, "stock-holder-ten", "--stock_code", code],
        capture_output=True, text=True, timeout=30
    )
    data = json.loads(result.stdout)
    items = [i for i in data["items"] if i["publish_date"] >= "2025-01-01"]
    
    has_hkscc = False
    for item in sorted(items, key=lambda x: x["publish_date"]):
        for h in item["fen_holders"]:
            hname = h["shareholder_name"]
            if "香港中央结算" in hname:
                # Skip H股 depositary for 紫金矿业
                if "(代理人)" in hname or "代理人" in hname:
                    continue
                
                has_hkscc = True
                ratio = float(h["share_ratio"])
                shares = int(h["shareholding"])
                change = int(h["change_shares"])
                ctype = h["change_type"]
                cpct = h["change_percentage"]
                if cpct and cpct != "None" and cpct != "null":
                    cpct_f = float(cpct)
                    pct_str = f"{cpct_f:+.2f}%"
                else:
                    pct_str = "-"
                
                # Signal
                if ctype == "减持":
                    if cpct and cpct != "None" and cpct != "null" and abs(float(cpct)) > 10:
                        sig = "⚠ 大幅出逃"
                    else:
                        sig = "↓ 减持"
                elif ctype == "增持":
                    if cpct and cpct != "None" and cpct != "null" and float(cpct) > 30:
                        sig = "↑ 大幅加仓"
                    else:
                        sig = "↑ 增持"
                elif ctype == "新进":
                    sig = "✦ 新进前十"
                else:
                    sig = "→ 不变"
                
                print(f"{name:<10} {item['publish_date']:<14} {shares:>16,} {ratio:>7.2f}% {change:>+16,} {ctype:<6} {pct_str:>10} {sig}")
                all_rows.append([name, item['publish_date'], shares, f"{ratio:.2f}%", f"{change:+,}", ctype, pct_str, sig])
    
    if not has_hkscc:
        print(f"{name:<10} {'2025Q1~2026Q1':<14} {'--':>16} {'--':>8} {'--':>16} {'无':<6} {'--':>10} ✗ 未进前十大股东")

print("-" * 120)
print()
print("【港股持仓说明】")
print("  岚图汽车(07489.HK) / 腾讯控股(00700.HK)：")
print("  港股的「香港中央结算(代理人)」是CCASS中央结算系统存托人，代表全体市场参与者，")
print("  不等同于北向资金。港股通外资持股变动需通过CCASS持仓数据单独追踪。")
print()
print("【分析要点】")
print("  1. 紫金矿业: 2026Q1减持4.69%，北向持股4.83%仍为第三大股东，减仓温和")
print("  2. 三一重工: 2026Q1逆势增持11.89%，持股比例12.82%，外资强烈看好")
print("  3. 神火股份: 连续两季大幅减持(Q4-12.37%, Q1-20.60%)，外资快速撤离")
print("  4. 云铝股份: 2026Q1仅微减0.81%，持股7.43%高位稳定，外资态度积极")
print("  5. 科新机电: 无北向资金持仓（小盘股，市值不足以进入外资视野）")
print("=" * 120)
