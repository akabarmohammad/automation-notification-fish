#!/usr/bin/env python3
"""
Script Python untuk membaca log dari file (yang ditulis oleh Lua script)
dan mengirim ke Discord
"""

import requests
import time
import os
from datetime import datetime

WEBHOOK_URL = "https://discordapp.com/api/webhooks/1467778589117120710/fBVFVRMKu1RuXboNazgApIuLQri3_v8YK22snDsXGfXcDWnjbBc9mNDLf97GKiUxRNsx"
LOG_FILE = "fish_log.txt"
COOLDOWN = 5  # Detik cooldown antar kirim

last_sent = 0
last_position = 0

print("=" * 60)
print("FISH LOG READER - Python")
print("=" * 60)
print(f"\nMembaca log dari: {LOG_FILE}")
print(f"Cooldown: {COOLDOWN} detik")
print("\nTekan Ctrl+C untuk berhenti")
print("=" * 60)
print()

try:
    while True:
        try:
            # Baca file log
            if os.path.exists(LOG_FILE):
                with open(LOG_FILE, 'r') as f:
                    # Baca dari posisi terakhir
                    f.seek(last_position)
                    new_lines = f.readlines()
                    last_position = f.tell()
                    
                    # Proses setiap baris baru
                    for line in new_lines:
                        line = line.strip()
                        if not line:
                            continue
                        
                        # Cek apakah ini log ikan
                        if "obtained" in line.lower() and "chance" in line.lower():
                            current_time = time.time()
                            
                            if current_time - last_sent >= COOLDOWN:
                                print(f"[{datetime.now().strftime('%H:%M:%S')}] Log baru: {line}")
                                
                                # Kirim ke Discord
                                payload = {
                                    'content': f'🐟 **ada yg dapet ikann !!**\n{line}'
                                }
                                
                                try:
                                    response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
                                    
                                    if response.status_code in (200, 204):
                                        print(f"  ✓ Berhasil dikirim ke Discord!")
                                        last_sent = current_time
                                    else:
                                        print(f"  ✗ Gagal kirim: {response.status_code}")
                                except Exception as e:
                                    print(f"  ✗ Error: {e}")
            
            time.sleep(1)  # Cek setiap 1 detik
            
        except KeyboardInterrupt:
            raise
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)
            
except KeyboardInterrupt:
    print("\n" + "=" * 60)
    print("Script dihentikan")
    print("=" * 60)

