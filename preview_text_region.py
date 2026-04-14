#!/usr/bin/env python3
"""
Script untuk preview region yang akan diambil teksnya
Mengambil screenshot besar dan menandai area deteksi teks
"""

import pyautogui
import time
from PIL import Image, ImageDraw
import sys

# Import konfigurasi
try:
    sys.path.insert(0, '.')
    from loop_screenshot_dc import DETECTION_REGION, SCREENSHOT_REGION, CLICK_X, CLICK_Y
except ImportError:
    DETECTION_REGION = (16, 306, 335, 30)
    SCREENSHOT_REGION = (11, 126, 372, 257)
    CLICK_X, CLICK_Y = 137, 93
    print("⚠ Menggunakan konfigurasi default")

print("=" * 60)
print("PREVIEW TEXT DETECTION REGION")
print("=" * 60)
print(f"\nDetection Region (untuk ambil teks):")
print(f"  {DETECTION_REGION}")
print(f"  Pojok kiri atas: ({DETECTION_REGION[0]}, {DETECTION_REGION[1]})")
print(f"  Pojok kanan bawah: ({DETECTION_REGION[0] + DETECTION_REGION[2]}, {DETECTION_REGION[1] + DETECTION_REGION[3]})")
print(f"  Ukuran: {DETECTION_REGION[2]} x {DETECTION_REGION[3]} pixel")
print(f"\nScreenshot Region (untuk kirim ke Discord):")
print(f"  {SCREENSHOT_REGION}")
print(f"\nKlik sebelum screenshot: 2x di ({CLICK_X}, {CLICK_Y})")
print("\nMengambil screenshot...")

try:
    # Klik 2x sebelum screenshot
    print(f"  Klik 2x di ({CLICK_X}, {CLICK_Y})...")
    pyautogui.click(CLICK_X, CLICK_Y, clicks=2, interval=0.1)
    time.sleep(0.3)
    
    # Ambil screenshot dari SCREENSHOT_REGION (region besar)
    screenshot_full = pyautogui.screenshot(region=SCREENSHOT_REGION)
    
    # Ambil screenshot dari DETECTION_REGION (region teks)
    screenshot_text = pyautogui.screenshot(region=DETECTION_REGION)
    
    # Buat gambar dengan highlight area deteksi
    img_with_highlight = screenshot_full.copy()
    draw = ImageDraw.Draw(img_with_highlight)
    
    # Hitung posisi relatif DETECTION_REGION dalam SCREENSHOT_REGION
    # DETECTION_REGION adalah koordinat absolut, SCREENSHOT_REGION juga koordinat absolut
    rel_x = DETECTION_REGION[0] - SCREENSHOT_REGION[0]
    rel_y = DETECTION_REGION[1] - SCREENSHOT_REGION[1]
    
    # Gambar rectangle merah untuk highlight area deteksi
    draw.rectangle(
        [(rel_x, rel_y), (rel_x + DETECTION_REGION[2], rel_y + DETECTION_REGION[3])],
        outline="red",
        width=3
    )
    
    # Tambahkan label
    try:
        from PIL import ImageFont
        # Coba gunakan font default
        font = ImageFont.load_default()
    except:
        font = None
    
    draw.text(
        (rel_x + 5, rel_y + 5),
        "TEXT DETECTION AREA",
        fill="red",
        font=font
    )
    
    # Simpan file
    filename_full = "preview_full_with_highlight.png"
    filename_text = "preview_text_region_only.png"
    
    img_with_highlight.save(filename_full)
    screenshot_text.save(filename_text)
    
    print(f"\n✓ Screenshot berhasil disimpan:")
    print(f"  - {filename_full} (region besar dengan highlight area deteksi)")
    print(f"  - {filename_text} (hanya region teks yang dideteksi)")
    
    print(f"\nUkuran region teks: {DETECTION_REGION[2]} x {DETECTION_REGION[3]} pixel")
    print(f"Posisi relatif dalam screenshot: ({rel_x}, {rel_y})")
    
    # Cek apakah region teks ada di dalam screenshot region
    if (rel_x >= 0 and rel_y >= 0 and 
        rel_x + DETECTION_REGION[2] <= SCREENSHOT_REGION[2] and
        rel_y + DETECTION_REGION[3] <= SCREENSHOT_REGION[3]):
        print("✓ Region teks berada di dalam screenshot region")
    else:
        print("⚠ Region teks berada di luar screenshot region!")
        print(f"   Pastikan DETECTION_REGION berada di dalam SCREENSHOT_REGION")
    
    print("\n" + "=" * 60)
    print("Buka file preview_full_with_highlight.png untuk melihat area yang di-highlight")
    print("Buka file preview_text_region_only.png untuk melihat hanya region teks")
    print("=" * 60)
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()

