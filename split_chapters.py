"""鹿鼎公文集 9章分拆"""
with open(r'D:\学习文件\鹿鼎公\鹿鼎公文集.txt','r',encoding='utf-8') as f:
    lines=f.readlines()

chapters = [
    ('第1章_投资理念', 159, 1200),
    ('第2章_技术分析及交易', 1200, 1520),
    ('第3章_大盘和个股', 1520, 2706),
    ('第4章_关于风险', 2706, 2900),
    ('第5章_产业与周期', 2900, 3984),
    ('第6章_煤炭和电力能源', 3984, 5454),
    ('第7章_人口与趋势', 5454, 5692),
    ('第8章_局势及竞争', 5692, 6191),
    ('第9章_闲言碎语', 6191, len(lines)),
]

import os
outdir = r'C:\Users\86176\WorkBuddy\鹿鼎公_章节'
os.makedirs(outdir, exist_ok=True)

for fname in os.listdir(outdir):
    os.remove(os.path.join(outdir, fname))

total_size = 0
for name, start, end in chapters:
    text = ''.join(lines[start-1:end])
    outpath = os.path.join(outdir, name + '.md')
    hdr = name.replace('_', ' ')
    with open(outpath, 'w', encoding='utf-8') as fw:
        fw.write('# ' + hdr + '\n\n')
        fw.write(text)
    sz = os.path.getsize(outpath)
    total_size += sz
    print(name + ': ' + str(sz // 1024) + ' KB')

print('Total: ' + str(total_size // 1024) + ' KB')
print('Done: ' + outdir)
