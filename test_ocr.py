#!/usr/bin/env python3
"""
Script test OCR - hanya menampilkan hasil di console, tidak kirim ke Discord
"""

import pyautogui
import sys
import time
from PIL import Image, ImageEnhance, ImageOps, ImageDraw
import numpy as np

# Import konfigurasi dari loop_screenshot_dc.py
try:
    sys.path.insert(0, '.')
    from loop_screenshot_dc import DETECTION_REGION, ocr_text_from_pil, clean_ocr_text
    from pixel_alert import SCREENSHOT_REGION
except ImportError:
    print("Error: Tidak bisa import dari loop_screenshot_dc.py")
    print("Pastikan file loop_screenshot_dc.py ada di direktori yang sama")
    exit(1)

# Koordinat untuk klik sebelum screenshot (edit sesuai kebutuhan)
CLICK_X, CLICK_Y = 137, 93  # Default, bisa diubah

print("=" * 70)
print("TEST OCR - TIDAK KIRIM KE DISCORD")
print("=" * 70)
print(f"\nKlik sebelum screenshot: 2x di ({CLICK_X}, {CLICK_Y})")
print(f"\nScreenshot Region: {SCREENSHOT_REGION}")
print(f"  Pojok kiri atas: ({SCREENSHOT_REGION[0]}, {SCREENSHOT_REGION[1]})")
print(f"  Pojok kanan bawah: ({SCREENSHOT_REGION[0] + SCREENSHOT_REGION[2]}, {SCREENSHOT_REGION[1] + SCREENSHOT_REGION[3]})")
print(f"\nDetection Region (area teks yang dideteksi): {DETECTION_REGION}")
print(f"  Pojok kiri atas: ({DETECTION_REGION[0]}, {DETECTION_REGION[1]})")
print(f"  Pojok kanan bawah: ({DETECTION_REGION[0] + DETECTION_REGION[2]}, {DETECTION_REGION[1] + DETECTION_REGION[3]})")
print(f"  Ukuran: {DETECTION_REGION[2]} x {DETECTION_REGION[3]} pixel")
print("\nTekan Ctrl+C untuk berhenti")
print("=" * 70)
print()

counter = 0

try:
    while True:
        counter += 1
        print(f"[Test #{counter}] Mengambil screenshot dari detection region...")
        
        try:
            # Klik 2x sebelum screenshot
            print(f"  Klik 2x di ({CLICK_X}, {CLICK_Y})...")
            pyautogui.click(CLICK_X, CLICK_Y, clicks=2, interval=0.1)
            time.sleep(0.3)  # Tunggu sedikit setelah klik
            
            # Ambil screenshot besar untuk visualisasi
            screenshot_full = pyautogui.screenshot(region=SCREENSHOT_REGION)
            
            # Ambil screenshot dari detection region untuk OCR
            screenshot_text = pyautogui.screenshot(region=DETECTION_REGION)
            
            # Buat visualisasi: highlight detection region di screenshot besar
            img_with_highlight = screenshot_full.copy()
            draw = ImageDraw.Draw(img_with_highlight)
            
            # Hitung posisi detection region relatif terhadap screenshot region
            # Detection region adalah koordinat absolut, perlu dikurangi offset screenshot region
            rel_x1 = DETECTION_REGION[0] - SCREENSHOT_REGION[0]
            rel_y1 = DETECTION_REGION[1] - SCREENSHOT_REGION[1]
            rel_x2 = rel_x1 + DETECTION_REGION[2]
            rel_y2 = rel_y1 + DETECTION_REGION[3]
            
            # Gambar rectangle highlight (merah transparan)
            draw.rectangle([rel_x1, rel_y1, rel_x2, rel_y2], outline="red", width=3)
            # Tambahkan label
            draw.text((rel_x1 + 5, rel_y1 + 5), "DETECTION REGION", fill="red")
            
            # Simpan screenshot
            filename_text = f"test_ocr_text_{counter}.png"
            screenshot_text.save(filename_text)
            print(f"  ✓ Screenshot text region disimpan sebagai: {filename_text}")
            
            filename_highlight = f"test_ocr_highlight_{counter}.png"
            img_with_highlight.save(filename_highlight)
            print(f"  ✓ Screenshot dengan highlight disimpan sebagai: {filename_highlight}")
            print(f"     (Area merah menunjukkan region yang dideteksi)")
            
            # OCR
            print("  Melakukan OCR...")
            ocr_text_raw = ocr_text_from_pil(screenshot_text)
            
            if ocr_text_raw:
                print(f"\n  📝 Hasil OCR RAW:")
                print(f"  '{ocr_text_raw}'")
                
                # Clean text
                ocr_text_cleaned = clean_ocr_text(ocr_text_raw)
                
                if ocr_text_cleaned:
                    print(f"\n  ✨ Hasil OCR CLEANED:")
                    print(f"  '{ocr_text_cleaned}'")
                else:
                    print(f"\n  ⚠ Cleaned text kosong (mungkin tidak mengandung 'obtained a')")
            else:
                print(f"  ✗ OCR tidak menghasilkan teks")
                print(f"     Pastikan tesseract terpasang dan region berisi teks")
            
            print("\n" + "-" * 70 + "\n")
            
            # Tunggu 3 detik sebelum test berikutnya
            import time
            time.sleep(3)
            
        except KeyboardInterrupt:
            raise
        except Exception as e:
            print(f"  ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            import time
            time.sleep(3)
        
except KeyboardInterrupt:
    print("\n" + "=" * 70)
    print(f"Test dihentikan. Total test: {counter}")
    print("=" * 70)

