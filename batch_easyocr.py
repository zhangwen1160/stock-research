"""EasyOCR 批量识别 - 中文优化"""
import easyocr, fitz, os, time
from io import BytesIO

print('初始化 EasyOCR 中文模型...')
reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)
print('模型就绪')

pdf_path = r'D:\学习文件\鹿鼎公\超级鹿鼎公资料集.pdf'
out_path = r'C:\Users\86176\WorkBuddy\鹿鼎公_资料集_EasyOCR提取.txt'

doc = fitz.open(pdf_path)
total = len(doc)
print(f'共 {total} 页，开始提取...\n')

with open(out_path, 'w', encoding='utf-8') as f:
    f.write('=' * 60 + '\n')
    f.write('超级鹿鼎公资料集 - EasyOCR文本提取\n')
    f.write(f'总页数: {total} | 时间: {time.strftime("%Y-%m-%d %H:%M")}\n')
    f.write('=' * 60 + '\n\n')
    
    for i in range(total):
        # 渲染为图片
        pix = doc[i].get_pixmap(dpi=200)
        img_bytes = pix.tobytes('png')
        
        # EasyOCR识别
        result = reader.readtext(img_bytes, detail=0)
        text = '\n'.join(result) if result else '(空白/无文字)'
        
        # 写入
        f.write(f'\n{"=" * 60}\n')
        f.write(f'第 {i+1} 页\n')
        f.write(f'{"=" * 60}\n')
        f.write(text + '\n')
        
        if (i + 1) % 10 == 0:
            pct = (i+1)*100//total
            print(f'进度: {i+1}/{total} ({pct}%)')
            f.flush()

doc.close()
fsize = os.path.getsize(out_path)
print(f'\n完成! 文件: {out_path}')
print(f'大小: {fsize} bytes ({fsize//1024} KB)')
