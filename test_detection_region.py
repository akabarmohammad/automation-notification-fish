#!/usr/bin/env python3
"""
Script untuk test dan preview region deteksi teks
Menyimpan screenshot region ke file lokal tanpa kirim ke Discord
"""

import pyautogui
import time
from PIL import Image
import sys

# Import konfigurasi dari loop_screenshot_dc.py
try:
    sys.path.insert(0, '.')
    # Import dari loop_screenshot_dc.py
    from loop_screenshot_dc import DETECTION_REGION, CLICK_X, CLICK_Y
except ImportError:
    # Fallback jika tidak bisa import
    DETECTION_REGION = (16, 306, 335, 30)
    CLICK_X, CLICK_Y = 137, 93
    print("⚠ Menggunakan konfigurasi default")

print("=" * 60)
print("TEST DETECTION REGION")
print("=" * 60)
print(f"\nDetection Region: {DETECTION_REGION}")
print(f"  Pojok kiri atas: ({DETECTION_REGION[0]}, {DETECTION_REGION[1]})")
print(f"  Pojok kanan bawah: ({DETECTION_REGION[0] + DETECTION_REGION[2]}, {DETECTION_REGION[1] + DETECTION_REGION[3]})")
print(f"  Ukuran: {DETECTION_REGION[2]} x {DETECTION_REGION[3]} pixel")
print(f"\nKlik sebelum screenshot: 2x di ({CLICK_X}, {CLICK_Y})")
print("\nMengambil screenshot...")

try:
    # Klik 2x sebelum screenshot (sama seperti loop_screenshot_dc.py)
    print(f"  Klik 2x di ({CLICK_X}, {CLICK_Y})...")
    pyautogui.click(CLICK_X, CLICK_Y, clicks=2, interval=0.1)
    time.sleep(0.3)
    
    # Ambil screenshot dari detection region
    screenshot = pyautogui.screenshot(region=DETECTION_REGION)
    
    # Simpan ke file
    filename = "detection_region_preview.png"
    screenshot.save(filename)
    
    print(f"✓ Screenshot berhasil disimpan sebagai: {filename}")
    print(f"\nBuka file '{filename}' untuk melihat region yang dideteksi")
    print(f"\nUkuran gambar: {screenshot.size[0]} x {screenshot.size[1]} pixel")
    
    # Tampilkan info pixel di beberapa titik
    print("\nSample pixel colors di beberapa titik:")
    sample_points = [
        (10, 10),
        (DETECTION_REGION[2] // 2, DETECTION_REGION[3] // 2),
        (DETECTION_REGION[2] - 10, DETECTION_REGION[3] - 10),
    ]
    
    for x, y in sample_points:
        try:
            # Koordinat absolut
            abs_x = DETECTION_REGION[0] + x
            abs_y = DETECTION_REGION[1] + y
            color = pyautogui.pixel(abs_x, abs_y)
            print(f"  Pixel ({abs_x}, {abs_y}): RGB{color}")
        except:
            print(f"  Pixel ({x}, {y}): Tidak bisa dibaca")
    
    print("\n" + "=" * 60)
    print("Selesai! Buka file detection_region_preview.png untuk melihat hasilnya")
    print("=" * 60)
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()

