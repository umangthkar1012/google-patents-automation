# Google Patents Automation

![Python](https://img.shields.io/badge/Python-3.14-blue)
![Playwright](https://img.shields.io/badge/Playwright-Automation-green)
![Status](https://img.shields.io/badge/Status-Complete-success)
![License](https://img.shields.io/badge/License-MIT-yellow)

Automates Google Patents search and PDF download using **Playwright + Python**.  
Scripted end-to-end: from launching Chrome to verifying the downloaded PDF.



## Task Instructions

| Step | Task |
|------|------|
| 1 | Launch Google Chrome using Playwright |
| 2 | Search "google patents" and navigate to Google Patents page |
| 3 | Search for "stent" on Google Patents |
| 4 | Locate patent document and download PDF (if available) |
| 5 | Verify PDF download completes successfully |


## Features

- Automated Google Chrome launch via Playwright
- Google search → Google Patents page navigation
- "stent" patent search automation
- Smart PDF link detection (8 different selectors)
- Fallback href scanning if selectors fail
- **Method A** — Direct HTTP download using `httpx`
- **Method B** — Playwright download event (new tab + same-page fallback)
- PDF header verification (`%PDF-` byte check)
- Screenshot saved automatically on failure
- Step-by-step console logging for every action
- Cookie/popup auto-dismiss

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.14 | Programming language |
| Playwright (async) | Browser automation |
| httpx | HTTP-based PDF download |
| asyncio | Async execution |
| pathlib | File path management |

---

## Project Structure

```
PatentAutomation/
│
├── google_patents_downloader.py   ← Main automation script
├── requirements.txt               ← All dependencies
├── README.md                      ← Project documentation
│
└── downloaded_patents/            ← PDF saved here (auto-created)
```

---

## Setup

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Install Playwright browsers
```bash
playwright install
```

### requirements.txt content
```
playwright
pytest
pytest-playwright
httpx
```

---

## How to Run

```bash
python google_patents_downloader.py
```

---

## How it Works

```
Google.com
    ↓
Search "google patents"
    ↓
Click patents.google.com link  →  (Fallback: direct URL)
    ↓
Search "stent"
    ↓
Wait for results (networkidle)
    ↓
Click first patent result
    ↓
Scan for PDF link (8 selectors + href scan)
    ↓
METHOD A: httpx direct HTTP download
    ↓ (if failed)
METHOD B: Playwright download event
    ↓
Verify: %PDF- header check + file size > 1KB
    ↓
Done — PDF saved in downloaded_patents/
```

---

## Output

### Successful run — Console logs:
```
[patents-bot] Download directory: D:\...\downloaded_patents
[patents-bot] Launching Google Chrome ...
[patents-bot] Opening Google ...
[patents-bot] Searching "google patents" ...
[patents-bot] Clicking Google Patents link ...
[patents-bot] Found and clicked: https://patents.google.com/...
[patents-bot] Searching "stent" on Google Patents ...
[patents-bot] Waiting for results to fully load ...
[patents-bot] Opening first patent result ...
[patents-bot] Patent page: https://patents.google.com/patent/...
[patents-bot] Looking for PDF download link ...
[patents-bot] Found PDF with selector: a[href*='storage.googleapis.com']
[patents-bot] Trying METHOD A — direct HTTP download ...
[patents-bot] METHOD A success!
[patents-bot] PDF downloaded successfully!
[patents-bot]    File : D:\...\downloaded_patents\stent_patent.pdf
[patents-bot]    Size : XXXX.X KB
[patents-bot]    Valid PDF confirmed (%PDF- header found)
[patents-bot] Done!
```

### Output files:
| File | Description |
|------|-------------|
| `downloaded_patents/*.pdf` | Downloaded patent PDF |
| `debug_no_pdf.png` | Screenshot if PDF not found |
| `debug_download_fail.png` | Screenshot if download failed |

---

## Error Handling

| Situation | Handling |
|-----------|---------|
| Google Patents link not found | Direct navigation fallback |
| PDF selector miss | Full href scan fallback |
| METHOD A fails | Automatically tries METHOD B |
| New tab not opened | Same-page download fallback |
| No PDF on page | Screenshot saved + graceful exit |
| httpx not installed | Clear error message shown |

---

## Configuration

You can change these values at the top of the script:

```python
SEARCH_QUERY = "stent"      # Change search term here
HEADLESS     = False         # True = browser hidden
SLOW_MO_MS   = 300          # Speed of actions (ms)
TIMEOUT_MS   = 60_000       # Max wait time (60 seconds)
```

---

## Notes

- Stable internet connection required
- `HEADLESS = False` — browser is visible during automation
- Google may show CAPTCHA on slow/restricted networks
- PDF availability depends on the patent document

---

## Author

| Field | Detail |
|-------|--------|
| Name | Umang |
| Task | HR Automation Assignment |
| Tech | Playwright + Python |
| Script | `google_patents_downloader.py` |
