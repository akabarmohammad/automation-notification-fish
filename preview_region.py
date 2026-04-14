#!/usr/bin/env python3
"""
Tool untuk preview dan test region screenshot
Mengambil screenshot sesuai region yang dikonfigurasi dan menyimpannya
"""

import pyautogui
from PIL import Image
import sys

# Import konfigurasi dari pixel_alert.py
try:
    sys.path.insert(0, '.')
    from pixel_alert import SCREENSHOT_REGION, PIXEL_X, PIXEL_Y, TARGET_COLOR
except ImportError:
    print("Error: Tidak bisa import konfigurasi dari pixel_alert.py")
    print("Pastikan file pixel_alert.py ada di direktori yang sama")
    exit(1)

print("=" * 70)
print("REGION PREVIEW TOOL")
print("=" * 70)
print(f"\nKonfigurasi saat ini:")
print(f"  SCREENSHOT_REGION = {SCREENSHOT_REGION}")
print(f"  PIXEL_X = {PIXEL_X}")
print(f"  PIXEL_Y = {PIXEL_Y}")
print(f"  TARGET_COLOR = {TARGET_COLOR}")
print("\nMengambil screenshot...")

try:
    # Ambil screenshot sesuai region
    left, top, width, height = SCREENSHOT_REGION
    screenshot = pyautogui.screenshot(region=SCREENSHOT_REGION)
    
    # Simpan preview
    filename = "preview_region.png"
    screenshot.save(filename)
    
    print(f"✓ Screenshot berhasil disimpan sebagai: {filename}")
    print(f"\nArea screenshot:")
    print(f"  Pojok kiri atas: ({left}, {top})")
    print(f"  Pojok kanan bawah: ({left + width}, {top + height})")
    print(f"  Ukuran: {width} x {height} pixel")
    
    # Cek apakah pixel yang dideteksi ada di dalam region
    if left <= PIXEL_X <= (left + width) and top <= PIXEL_Y <= (top + height):
        print(f"\n✓ Pixel ({PIXEL_X}, {PIXEL_Y}) ADA di dalam region screenshot")
    else:
        print(f"\n⚠ Pixel ({PIXEL_X}, {PIXEL_Y}) DI LUAR region screenshot!")
        print(f"  Region: X={left} sampai {left+width}, Y={top} sampai {top+height}")
    
    # Cek warna pixel saat ini
    try:
        current_color = pyautogui.pixel(PIXEL_X, PIXEL_Y)
        print(f"\nWarna pixel saat ini: RGB{current_color}")
        print(f"Target warna: RGB{TARGET_COLOR}")
        
        # Hitung perbedaan
        r_diff = abs(current_color[0] - TARGET_COLOR[0])
        g_diff = abs(current_color[1] - TARGET_COLOR[1])
        b_diff = abs(current_color[2] - TARGET_COLOR[2])
        max_diff = max(r_diff, g_diff, b_diff)
        
        print(f"Perbedaan maksimal: {max_diff}")
        if max_diff <= 30:
            print("✓ Warna cukup mirip (dalam toleransi)")
        else:
            print("⚠ Warna berbeda cukup jauh, mungkin perlu adjust TARGET_COLOR atau TOLERANCE")
    except Exception as e:
        print(f"\n⚠ Tidak bisa membaca warna pixel: {e}")
    
    print(f"\nBuka file {filename} untuk melihat preview area screenshot")
    print("=" * 70)
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    print("\nPastikan:")
    print("  1. Koordinat region valid (tidak negatif)")
    print("  2. Region tidak melebihi ukuran layar")
    print("  3. pyautogui bisa mengakses display")

