#!/usr/bin/env python3
"""Script untuk test webhook Discord dan pixel detection"""

import requests
import pyautogui
import time
from io import BytesIO

# Konfigurasi dari pixel_alert.py (lebih aman, tidak hardcode webhook)
try:
    import sys
    sys.path.insert(0, '.')
    from pixel_alert import WEBHOOK_URL, PIXEL_X, PIXEL_Y, TARGET_COLOR, TOLERANCE
except Exception as e:
    print(f"✗ Error: Tidak bisa import konfigurasi dari pixel_alert.py: {e}")
    print("  Pastikan kamu sudah isi WEBHOOK_URL di pixel_alert.py (lokal) dan jalankan dari folder repo.")
    raise

print("=" * 50)
print("TEST WEBHOOK DISCORD & PIXEL DETECTION")
print("=" * 50)

# Test 1: Cek pixel
print("\n[TEST 1] Cek Pixel Access...")
try:
    current_pixel = pyautogui.pixel(PIXEL_X, PIXEL_Y)
    print(f"✓ Pixel ({PIXEL_X}, {PIXEL_Y}) bisa diakses")
    print(f"  Warna saat ini: RGB{current_pixel}")
    print(f"  Target warna: RGB{TARGET_COLOR}")
    print(f"  Toleransi: {TOLERANCE}")
    
    matches = pyautogui.pixelMatchesColor(PIXEL_X, PIXEL_Y, TARGET_COLOR, tolerance=TOLERANCE)
    if matches:
        print("  ✓ Warna COCOK dengan target!")
    else:
        print("  ✗ Warna TIDAK cocok dengan target")
        # Hitung jarak warna
        r_diff = abs(current_pixel[0] - TARGET_COLOR[0])
        g_diff = abs(current_pixel[1] - TARGET_COLOR[1])
        b_diff = abs(current_pixel[2] - TARGET_COLOR[2])
        max_diff = max(r_diff, g_diff, b_diff)
        print(f"  Perbedaan maksimal: {max_diff} (toleransi: {TOLERANCE})")
except Exception as e:
    print(f"✗ Error akses pixel: {e}")
    exit(1)

# Test 2: Test webhook Discord
print("\n[TEST 2] Test Webhook Discord...")
try:
    payload = {
        'content': f'🧪 **TEST WEBHOOK**\nWaktu: {time.strftime("%Y-%m-%d %H:%M:%S")}\nPixel ({PIXEL_X}, {PIXEL_Y}): RGB{current_pixel}'
    }
    
    response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
    
    if response.status_code in (200, 204):
        print("✓ Webhook Discord BERHASIL!")
        print(f"  Status: {response.status_code}")
    else:
        print(f"✗ Webhook Discord GAGAL!")
        print(f"  Status: {response.status_code}")
        print(f"  Response: {response.text}")
except requests.exceptions.RequestException as e:
    print(f"✗ Error koneksi ke Discord: {e}")
    print("  Pastikan internet terhubung dan webhook URL valid")

# Test 3: Test screenshot
print("\n[TEST 3] Test Screenshot...")
try:
    screenshot = pyautogui.screenshot(region=(200, 100, 800, 600))
    print("✓ Screenshot berhasil diambil")
    
    # Test kirim screenshot
    print("\n[TEST 4] Test Kirim Screenshot ke Discord...")
    img_byte_arr = BytesIO()
    screenshot.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    
    files = {'file': ('test.png', img_byte_arr, 'image/png')}
    payload = {
        'content': f'📸 **TEST SCREENSHOT**\nWaktu: {time.strftime("%Y-%m-%d %H:%M:%S")}'
    }
    
    response = requests.post(WEBHOOK_URL, data=payload, files=files, timeout=10)
    
    if response.status_code in (200, 204):
        print("✓ Screenshot berhasil dikirim ke Discord!")
    else:
        print(f"✗ Gagal kirim screenshot: {response.status_code}")
        print(f"  Response: {response.text}")
except Exception as e:
    print(f"✗ Error screenshot: {e}")

print("\n" + "=" * 50)
print("TEST SELESAI")
print("=" * 50)

