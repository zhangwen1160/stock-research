"""批量OCR PDF转TXT - 全412页"""
import fitz, pytesseract, os
from PIL import Image, ImageOps
import time

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

pdf_path = r'D:\学习文件\鹿鼎公\超级鹿鼎公资料集.pdf'
out_path = r'C:\Users\86176\WorkBuddy\鹿鼎公_资料集_OCR提取.txt'

doc = fitz.open(pdf_path)
total = len(doc)
print(f'共 {total} 页，开始OCR...')

with open(out_path, 'w', encoding='utf-8') as f:
    f.write('=' * 60 + '\n')
    f.write('超级鹿鼎公资料集 - OCR文本提取\n')
    f.write(f'总页数: {total} | 时间: {time.strftime("%Y-%m-%d %H:%M")}\n')
    f.write('=' * 60 + '\n\n')
    
    for i in range(total):
        # 渲染页面为图片
        pix = doc[i].get_pixmap(dpi=200)
        img_data = pix.tobytes('png')
        
        # 用PIL打开并预处理
        from io import BytesIO
        img = Image.open(BytesIO(img_data)).convert('L')
        img = ImageOps.autocontrast(img, cutoff=2)
        
        # OCR
        text = pytesseract.image_to_string(img, lang='chi_sim+eng', config='--psm 6')
        
        # 写入
        f.write(f'\n{"=" * 60}\n')
        f.write(f'第 {i+1} 页\n')
        f.write(f'{"=" * 60}\n')
        f.write(text.strip() + '\n')
        
        if (i + 1) % 20 == 0:
            print(f'进度: {i+1}/{total} ({(i+1)*100//total}%)')
            f.flush()

doc.close()
print(f'\n完成! 输出: {out_path}')
print(f'文件大小: {os.path.getsize(out_path)} bytes')
