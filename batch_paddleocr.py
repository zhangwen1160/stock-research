"""PaddleOCR 批量识别 PDF 转 TXT - 中文最强OCR"""
from paddleocr import PaddleOCR
import fitz, os, time
from io import BytesIO
import numpy as np

print('初始化 PaddleOCR 中文模型...')
ocr = PaddleOCR(lang='ch')
print('模型就绪\n')

pdf_path = r'D:\学习文件\鹿鼎公\超级鹿鼎公资料集.pdf'
out_path = r'C:\Users\86176\WorkBuddy\鹿鼎公_全本.txt'

doc = fitz.open(pdf_path)
total = len(doc)

with open(out_path, 'w', encoding='utf-8') as f:
    f.write('=' * 60 + '\n')
    f.write('超级鹿鼎公资料集\n')
    f.write(f'总页数: {total}\n')
    f.write('=' * 60 + '\n\n')
    
    for i in range(total):
        pix = doc[i].get_pixmap(dpi=200)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if pix.n == 4:
            img = img[:, :, :3]
        
        result = ocr.ocr(img, cls=False)
        lines = []
        if result and result[0]:
            for line in result[0]:
                text = line[1][0]
                lines.append(text)
        
        text = '\n'.join(lines) if lines else '(空白)'
        
        f.write(f'\n{"=" * 60}\n')
        f.write(f'第 {i+1} 页\n')
        f.write(f'{"=" * 60}\n')
        f.write(text + '\n')
        
        if (i + 1) % 10 == 0:
            print(f'{i+1}/{total} ({(i+1)*100//total}%)')
            f.flush()

doc.close()
print(f'\n完成! {out_path}')
print(f'大小: {os.path.getsize(out_path)//1024} KB')
