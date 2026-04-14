#!/usr/bin/env python3
"""
Script sederhana untuk melihat koordinat mouse dan warna pixel secara real-time
Tekan Ctrl+C untuk berhenti
"""

import pyautogui
import time
import sys

print("=" * 60)
print("MOUSE POSITION & PIXEL COLOR TRACKER")
print("=" * 60)
print("\nGerakkan mouse untuk melihat koordinat dan warna pixel")
print("Tekan Ctrl+C untuk berhenti")
print("=" * 60)
print()

try:
    last_pos = None
    while True:
        current_pos = pyautogui.position()
        try:
            current_color = pyautogui.pixel(current_pos.x, current_pos.y)
        except:
            current_color = "N/A"
        
        # Hanya update jika posisi berubah
        if current_pos != last_pos:
            # Clear line dan print ulang
            sys.stdout.write('\r' + ' ' * 80)  # Clear line
            sys.stdout.write(f'\rX: {current_pos.x:4d} | Y: {current_pos.y:4d} | RGB: {current_color}')
            sys.stdout.flush()
            last_pos = current_pos
        
        time.sleep(0.05)  # Update setiap 0.05 detik (sangat cepat)
        
except KeyboardInterrupt:
    print("\n\n" + "=" * 60)
    print("Selesai!")
    print("=" * 60)

