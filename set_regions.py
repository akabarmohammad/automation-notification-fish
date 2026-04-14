#!/usr/bin/env python3
"""
Script helper untuk mengatur region screenshot dan region deteksi teks
"""

import pyautogui
import time

print("=" * 70)
print("REGION CONFIGURATION TOOL")
print("=" * 70)
print("\nPetunjuk:")
print("1. Posisikan mouse di pojok KIRI ATAS area screenshot yang ingin dikirim ke Discord")
print("2. Tekan ENTER untuk capture koordinat")
print("3. Posisikan mouse di pojok KANAN BAWAH area screenshot yang ingin dikirim ke Discord")
print("4. Tekan ENTER untuk capture koordinat")
print("5. Posisikan mouse di pojok KIRI ATAS area teks yang ingin dideteksi")
print("6. Tekan ENTER untuk capture koordinat")
print("7. Posisikan mouse di pojok KANAN BAWAH area teks yang ingin dideteksi")
print("8. Tekan ENTER untuk capture koordinat")
print("\nTekan Ctrl+C untuk membatalkan")
print("=" * 70)

try:
    # Step 1-2: Region screenshot (untuk dikirim ke Discord)
    print("\n[1/4] Posisikan mouse di pojok KIRI ATAS area SCREENSHOT yang ingin dikirim...")
    print("      Tekan ENTER saat sudah di posisi yang benar")
    input()
    screenshot_top_left = pyautogui.position()
    print(f"      ✓ Pojok kiri atas screenshot: ({screenshot_top_left.x}, {screenshot_top_left.y})")
    
    print("\n[2/4] Posisikan mouse di pojok KANAN BAWAH area SCREENSHOT yang ingin dikirim...")
    print("      Tekan ENTER saat sudah di posisi yang benar")
    input()
    screenshot_bottom_right = pyautogui.position()
    print(f"      ✓ Pojok kanan bawah screenshot: ({screenshot_bottom_right.x}, {screenshot_bottom_right.y})")
    
    # Hitung width dan height untuk screenshot region
    screenshot_width = screenshot_bottom_right.x - screenshot_top_left.x
    screenshot_height = screenshot_bottom_right.y - screenshot_top_left.y
    
    if screenshot_width <= 0 or screenshot_height <= 0:
        print("\n✗ Error: Pojok kanan bawah harus di bawah dan kanan dari pojok kiri atas!")
        exit(1)
    
    # Step 3-4: Region deteksi teks
    print("\n[3/4] Posisikan mouse di pojok KIRI ATAS area TEKS yang ingin dideteksi...")
    print("      Tekan ENTER saat sudah di posisi yang benar")
    input()
    text_top_left = pyautogui.position()
    print(f"      ✓ Pojok kiri atas teks: ({text_top_left.x}, {text_top_left.y})")
    
    print("\n[4/4] Posisikan mouse di pojok KANAN BAWAH area TEKS yang ingin dideteksi...")
    print("      Tekan ENTER saat sudah di posisi yang benar")
    input()
    text_bottom_right = pyautogui.position()
    print(f"      ✓ Pojok kanan bawah teks: ({text_bottom_right.x}, {text_bottom_right.y})")
    
    # Hitung width dan height untuk text detection region
    text_width = text_bottom_right.x - text_top_left.x
    text_height = text_bottom_right.y - text_top_left.y
    
    if text_width <= 0 or text_height <= 0:
        print("\n✗ Error: Pojok kanan bawah harus di bawah dan kanan dari pojok kiri atas!")
        exit(1)
    
    # Tampilkan hasil
    print("\n" + "=" * 70)
    print("HASIL KONFIGURASI:")
    print("=" * 70)
    
    print(f"\n# Region Screenshot (untuk dikirim ke Discord):")
    print(f"SCREENSHOT_REGION = ({screenshot_top_left.x}, {screenshot_top_left.y}, {screenshot_width}, {screenshot_height})")
    print(f"# Format: (left, top, width, height)")
    print(f"# Pojok kiri atas: ({screenshot_top_left.x}, {screenshot_top_left.y})")
    print(f"# Pojok kanan bawah: ({screenshot_bottom_right.x}, {screenshot_bottom_right.y})")
    print(f"# Ukuran: {screenshot_width} x {screenshot_height} pixel")
    
    print(f"\n# Region Deteksi Teks (untuk OCR):")
    print(f"DETECTION_REGION = ({text_top_left.x}, {text_top_left.y}, {text_width}, {text_height})")
    print(f"# Format: (left, top, width, height)")
    print(f"# Pojok kiri atas: ({text_top_left.x}, {text_top_left.y})")
    print(f"# Pojok kanan bawah: ({text_bottom_right.x}, {text_bottom_right.y})")
    print(f"# Ukuran: {text_width} x {text_height} pixel")
    
    print("\n" + "=" * 70)
    print("Cara menggunakan:")
    print("=" * 70)
    print("1. Copy nilai SCREENSHOT_REGION ke file pixel_alert.py (baris 16)")
    print("2. Copy nilai DETECTION_REGION ke file loop_screenshot_dc.py (baris 26)")
    print("\nAtau edit langsung di file tersebut dengan nilai di atas.")
    print("=" * 70)
    
except KeyboardInterrupt:
    print("\n\nDibatalkan oleh user.")
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()

