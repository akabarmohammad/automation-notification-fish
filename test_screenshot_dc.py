#!/usr/bin/env python3
"""
Script test sederhana untuk kirim screenshot ke Discord
Tanpa cek warna, langsung kirim screenshot sesuai region yang dikonfigurasi
"""

import pyautogui
import requests
import time
from io import BytesIO
import sys

# Import konfigurasi dari pixel_alert.py
try:
    sys.path.insert(0, '.')
    from pixel_alert import WEBHOOK_URL, SCREENSHOT_REGION
except ImportError:
    print("Error: Tidak bisa import konfigurasi dari pixel_alert.py")
    print("Pastikan file pixel_alert.py ada di direktori yang sama")
    exit(1)

print("=" * 60)
print("TEST SCREENSHOT KE DISCORD")
print("=" * 60)
print(f"\nWebhook URL: {WEBHOOK_URL[:50]}...")
print(f"Region: {SCREENSHOT_REGION}")
print(f"Format: (left={SCREENSHOT_REGION[0]}, top={SCREENSHOT_REGION[1]}, width={SCREENSHOT_REGION[2]}, height={SCREENSHOT_REGION[3]})")
print("\nMengambil screenshot...")

try:
    # Ambil screenshot sesuai region
    screenshot = pyautogui.screenshot(region=SCREENSHOT_REGION)
    print("✓ Screenshot berhasil diambil")
    
    # Siapkan gambar di memory
    img_byte_arr = BytesIO()
    screenshot.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    print("✓ Gambar siap dikirim")
    
    # Kirim ke Discord
    print("\nMengirim ke Discord...")
    files = {'file': ('test_screenshot.png', img_byte_arr, 'image/png')}
    payload = {
        'content': f'🧪 **TEST SCREENSHOT**\nWaktu: {time.strftime("%Y-%m-%d %H:%M:%S")}\nRegion: {SCREENSHOT_REGION}'
    }
    
    response = requests.post(WEBHOOK_URL, data=payload, files=files, timeout=10)
    
    if response.status_code in (200, 204):
        print("✓ Screenshot berhasil dikirim ke Discord!")
        print(f"  Status: {response.status_code}")
        print("\nCek channel Discord Anda untuk melihat screenshot")
    else:
        print(f"✗ Gagal kirim ke Discord!")
        print(f"  Status: {response.status_code}")
        print(f"  Response: {response.text}")
        
except requests.exceptions.RequestException as e:
    print(f"✗ Error koneksi ke Discord: {e}")
    print("  Pastikan:")
    print("  - Internet terhubung")
    print("  - Webhook URL valid")
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("=" * 60)

