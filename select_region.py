#!/usr/bin/env python3
"""
Script helper untuk memilih region screenshot dan koordinat pixel
Gunakan mouse untuk memilih area yang ingin di-screenshot
"""

import pyautogui
import time

print("=" * 60)
print("REGION SELECTOR - Pixel Alert Bot")
print("=" * 60)
print("\nPetunjuk:")
print("1. Posisikan mouse di pojok KIRI ATAS area yang ingin di-screenshot")
print("2. Tekan ENTER untuk capture koordinat")
print("3. Posisikan mouse di pojok KANAN BAWAH area yang ingin di-screenshot")
print("4. Tekan ENTER untuk capture koordinat")
print("5. Posisikan mouse di pixel yang ingin dideteksi warnanya")
print("6. Tekan ENTER untuk capture koordinat")
print("\nTekan Ctrl+C untuk membatalkan")
print("=" * 60)

try:
    # Step 1: Pojok kiri atas
    print("\n[1/3] Posisikan mouse di pojok KIRI ATAS area screenshot...")
    print("      Tekan ENTER saat sudah di posisi yang benar")
    input()
    top_left = pyautogui.position()
    print(f"      ✓ Pojok kiri atas: ({top_left.x}, {top_left.y})")
    
    # Step 2: Pojok kanan bawah
    print("\n[2/3] Posisikan mouse di pojok KANAN BAWAH area screenshot...")
    print("      Tekan ENTER saat sudah di posisi yang benar")
    input()
    bottom_right = pyautogui.position()
    print(f"      ✓ Pojok kanan bawah: ({bottom_right.x}, {bottom_right.y})")
    
    # Hitung width dan height
    width = bottom_right.x - top_left.x
    height = bottom_right.y - top_left.y
    
    if width <= 0 or height <= 0:
        print("\n✗ Error: Pojok kanan bawah harus di bawah dan kanan dari pojok kiri atas!")
        exit(1)
    
    # Step 3: Pixel untuk deteksi
    print("\n[3/3] Posisikan mouse di pixel yang ingin dideteksi warnanya...")
    print("      Tekan ENTER saat sudah di posisi yang benar")
    input()
    pixel_pos = pyautogui.position()
    pixel_color = pyautogui.pixel(pixel_pos.x, pixel_pos.y)
    print(f"      ✓ Pixel: ({pixel_pos.x}, {pixel_pos.y})")
    print(f"      ✓ Warna: RGB{pixel_color}")
    
    # Tampilkan hasil
    print("\n" + "=" * 60)
    print("HASIL KONFIGURASI:")
    print("=" * 60)
    print(f"\n# Koordinat pixel untuk deteksi:")
    print(f"PIXEL_X = {pixel_pos.x}")
    print(f"PIXEL_Y = {pixel_pos.y}")
    print(f"TARGET_COLOR = {pixel_color}  # RGB warna pixel saat ini")
    
    print(f"\n# Region untuk screenshot:")
    print(f"SCREENSHOT_REGION = ({top_left.x}, {top_left.y}, {width}, {height})")
    print(f"# Format: (left, top, width, height)")
    print(f"# Left: {top_left.x}, Top: {top_left.y}, Width: {width}, Height: {height}")
    
    print("\n" + "=" * 60)
    print("Cara menggunakan:")
    print("=" * 60)
    print("1. Copy nilai di atas ke file pixel_alert.py")
    print("2. Sesuaikan TARGET_COLOR jika perlu (warna yang ingin dideteksi)")
    print("3. Sesuaikan TOLERANCE jika warna tidak tepat (default: 30)")
    print("\nContoh konfigurasi lengkap:")
    print(f"PIXEL_X = {pixel_pos.x}")
    print(f"PIXEL_Y = {pixel_pos.y}")
    print(f"TARGET_COLOR = {pixel_color}")
    print(f"TOLERANCE = 30")
    print(f"SCREENSHOT_REGION = ({top_left.x}, {top_left.y}, {width}, {height})")
    print("=" * 60)
    
except KeyboardInterrupt:
    print("\n\nDibatalkan oleh user.")
except Exception as e:
    print(f"\n✗ Error: {e}")

