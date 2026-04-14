# notif-bot

Utilities to monitor parts of your screen and send notifications to Discord. This repo contains a few small scripts that help you:

- watch a specific **pixel color** (simple trigger) and send a screenshot to Discord
- continuously **capture a region** and optionally run OCR on a smaller sub-region
- interactively **pick regions** (coordinates) using your mouse
- experiment with OCR preprocessing and (optionally) read game events from a log file instead of OCR

> Most scripts use `pyautogui`, which needs access to your desktop session. On Linux, prefer **X11**; some Wayland setups block global screenshots/pixel reads.

## Requirements

- **Python**: 3.9+ recommended
- **System packages (Linux)**:
  - `tesseract-ocr` (only if you run OCR scripts)
  - an environment where `pyautogui` can capture the screen (usually X11)

Python dependencies are listed in `requirements.txt`:
- `pyautogui`, `requests`, `Pillow`, `pytesseract`, `numpy`

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Install Tesseract (optional, for OCR)

```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr
```

## Security / secrets

**Do not commit Discord webhooks.** Keep them local only.

- `pixel_alert.py` has `WEBHOOK_URL = ""` by default; fill it locally.
- If you rotate your webhook, re-run your tests and keep the new URL out of Git history.

## Quick start

1. **Pick your screenshot region + pixel**

```bash
python select_region.py
```

Copy the printed values into `pixel_alert.py`:
- `PIXEL_X`, `PIXEL_Y`
- `TARGET_COLOR`
- `SCREENSHOT_REGION`

2. **Fill your Discord webhook locally**

Edit `pixel_alert.py` and set:
- `WEBHOOK_URL`

3. **Run the pixel watcher**

```bash
python pixel_alert.py
```

When the target pixel matches `TARGET_COLOR` (within `TOLERANCE`), the script captures `SCREENSHOT_REGION` and posts it to your webhook.

## Scripts

### `pixel_alert.py` — pixel color trigger → Discord screenshot

What it does:
- reads the color of one pixel (`PIXEL_X`, `PIXEL_Y`)
- if it matches `TARGET_COLOR` within `TOLERANCE`, it takes a screenshot of `SCREENSHOT_REGION`
- sends the screenshot to Discord and then waits for a `COOLDOWN` period

Key configuration:
- **`WEBHOOK_URL`**: your Discord webhook (local only)
- **`PIXEL_X`, `PIXEL_Y`**: target pixel coordinates
- **`TARGET_COLOR`**: RGB tuple, e.g. `(255, 165, 0)`
- **`TOLERANCE`**: allowed per-channel difference (20–40 is typical)
- **`SCREENSHOT_REGION`**: `(left, top, width, height)`
- **`CHECK_INTERVAL`**: polling interval in seconds
- **`COOLDOWN`**: anti-spam delay after sending
- **`TEST_INTERVAL`**: if non-zero, sends periodic test messages + screenshots

Run:

```bash
python pixel_alert.py
```

### `select_region.py` — interactive coordinate picker (region + pixel)

This is the simplest way to get coordinates without guessing.

It asks you to:
- place your mouse at the **top-left** of the region → press Enter
- place your mouse at the **bottom-right** of the region → press Enter
- place your mouse on the **pixel** you want to detect → press Enter

Then it prints values ready to paste into `pixel_alert.py`.

Run:

```bash
python select_region.py
```

### `set_regions.py` — interactive picker (screenshot region + text detection region)

Useful for the OCR flow where you have:
- a large region you want to send to Discord (`SCREENSHOT_REGION`)
- a smaller region that contains the text you want OCR to read (`DETECTION_REGION`)

Run:

```bash
python set_regions.py
```

Then copy:
- `SCREENSHOT_REGION` into `pixel_alert.py`
- `DETECTION_REGION` into `loop_screenshot_dc.py`

### `loop_screenshot_dc.py` — periodic screenshot sender (+ optional OCR-on-change)

What it does:
- imports `WEBHOOK_URL` and `SCREENSHOT_REGION` from `pixel_alert.py`
- captures `SCREENSHOT_REGION` every `DELAY` seconds and posts it to Discord
- optionally runs OCR on `DETECTION_REGION`
- can skip OCR work unless the text region visually changes (signature-based)

Important options inside the script:
- **`DETECTION_REGION`**: absolute screen coordinates `(left, top, width, height)`
- **`DELAY`**: seconds between captures
- **`USE_OCR`**: enable/disable OCR
- **`OCR_ONLY_WHEN_CHANGED`** and **`CHANGE_THRESHOLD`**: reduce OCR usage

Run:

```bash
python loop_screenshot_dc.py
```

### `preview_text_region.py` / `preview_region.py` — sanity-check your regions

These scripts help you visually validate that your detection region is correct by saving:
- a full screenshot with a red rectangle over the detection box
- the cropped text region only

Run:

```bash
python preview_text_region.py
```

If the red rectangle doesn’t cover the text you expect, re-run `set_regions.py` and update your coordinates.

### `test_ocr.py` — OCR debugging (console only)

Runs OCR on `DETECTION_REGION` and prints:
- the raw OCR output
- a cleaned/normalized version (`clean_ocr_text`)

It also saves debug images (`test_ocr_text_*.png`, `test_ocr_highlight_*.png`).

Run:

```bash
python test_ocr.py
```

### `test_webhook.py` — quick Discord + screenshot smoke test

This script:
- checks pixel access via `pyautogui.pixel(...)`
- posts a test message to Discord
- captures a sample screenshot and posts it

It imports configuration from `pixel_alert.py`, so fill `WEBHOOK_URL` there first.

Run:

```bash
python test_webhook.py
```

### `read_game_log.py` — send events based on a log file (more accurate than OCR)

OCR is fragile. If your game can write events to a log file, this approach is usually better.

Configure:
- `LOG_FILE_PATH`: path to your game log (or output file produced by another tool)
- `USE_TAIL`: set `True` if you want to follow the log in real-time via `tail -f`

When it finds a new line that contains both `obtained` and `chance`, it posts the text and screenshots to Discord.

Run:

```bash
python read_game_log.py
```

### `fish_log_reader.lua` / `fish_log_reader_python.py` — Lua → file → Discord bridge

These are experimental helpers for setups where:
- a Lua environment can observe game messages and write them to `fish_log.txt`
- Python reads `fish_log.txt` and forwards matching lines to Discord

Notes:
- The Lua script contains example parsing logic and a file-writing fallback.
- The Python script polls the log file and sends messages with a small cooldown.

## Troubleshooting

### `pyautogui` cannot read pixels / take screenshots

- Ensure the script is running inside a real desktop session (not a headless TTY).
- On Linux, try using **X11** instead of Wayland.
- Some environments require additional permissions for screen capture.

### OCR returns garbage

- Re-check your `DETECTION_REGION` (most common cause).
- Make the detection box tighter around the text.
- Ensure `tesseract-ocr` is installed and accessible in your PATH.

## Repo hygiene

This repo ignores and/or avoids committing:
- virtual environments (`venv/`, `.venv/`)
- Python cache (`__pycache__/`, `*.pyc`)
- generated screenshots and OCR debug images (`.screenshot*.png`, `test_ocr*.png`, `preview_*.png`)
