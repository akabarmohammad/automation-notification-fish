import pyautogui
import time
import requests
from io import BytesIO

# ================= KONFIGURASI (EDIT INI DULU!) =================
WEBHOOK_URL = ""  # WAJIB ISI: Discord webhook URL (jangan di-commit)

PIXEL_X = 800          # Koordinat X pixel yang dicek (gunakan displayMousePosition untuk cari)
PIXEL_Y = 450          # Koordinat Y pixel yang dicek

TARGET_COLOR = (255, 165, 0)  # RGB warna target (contoh oranye). Cari dengan displayMousePosition

TOLERANCE = 30         # Toleransi warna (20-40 biasanya cukup)

SCREENSHOT_REGION = (4, 103, 404, 297)  # (left, top, width, height) - area yang di-screenshot
# Format: (left, top, width, height)
# - left: koordinat X pojok kiri atas area
# - top: koordinat Y pojok kiri atas area  
# - width: lebar area (dari left ke kanan)
# - height: tinggi area (dari top ke bawah)
# Gunakan script select_region.py untuk memilih region dengan mudah!

CHECK_INTERVAL = 2     # Detik antar cek (1-5 detik)
COOLDOWN = 300         # Detik cooldown setelah kirim (5 menit, hindari spam)
# Debug test kirim ke Discord. Set ke 0 untuk mematikan.
TEST_INTERVAL = 0      # Detik antar test ke Discord (untuk debug)
# ===============================================

last_sent = 0
last_test = 0

print("Pixel Discord Alert dimulai!")
print("Tekan Ctrl+C untuk berhenti.\n")

while True:
    try:
        current_pixel = pyautogui.pixel(PIXEL_X, PIXEL_Y)
        
        current_time = time.time()
        
        # Test kirim ke Discord setiap TEST_INTERVAL detik (kalau diaktifkan)
        if TEST_INTERVAL and (current_time - last_test >= TEST_INTERVAL):
            print(f"[{time.strftime('%H:%M:%S')}] Test kirim ke Discord...")
            print(f"  Pixel ({PIXEL_X}, {PIXEL_Y}): RGB{current_pixel} | Target: RGB{TARGET_COLOR}")
            
            # Ambil screenshot untuk test
            try:
                screenshot = pyautogui.screenshot(region=SCREENSHOT_REGION)
                img_byte_arr = BytesIO()
                screenshot.save(img_byte_arr, format='PNG')
                img_byte_arr.seek(0)
                
                files = {'file': ('test.png', img_byte_arr, 'image/png')}
                payload = {
                    'content': f'🧪 **TEST** - Pixel Alert Bot\nWaktu: {time.strftime("%Y-%m-%d %H:%M:%S")}\nPixel ({PIXEL_X}, {PIXEL_Y}): RGB{current_pixel}\nTarget: RGB{TARGET_COLOR}'
                }
                
                response = requests.post(WEBHOOK_URL, data=payload, files=files, timeout=10)
                
                if response.status_code in (200, 204):
                    print("  ✓ Test berhasil dikirim ke Discord!\n")
                else:
                    print(f"  ✗ Test gagal: {response.status_code} - {response.text}\n")
            except Exception as e:
                print(f"  ✗ Error test: {e}\n")
            
            last_test = current_time
        
        # Cek apakah warna cocok (dengan toleransi)
        if pyautogui.pixelMatchesColor(PIXEL_X, PIXEL_Y, TARGET_COLOR, tolerance=TOLERANCE):
            if current_time - last_sent >= COOLDOWN:
                print(f"[{time.strftime('%H:%M:%S')}] Warna target terdeteksi! Mengambil screenshot...")
                
                # Ambil screenshot area
                screenshot = pyautogui.screenshot(region=SCREENSHOT_REGION)
                
                # Siapkan gambar di memory
                img_byte_arr = BytesIO()
                screenshot.save(img_byte_arr, format='PNG')
                img_byte_arr.seek(0)
                
                # Kirim ke Discord
                files = {'file': ('alert.png', img_byte_arr, 'image/png')}
                payload = {
                    'content': f'**ALERT!** Warna terdeteksi di pixel ({PIXEL_X}, {PIXEL_Y})\nWaktu: {time.strftime("%Y-%m-%d %H:%M:%S")}'
                }
                
                try:
                    response = requests.post(WEBHOOK_URL, data=payload, files=files, timeout=10)
                    
                    if response.status_code in (200, 204):
                        print("✓ Screenshot berhasil dikirim ke Discord!\n")
                        last_sent = current_time
                    else:
                        print(f"✗ Gagal kirim: {response.status_code} - {response.text}\n")
                except requests.exceptions.RequestException as e:
                    print(f"✗ Error saat kirim ke Discord: {e}\n")
            else:
                print(f"[{time.strftime('%H:%M:%S')}] Warna cocok, tapi masih cooldown.\n")
        
        time.sleep(CHECK_INTERVAL)
        
    except KeyboardInterrupt:
        print("\nAutomation dihentikan. Bye!")
        break
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(5)