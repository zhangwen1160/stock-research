"""
OCR pages 201-350 of 鹿鼎公 PDF using EasyOCR.
Resumable - skips already processed pages.
"""
import os
import json
import easyocr

INPUT_DIR = r"c:\Users\86176\WorkBuddy\鹿鼎公_pages"
OUTPUT_DIR = r"c:\Users\86176\WorkBuddy\ocr_results"
START_PAGE = 201
END_PAGE = 350

os.makedirs(OUTPUT_DIR, exist_ok=True)

reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)

total = END_PAGE - START_PAGE + 1
done = 0
errors = 0

for page_num in range(START_PAGE, END_PAGE + 1):
    out_file = os.path.join(OUTPUT_DIR, f"page_{page_num:04d}.json")
    if os.path.exists(out_file) and os.path.getsize(out_file) > 10:
        done += 1
        continue
    
    img_file = os.path.join(INPUT_DIR, f"p{page_num:04d}.png")
    if not os.path.exists(img_file):
        print(f"  SKIP page {page_num}: image not found")
        continue
    
    try:
        results = reader.readtext(img_file, detail=0, paragraph=True)
        with open(out_file, 'w', encoding='utf-8') as f:
            json.dump({'page': page_num, 'text': results}, f, ensure_ascii=False, indent=2)
        done += 1
    except Exception as e:
        errors += 1
        print(f"  ERROR page {page_num}: {e}")
    
    if done % 10 == 0:
        print(f"  Progress: {done}/{total} pages (errors: {errors})")

print(f"\nDone! Processed {done} pages, {errors} errors.")
print(f"Results in: {OUTPUT_DIR}")
