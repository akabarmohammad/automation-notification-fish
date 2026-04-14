#!/bin/bash
# Script helper untuk menjalankan pixel_alert.py dengan virtual environment

cd "$(dirname "$0")"
source venv/bin/activate
python3 pixel_alert.py

