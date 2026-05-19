"""
Batch OCR script for 鹿鼎公 PDF pages using EasyOCR.
Processes all 412 PNG pages with Chinese + English recognition.
Uses multiprocessing for speed. Resumable - skips already processed pages.
"""
import os
import json
from multiprocessing import Pool, cpu_count
import sys

# EasyOCR is loaded per-worker to avoid serialization issues
INPUT_DIR = r"c:\Users\86176\WorkBuddy\鹿鼎公_pages"
OUTPUT_DIR = r"c:\Users\86176\WorkBuddy\ocr_results"
LANGUAGES = ['ch_sim', 'en']


def get_reader():
    """Lazy-load EasyOCR reader in each worker process."""
    import easyocr
    return easyocr.Reader(LANGUAGES, gpu=False)


def ocr_page(args):
    """OCR a single page. Returns (page_num, text_lines, error)."""
    page_num, filepath = args
    
    # Check if already processed
    out_file = os.path.join(OUTPUT_DIR, f"page_{page_num:04d}.json")
    if os.path.exists(out_file):
        try:
            with open(out_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return (page_num, data.get('text', []), None, True)
        except:
            pass  # Corrupted file, re-process
    
    try:
        reader = get_reader()
        results = reader.readtext(filepath, detail=0, paragraph=True)
        
        # Save result
        with open(out_file, 'w', encoding='utf-8') as f:
            json.dump({'page': page_num, 'text': results}, f, ensure_ascii=False, indent=2)
        
        return (page_num, results, None, False)
    except Exception as e:
        return (page_num, [], str(e), False)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Get all PNG files sorted by page number
    files = []
    for f in os.listdir(INPUT_DIR):
        if f.endswith('.png') and f.startswith('p'):
            try:
                page_num = int(f[1:5])  # p0001 -> 1
                filepath = os.path.join(INPUT_DIR, f)
                files.append((page_num, filepath))
            except ValueError:
                continue
    
    files.sort(key=lambda x: x[0])
    print(f"Found {len(files)} pages to process")
    
    # Check which pages are already done
    already_done = 0
    to_process = []
    for page_num, filepath in files:
        out_file = os.path.join(OUTPUT_DIR, f"page_{page_num:04d}.json")
        if os.path.exists(out_file) and os.path.getsize(out_file) > 10:
            already_done += 1
        else:
            to_process.append((page_num, filepath))
    
    print(f"Already processed: {already_done}")
    print(f"Remaining: {len(to_process)}")
    
    if not to_process:
        print("All pages already processed!")
        return
    
    # Process in parallel
    workers = min(cpu_count() // 2, 4)  # Limit to avoid memory issues
    print(f"Using {workers} workers")
    
    with Pool(workers) as pool:
        for i, (page_num, text, error, skipped) in enumerate(pool.imap_unordered(ocr_page, to_process)):
            if skipped:
                continue
            status = "OK" if error is None else f"ERROR: {error}"
            lines = len(text)
            if (i + 1) % 50 == 0 or error:
                print(f"  Progress: {i+1}/{len(to_process)} | Page {page_num}: {lines} lines [{status}]")
    
    print(f"\nComplete! Results saved to: {OUTPUT_DIR}")
    
    # Summary
    total_lines = 0
    for fname in os.listdir(OUTPUT_DIR):
        if fname.startswith('page_') and fname.endswith('.json'):
            with open(os.path.join(OUTPUT_DIR, fname), 'r', encoding='utf-8') as f:
                data = json.load(f)
            total_lines += len(data.get('text', []))
    
    print(f"Total pages: {len(files)}")
    print(f"Total text lines extracted: {total_lines}")


if __name__ == '__main__':
    main()
