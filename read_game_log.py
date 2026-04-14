#!/usr/bin/env python3
"""
Script untuk membaca log game secara langsung (dari file log atau Lua injection)
Lebih akurat daripada OCR karena langsung dapat teks asli dari game
"""

import time
import requests
import sys
from io import BytesIO
import pyautogui

# Import konfigurasi
try:
    sys.path.insert(0, '.')
    from pixel_alert import WEBHOOK_URL, SCREENSHOT_REGION
    from loop_screenshot_dc import DETECTION_REGION
except ImportError:
    print("Error: Tidak bisa import konfigurasi")
    exit(1)

# ================= KONFIGURASI =================
# Opsi 1: Baca dari file log game (jika game menyimpan log ke file)
LOG_FILE_PATH = ""  # Path ke file log game, contoh: "/path/to/game/log.txt"
# Atau gunakan tail -f untuk monitor file log real-time

# Opsi 2: Lua injection (jika game mendukung modding)
# Buat Lua script yang membaca log dan write ke file/pipe
LUA_SCRIPT_PATH = ""  # Path ke Lua script yang membaca log game

# Opsi 3: Monitor file log dengan tail (Linux)
USE_TAIL = False  # Set True jika ingin monitor file log dengan tail command
TAIL_COMMAND = f"tail -f {LOG_FILE_PATH}" if LOG_FILE_PATH else None

# Koordinat klik sebelum screenshot (jika masih perlu screenshot)
CLICK_X, CLICK_Y = 137, 93

DELAY = 5  # Detik antar cek
# ===============================================

def read_log_file():
    """
    Baca log dari file game (jika game menyimpan log ke file).
    Return baris baru yang mengandung notifikasi ikan.
    """
    if not LOG_FILE_PATH:
        return None
    
    try:
        with open(LOG_FILE_PATH, 'r', encoding='utf-8', errors='ignore') as f:
            # Baca beberapa baris terakhir
            lines = f.readlines()
            # Cari baris yang mengandung "obtained" dan "chance"
            for line in reversed(lines[-50:]):  # Cek 50 baris terakhir
                if 'obtained' in line.lower() and 'chance' in line.lower():
                    return line.strip()
    except FileNotFoundError:
        print(f"  ⚠ File log tidak ditemukan: {LOG_FILE_PATH}")
    except Exception as e:
        print(f"  ⚠ Error membaca log: {e}")
    
    return None

def read_from_lua_pipe():
    """
    Baca log dari Lua script via pipe atau file.
    Lua script harus write log ke file/pipe yang bisa dibaca Python.
    """
    # Contoh: Lua script write ke file, Python read dari file
    # Atau: Lua write ke named pipe, Python read dari pipe
    pass

def monitor_log_with_tail():
    """
    Monitor file log dengan tail command (untuk real-time).
    """
    import subprocess
    
    if not TAIL_COMMAND:
        return None
    
    try:
        # Jalankan tail -f dan baca output
        process = subprocess.Popen(
            TAIL_COMMAND.split(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Baca satu baris
        line = process.stdout.readline()
        if line and 'obtained' in line.lower() and 'chance' in line.lower():
            return line.strip()
    except Exception as e:
        print(f"  ⚠ Error tail: {e}")
    
    return None

print("=" * 70)
print("READ GAME LOG - INJECT LOG DARI GAME")
print("=" * 70)
print("\nMetode yang didukung:")
print("1. Baca dari file log game (set LOG_FILE_PATH)")
print("2. Lua injection + file/pipe (set LUA_SCRIPT_PATH)")
print("3. Monitor dengan tail command (set USE_TAIL = True)")
print("\nKonfigurasi saat ini:")
print(f"  LOG_FILE_PATH: {LOG_FILE_PATH or '(belum diatur)'}")
print(f"  LUA_SCRIPT_PATH: {LUA_SCRIPT_PATH or '(belum diatur)'}")
print(f"  USE_TAIL: {USE_TAIL}")
print("\nTekan Ctrl+C untuk berhenti")
print("=" * 70)
print()

counter = 0
last_sent_text = ""

try:
    while True:
        counter += 1
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"[{time.strftime('%H:%M:%S')}] Cek #{counter} - Membaca log game...")
        
        try:
            # Coba baca dari berbagai sumber
            log_text = None
            
            if USE_TAIL and TAIL_COMMAND:
                log_text = monitor_log_with_tail()
            elif LOG_FILE_PATH:
                log_text = read_log_file()
            # TODO: Tambahkan metode Lua injection
            
            if log_text and log_text != last_sent_text:
                print(f"  ✓ Log baru ditemukan: {log_text[:50]}...")
                
                # Ambil screenshot untuk konteks visual
                pyautogui.click(CLICK_X, CLICK_Y, clicks=2, interval=0.1)
                time.sleep(0.3)
                
                screenshot_full = pyautogui.screenshot(region=SCREENSHOT_REGION)
                screenshot_text = pyautogui.screenshot(region=DETECTION_REGION)
                
                # Siapkan gambar
                img_full = BytesIO()
                screenshot_full.save(img_full, format="PNG")
                img_full.seek(0)
                
                img_text = BytesIO()
                screenshot_text.save(img_text, format="PNG")
                img_text.seek(0)
                
                # Kirim ke Discord
                content_lines = [
                    f"🐟 **ada yg dapet ikann !!**",
                    f"Waktu: {current_time}",
                    "",
                    log_text  # Teks asli dari log game (100% akurat!)
                ]
                
                files = [
                    ("file", (f"full_{counter}.png", img_full, "image/png")),
                    ("file", (f"text_region_{counter}.png", img_text, "image/png")),
                ]
                payload = {"content": "\n".join(content_lines)}
                
                response = requests.post(WEBHOOK_URL, data=payload, files=files, timeout=10)
                
                if response.status_code in (200, 204):
                    print(f"  ✓ Berhasil dikirim ke Discord!")
                    last_sent_text = log_text
                else:
                    print(f"  ✗ Gagal kirim: {response.status_code}")
            else:
                print(f"  ⏳ Tidak ada log baru")
            
            print(f"  Menunggu {DELAY} detik...\n")
            time.sleep(DELAY)
            
        except KeyboardInterrupt:
            raise
        except Exception as e:
            print(f"  ✗ Error: {e}")
            import traceback
            traceback.print_exc()
            time.sleep(DELAY)
        
except KeyboardInterrupt:
    print("\n" + "=" * 70)
    print(f"Loop dihentikan. Total log dikirim: {counter}")
    print("=" * 70)

