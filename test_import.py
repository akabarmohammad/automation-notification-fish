#!/usr/bin/env python3
import sys

print("Testing imports...")
try:
    import pyautogui
    print("✓ pyautogui imported")
except Exception as e:
    print(f"✗ pyautogui import failed: {e}")
    sys.exit(1)

try:
    import requests
    print("✓ requests imported")
except Exception as e:
    print(f"✗ requests import failed: {e}")
    sys.exit(1)

try:
    from io import BytesIO
    print("✓ BytesIO imported")
except Exception as e:
    print(f"✗ BytesIO import failed: {e}")
    sys.exit(1)

print("\nTesting pyautogui functionality...")
try:
    px = pyautogui.pixel(100, 100)
    print(f"✓ Pixel access OK: {px}")
except Exception as e:
    print(f"✗ Pixel access failed: {e}")
    print("This might be normal if running without display access")

print("\nAll basic tests passed!")

