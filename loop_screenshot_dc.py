#!/usr/bin/env python3
"""
Script untuk loop screenshot dan kirim ke Discord setiap beberapa detik
Tanpa cek warna, langsung kirim screenshot sesuai region yang dikonfigurasi
"""

import pyautogui
import requests
import time
from io import BytesIO
import sys
from PIL import Image, ImageEnhance, ImageOps, ImageFilter
import numpy as np

# Import konfigurasi dari pixel_alert.py
try:
    sys.path.insert(0, '.')
    from pixel_alert import WEBHOOK_URL, SCREENSHOT_REGION
except ImportError:
    print("Error: Tidak bisa import konfigurasi dari pixel_alert.py")
    print("Pastikan file pixel_alert.py ada di direktori yang sama")
    exit(1)

# ================= KONFIGURASI REGION =================
# 
# SCREENSHOT_REGION: Region screenshot yang dikirim ke Discord (diambil dari pixel_alert.py)
#   - Region besar yang berisi seluruh area yang ingin ditampilkan
#   - Edit di pixel_alert.py baris 16
#
# DETECTION_REGION: Region kecil untuk deteksi teks (OCR)
#   - Hanya area teks notifikasi yang ingin dibaca
#   - Edit di bawah ini
#   - Gunakan script set_regions.py untuk memilih region dengan mudah
# ======================================================

# Region untuk deteksi/pengecekan teks notifikasi ikan
# Koordinat: 14,296 sampai 370,341
DETECTION_REGION = (14, 296, 356, 45)  # (left, top, width, height)
# left=14, top=296, width=356 (370-14), height=45 (341-296)
# Region ini digunakan untuk OCR teks, bukan untuk screenshot yang dikirim

DELAY = 5  # Detik antar screenshot (ubah sesuai kebutuhan)

# OCR gratis (CPU-only):
# - Masih pakai Tesseract (gratis) karena OCR modern (PaddleOCR/EasyOCR) lebih berat.
# - Tapi kita optimasi: OCR hanya dijalankan kalau teks di DETECTION_REGION berubah.
USE_OCR = True
OCR_ONLY_WHEN_CHANGED = True
# Threshold perbedaan (0..255). Lebih kecil = lebih sensitif.
CHANGE_THRESHOLD = 6

def image_signature(img: Image.Image, size: int = 32) -> np.ndarray:
    """
    Buat signature sederhana (downscale + grayscale) untuk deteksi perubahan.
    Return array uint8 size x size.
    """
    g = img.convert("L").resize((size, size), resample=Image.Resampling.BILINEAR)
    return np.asarray(g, dtype=np.uint8)

def signature_distance(a: np.ndarray, b: np.ndarray) -> float:
    # Mean absolute difference
    return float(np.mean(np.abs(a.astype(np.int16) - b.astype(np.int16))))

def ocr_text_from_pil(img: Image.Image) -> str:
    """
    OCR dari PIL image dengan preprocessing yang lebih agresif untuk game text.
    Mencoba beberapa metode preprocessing dan pilih yang terbaik.
    """
    if not USE_OCR:
        return ""
    
    try:
        import pytesseract  # type: ignore
    except Exception:
        return ""

    try:
        # Coba beberapa metode preprocessing dan pilih yang terbaik
        methods = []
        
        # Method 1: High contrast dengan upscale besar
        gray1 = img.convert("L")
        arr1 = np.array(gray1)
        if np.mean(arr1) > 128:
            gray1 = ImageOps.invert(gray1)
        gray1 = ImageOps.autocontrast(gray1, cutoff=8)
        gray1 = ImageEnhance.Contrast(gray1).enhance(4.0)
        gray1 = ImageEnhance.Sharpness(gray1).enhance(3.0)
        gray1 = gray1.resize((gray1.size[0] * 6, gray1.size[1] * 6), resample=Image.Resampling.LANCZOS)
        arr1 = np.array(gray1)
        threshold1 = np.percentile(arr1, 35)
        arr1_binary = np.where(arr1 > threshold1, 255, 0).astype(np.uint8)
        gray1 = Image.fromarray(arr1_binary)
        gray1 = gray1.filter(ImageFilter.MedianFilter(size=3))
        methods.append(("method1", gray1))
        
        # Method 2: Balanced dengan upscale sedang
        gray2 = img.convert("L")
        arr2 = np.array(gray2)
        if np.mean(arr2) > 128:
            gray2 = ImageOps.invert(gray2)
        gray2 = ImageOps.autocontrast(gray2, cutoff=5)
        gray2 = ImageEnhance.Contrast(gray2).enhance(3.0)
        gray2 = ImageEnhance.Sharpness(gray2).enhance(2.5)
        gray2 = gray2.resize((gray2.size[0] * 5, gray2.size[1] * 5), resample=Image.Resampling.LANCZOS)
        arr2 = np.array(gray2)
        threshold2 = np.percentile(arr2, 40)
        arr2_binary = np.where(arr2 > threshold2, 255, 0).astype(np.uint8)
        gray2 = Image.fromarray(arr2_binary)
        methods.append(("method2", gray2))
        
        # Method 3: Very aggressive contrast
        gray3 = img.convert("L")
        arr3 = np.array(gray3)
        if np.mean(arr3) > 128:
            gray3 = ImageOps.invert(gray3)
        gray3 = ImageOps.autocontrast(gray3, cutoff=10)
        gray3 = ImageEnhance.Contrast(gray3).enhance(5.0)
        gray3 = ImageEnhance.Sharpness(gray3).enhance(4.0)
        gray3 = gray3.resize((gray3.size[0] * 7, gray3.size[1] * 7), resample=Image.Resampling.LANCZOS)
        arr3 = np.array(gray3)
        threshold3 = np.percentile(arr3, 30)
        arr3_binary = np.where(arr3 > threshold3, 255, 0).astype(np.uint8)
        gray3 = Image.fromarray(arr3_binary)
        gray3 = gray3.filter(ImageFilter.MedianFilter(size=5))
        methods.append(("method3", gray3))
        
        # Test semua metode dengan berbagai OCR config
        configs = [
            r'--oem 3 --psm 7',  # Single text line
            r'--oem 3 --psm 6',   # Single uniform block
            r'--oem 3 --psm 13',  # Raw line (no layout analysis)
        ]
        
        best_text = ""
        best_score = 0
        
        for method_name, processed_img in methods:
            for config in configs:
                try:
                    text = pytesseract.image_to_string(processed_img, lang="eng", config=config)
                    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
                    text = text.strip()
                    
                    if not text:
                        continue
                    
                    # Score berdasarkan panjang dan kata kunci penting
                    score = len(text)
                    
                    # Bonus untuk kata kunci penting
                    text_lower = text.lower()
                    if 'obtained' in text_lower:
                        score += 200  # Sangat penting
                    if 'chance' in text_lower:
                        score += 50
                    if 'kg' in text_lower or 'kg)' in text_lower:
                        score += 40
                    if 'in' in text_lower and any(c.isdigit() for c in text):
                        score += 40
                    if 'server' in text_lower:
                        score += 30
                    
                    # Penalty untuk teks yang terlalu pendek atau terlalu panjang
                    if len(text) < 15:
                        score -= 50
                    if len(text) > 200:
                        score -= 20
                    
                    # Bonus untuk teks yang memiliki spasi (lebih natural)
                    if ' ' in text:
                        score += 30
                    
                    # Pilih yang score tertinggi
                    if score > best_score:
                        best_text = text
                        best_score = score
                        
                except Exception:
                    continue
        
        return best_text if best_text else ""
        
    except Exception as e:
        print(f"  ⚠ OCR error: {e}")
        return ""

def clean_ocr_text(text: str) -> str:
    """
    Bersihkan hasil OCR agar hanya menampilkan teks yang relevan.
    Format: "PlayerName obtained a ItemName (weight) with a X in Y chance!"
    """
    if not text:
        return ""
    
    import re
    
    # 1. Hapus prefix "[Server]:" atau "[server]:" atau variasi lainnya
    text = re.sub(r'\[[Ss]erver\s*,?\s*:?\s*', '', text)
    text = re.sub(r'\[[Ss]erver\s*\]\s*:?\s*', '', text)
    
    # 2. Perbaiki spacing yang hilang - tambahkan spasi antara huruf kecil dan huruf besar
    # Contoh: "ladynabaaobtained" -> "ladynabaa obtained"
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    
    # 3. Perbaiki spacing yang salah (misalnya "a1" jadi "a 1", "in2K" jadi "in 2K")
    text = re.sub(r'([a-zA-Z])(\d)', r'\1 \2', text)  # Huruf diikuti angka
    text = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', text)  # Angka diikuti huruf
    text = re.sub(r'(\d)([Kk])', r'\1 \2', text)  # Angka diikuti K/k
    
    # 4. Perbaiki kata-kata yang sering salah dibaca
    text = re.sub(r'\bobtained\s*an?\s*', 'obtained a ', text, flags=re.IGNORECASE)
    text = re.sub(r'\bwith\s*an?\s*', 'with a ', text, flags=re.IGNORECASE)
    text = re.sub(r'\bin\s*(\d+)\s*[Kk]', r'in \1K', text)  # "in 2k" -> "in 2K"
    text = re.sub(r'\bchance\s*[ls]?\s*y\s*$', 'chance!', text, flags=re.IGNORECASE)  # "chancels y" -> "chance!"
    
    # 5. Perbaiki "a1 in" menjadi "a 1 in"
    text = re.sub(r'\ba\s*(\d+)\s+in\b', r'a \1 in', text)
    
    # 6. Hapus karakter aneh di akhir
    text = re.sub(r'[ls]\s*y\s*$', '', text)  # Hapus "ls y" atau "s y" di akhir
    
    # 7. Hapus baris kosong dan whitespace berlebihan
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    text = ' '.join(lines)  # Gabungkan jadi satu baris
    
    # 8. Hanya ambil bagian yang mengandung "obtained" (teks relevan)
    if 'obtained' in text.lower():
        # Cari posisi "obtained"
        match = re.search(r'(.+?obtained\s+.+)', text, re.IGNORECASE)
        if match:
            text = match.group(1).strip()
            # Hapus karakter di awal yang bukan huruf/angka
            text = re.sub(r'^[^a-zA-Z0-9]+', '', text)
    
    # 9. Bersihkan whitespace ganda
    text = re.sub(r'\s+', ' ', text)
    
    # 10. Pastikan format yang benar: "Name obtained a Item (weight) with a X in YK chance!"
    # Perbaiki jika ada format yang salah
    text = re.sub(r'\((\d+\.?\d*)\s*kg\)', r'(\1kg)', text)  # "(27 kg)" -> "(27kg)"
    text = re.sub(r'with\s+a\s+(\d+)\s+in\s+(\d+)\s*([Kk]?)\s*chance', r'with a \1 in \2\3 chance', text)
    
    return text.strip()

print("=" * 60)
print("LOOP SCREENSHOT KE DISCORD")
print("=" * 60)
print(f"\nWebhook URL: {WEBHOOK_URL[:50]}...")
print(f"\nScreenshot Region (untuk kirim ke Discord):")
print(f"  {SCREENSHOT_REGION}")
print(f"  Pojok kiri atas: ({SCREENSHOT_REGION[0]}, {SCREENSHOT_REGION[1]})")
print(f"  Pojok kanan bawah: ({SCREENSHOT_REGION[0] + SCREENSHOT_REGION[2]}, {SCREENSHOT_REGION[1] + SCREENSHOT_REGION[3]})")
print(f"\nDetection Region (untuk cek warna/teks):")
print(f"  {DETECTION_REGION}")
print(f"  Pojok kiri atas: ({DETECTION_REGION[0]}, {DETECTION_REGION[1]})")
print(f"  Pojok kanan bawah: ({DETECTION_REGION[0] + DETECTION_REGION[2]}, {DETECTION_REGION[1] + DETECTION_REGION[3]})")
print(f"\nDelay: {DELAY} detik")
print(f"OCR: {'AKTIF' if USE_OCR else 'NONAKTIF (hanya kirim gambar)'}")
print("\nTekan Ctrl+C untuk berhenti")
print("=" * 60)
print()

counter = 0
last_sig: np.ndarray | None = None

try:
    while True:
        counter += 1
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"[{time.strftime('%H:%M:%S')}] Screenshot #{counter} - Mengambil screenshot...")
        
        try:
            # Ambil screenshot dari SCREENSHOT_REGION (region besar untuk dikirim ke Discord)
            screenshot_full = pyautogui.screenshot(region=SCREENSHOT_REGION)

            # Ambil screenshot region teks (untuk OCR + mempertahankan warna font)
            screenshot_text = pyautogui.screenshot(region=DETECTION_REGION)

            # Deteksi perubahan supaya OCR tidak berat tiap loop
            do_ocr = USE_OCR
            if OCR_ONLY_WHEN_CHANGED:
                sig = image_signature(screenshot_text)
                if last_sig is not None:
                    dist = signature_distance(sig, last_sig)
                    # Kalau tidak berubah, skip OCR
                    if dist < CHANGE_THRESHOLD:
                        do_ocr = False
                last_sig = sig

            ocr_text = ""
            if do_ocr:
                ocr_text_raw = ocr_text_from_pil(screenshot_text)
                ocr_text = clean_ocr_text(ocr_text_raw) if ocr_text_raw else ""
            
            # Siapkan gambar di memory
            img_full = BytesIO()
            screenshot_full.save(img_full, format="PNG")
            img_full.seek(0)

            img_text = BytesIO()
            screenshot_text.save(img_text, format="PNG")
            img_text.seek(0)
            
            # Kirim ke Discord dengan pesan khusus
            # Catatan: warna font penting dan sudah terlihat di lampiran gambar crop (text_region_*.png)
            content_lines = [f"🐟 **ada yg dapet ikann !!**", f"Waktu: {current_time}"]
            
            # Tampilkan teks OCR kalau ada (dan hanya saat berubah)
            if ocr_text:
                content_lines.append("")
                content_lines.append(ocr_text)

            files = [
                ("file", (f"full_{counter}.png", img_full, "image/png")),
                ("file", (f"text_region_{counter}.png", img_text, "image/png")),
            ]
            payload = {"content": "\n".join(content_lines)}
            
            response = requests.post(WEBHOOK_URL, data=payload, files=files, timeout=10)
            
            if response.status_code in (200, 204):
                print(f"  ✓ Berhasil dikirim ke Discord! (Status: {response.status_code})")
            else:
                print(f"  ✗ Gagal kirim: {response.status_code} - {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"  ✗ Error koneksi: {e}")
        except Exception as e:
            print(f"  ✗ Error: {e}")
        
        print(f"  Menunggu {DELAY} detik...\n")
        time.sleep(DELAY)
        
except KeyboardInterrupt:
    print("\n" + "=" * 60)
    print(f"Loop dihentikan. Total screenshot dikirim: {counter}")
    print("=" * 60)

