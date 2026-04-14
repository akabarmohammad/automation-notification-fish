#!/usr/bin/env python3
"""
Tool untuk melihat koordinat mouse secara real-time
Gunakan ini untuk menentukan region screenshot dan pixel yang ingin dideteksi
"""

import pyautogui
import time
import sys

print("=" * 70)
print("MOUSE POSITION TRACKER")
print("=" * 70)
print("\nPetunjuk:")
print("1. Gerakkan mouse ke pojok KIRI ATAS area yang ingin di-screenshot")
print("2. Catat koordinat X dan Y yang muncul")
print("3. Gerakkan mouse ke pojok KANAN BAWAH area yang ingin di-screenshot")
print("4. Catat koordinat X dan Y yang muncul")
print("5. Gerakkan mouse ke pixel yang ingin dideteksi warnanya")
print("6. Catat koordinat X, Y, dan warna RGB yang muncul")
print("\nTekan Ctrl+C untuk berhenti")
print("=" * 70)
print("\nKoordinat Mouse (Real-time):")
print("-" * 70)

try:
    last_pos = None
    while True:
        current_pos = pyautogui.position()
        current_color = pyautogui.pixel(current_pos.x, current_pos.y)
        
        # Hanya update jika posisi berubah
        if current_pos != last_pos:
            # Clear line dan print ulang
            sys.stdout.write('\r' + ' ' * 70)  # Clear line
            sys.stdout.write(f'\rX: {current_pos.x:4d} | Y: {current_pos.y:4d} | RGB: {current_color}')
            sys.stdout.flush()
            last_pos = current_pos
        
        time.sleep(0.1)  # Update setiap 0.1 detik
        
except KeyboardInterrupt:
    print("\n\n" + "=" * 70)
    print("Selesai!")
    print("=" * 70)
    print("\nGunakan koordinat yang sudah dicatat untuk mengisi:")
    print("  - PIXEL_X dan PIXEL_Y: koordinat pixel yang ingin dideteksi")
    print("  - TARGET_COLOR: warna RGB pixel tersebut")
    print("  - SCREENSHOT_REGION: (left, top, width, height)")
    print("\nContoh:")
    print("  Jika pojok kiri atas = (200, 100)")
    print("  Jika pojok kanan bawah = (1000, 700)")
    print("  Maka: SCREENSHOT_REGION = (200, 100, 800, 600)")
    print("        (width = 1000-200 = 800, height = 700-100 = 600)")
    print("=" * 70)

