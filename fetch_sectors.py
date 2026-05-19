"""
直接通过东方财富API获取行业和概念板块数据
"""
import requests
import pandas as pd
import json

OUTPUT = "c:/Users/86176/WorkBuddy/stock_data"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://quote.eastmoney.com/'
}

def fetch_sectors(fs_code, name):
    """fs_code: 'm:90+t2' for industry, 'm:90+t3' for concepts"""
    url = 'https://push2.eastmoney.com/api/qt/clist/get'
    params = {
        'pn': '1', 'pz': '200', 'po': '1', 'np': '1',
        'fltt': '2', 'invt': '2',
        'fid': 'f3', 'fs': fs_code,
        'fields': 'f2,f3,f4,f12,f14,f20,f21',
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        data = r.json()
        if data and 'data' in data and data['data'] and 'diff' in data['data']:
            items = data['data']['diff']
            print(f"  获取{name}: {len(items)} 条")
            rows = []
            for item in items:
                rows.append({
                    '板块代码': item.get('f12', ''),
                    '板块名称': item.get('f14', ''),
                    '最新价': item.get('f2', ''),
                    '涨跌幅': item.get('f3', ''),
                    '涨跌额': item.get('f4', ''),
                    '总市值': item.get('f20', ''),
                    '流通市值': item.get('f21', ''),
                })
            df = pd.DataFrame(rows)
            return df
        else:
            print(f"  {name}: 响应异常")
            return None
    except Exception as e:
        print(f"  {name}: 错误 - {e}")
        return None

print("获取行业板块...")
industry_df = fetch_sectors('m:90+t2', '行业板块')
if industry_df is not None:
    industry_df.to_csv(f"{OUTPUT}/industry_sectors.csv", index=False, encoding='utf-8-sig')

print("获取概念板块...")
concept_df = fetch_sectors('m:90+t3', '概念板块')
if concept_df is not None:
    concept_df.to_csv(f"{OUTPUT}/concept_sectors.csv", index=False, encoding='utf-8-sig')

# Also get market overview (涨跌家数等)
print("获取市场概览...")
try:
    url = 'https://push2.eastmoney.com/api/qt/ulist.np/get'
    params = {
        'fltt': '2', 'secids': '1.000001,0.399001,0.399006,1.000688',
        'fields': 'f2,f3,f4,f5,f6,f7,f8,f9,f10,f15,f16,f17,f18',
    }
    r = requests.get(url, params=params, headers=HEADERS, timeout=15)
    data = r.json()
    print(f"  市场概览: {json.dumps(data, ensure_ascii=False)[:500]}")
except Exception as e:
    print(f"  市场概览: {e}")

print("Done!")
