# """
# Google Patents PDF Downloader using Playwright (Python)
# """

# import asyncio
# import os
# from pathlib import Path
# from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

# # ── Configuration ──────────────────────────────
# DOWNLOAD_DIR = Path(__file__).parent / "downloaded_patents"
# SEARCH_QUERY = "stent"
# HEADLESS     = False      # False = browser દેખાશે
# SLOW_MO_MS   = 300        # દરેક action વચ્ચે delay
# TIMEOUT_MS   = 60000     # 30 seconds wait

# def log(msg: str) -> None:
#     print(f"[patents-bot] {msg}")

# def ensure_download_dir() -> Path:
#     DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
#     log(f"Download directory: {DOWNLOAD_DIR.resolve()}")
#     return DOWNLOAD_DIR

# async def run() -> None:
#     download_dir = ensure_download_dir()

#     async with async_playwright() as pw:

#         # STEP 1: Chrome ખોલો
#         log("Launching Google Chrome ...")
#         browser = await pw.chromium.launch(
#             headless=HEADLESS,
#             slow_mo=SLOW_MO_MS,
#             args=["--start-maximized"],
#         )
#         context = await browser.new_context(
#             viewport=None,
#             accept_downloads=True,
#         )
#         page = await context.new_page()
#         page.set_default_timeout(TIMEOUT_MS)

#         # STEP 2: Google પર જાઓ અને "google patents" સર્ચ કરો
#         log("Opening Google ...")
#         await page.goto("https://www.google.com", wait_until="domcontentloaded")

#         log('Searching "google patents" ...')
#         search_box = page.locator("textarea[name='q'], input[name='q']").first
#         await search_box.click()
#         await search_box.fill("google patents")
#         await search_box.press("Enter")
#         await page.wait_for_load_state("domcontentloaded")

#         # STEP 3: Google Patents link પર ક્લિક કરો
#         log("Clicking Google Patents link ...")
#         patents_link = page.locator("a[href*='patents.google.com']").first
#         await patents_link.wait_for(state="visible", timeout=TIMEOUT_MS)
#         await patents_link.click()
#         await page.wait_for_load_state("domcontentloaded")
#         log(f"On page: {page.url}")

#         # STEP 4: "stent" સર્ચ કરો
#         log(f'Searching "{SEARCH_QUERY}" on Google Patents ...')
#         patent_search = page.locator(
#             "input#searchInput, input[name='q'], input[placeholder*='Search']"
#         ).first
#         await patent_search.wait_for(state="visible", timeout=TIMEOUT_MS)
#         await patent_search.click()
#         await patent_search.fill(SEARCH_QUERY)
#         await patent_search.press("Enter")
#         await page.wait_for_load_state("domcontentloaded")

#         # STEP 5: પ્રથમ result પર ક્લિક કરો
#         log("Opening first patent result ...")
#         first_result = page.locator("a[href*='/patent/']").first
#         await first_result.wait_for(state="visible", timeout=TIMEOUT_MS)
#         await first_result.click()
#         await page.wait_for_load_state("domcontentloaded")
        
#         log(f"Patent page: {page.url}")

#         # STEP 6: PDF Link શોધો
#         log("Looking for PDF download link ...")
#         pdf_selectors = [
#             "a[href$='.pdf']",
#             "a:has-text('Download PDF')",
#             "a:has-text('PDF')",
#             "button:has-text('PDF')",
#             "#pdf-link",
#             "[data-track-click='pdf_link']",
#             ".knowledge-card a[href*='pdf']",
#         ]

#         pdf_link = None
#         for sel in pdf_selectors:
#             candidate = page.locator(sel).first
#             try:
#                 await candidate.wait_for(state="visible", timeout=5_000)
#                 if await candidate.is_visible():
#                     pdf_link = candidate
#                     log(f"Found PDF with selector: {sel}")
#                     break
#             except PlaywrightTimeoutError:
#                 continue

#         # Fallback: બધા links scan કરો
#         if pdf_link is None:
#             hrefs = await page.eval_on_selector_all(
#                 "a[href]", "els => els.map(e => e.href)"
#             )
#             pdf_hrefs = [h for h in hrefs if ".pdf" in h.lower()]
#             if pdf_hrefs:
#                 log(f"Found PDF via scan: {pdf_hrefs[0]}")
#                 pdf_link = page.locator(f"a[href='{pdf_hrefs[0]}']").first

#         if pdf_link is None:
#             log("No PDF found on this patent page.")
#             await browser.close()
#             return

#         # STEP 7: PDF Download કરો
#         log("Downloading PDF ...")
#         async with page.expect_download(timeout=60_000) as dl_info:
#             await pdf_link.click()

#         download  = await dl_info.value
#         filename  = download.suggested_filename or f"{SEARCH_QUERY}_patent.pdf"
#         save_path = download_dir / filename
#         await download.save_as(save_path)

#         # STEP 8: Verify કરો
#         if save_path.exists() and save_path.stat().st_size > 0:
#             size_kb = save_path.stat().st_size / 1024
#             log(f"PDF downloaded successfully!")
#             log(f"   File : {save_path.resolve()}")
#             log(f"   Size : {size_kb:.1f} KB")
#         else:
#             log("Download failed or file is empty.")

#         await browser.close()
#         log("Done!")

# if __name__ == "__main__":
#     asyncio.run(run()) 


import asyncio
import re
from pathlib import Path
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

# ── Configuration ──────────────────────────────
DOWNLOAD_DIR = Path(__file__).parent / "downloaded_patents"
SEARCH_QUERY = "stent"
HEADLESS     = False
SLOW_MO_MS   = 300
TIMEOUT_MS   = 60_000

def log(msg: str) -> None:
    print(f"[patents-bot] {msg}")

def ensure_download_dir() -> Path:
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    log(f"Download directory: {DOWNLOAD_DIR.resolve()}")
    return DOWNLOAD_DIR


async def run() -> None:
    download_dir = ensure_download_dir()

    async with async_playwright() as pw:

        # ── STEP 1: Chrome ખોલો ──────────────────────────
        log("Launching Google Chrome ...")
        browser = await pw.chromium.launch(
            headless=HEADLESS,
            slow_mo=SLOW_MO_MS,
            args=["--start-maximized"],
        )
        context = await browser.new_context(
            viewport=None,
            accept_downloads=True,
        )
        page = await context.new_page()
        page.set_default_timeout(TIMEOUT_MS)  # ✅ Fixed — await હટાવ્યું

        # ── STEP 2: Google → "google patents" search ──────
        log("Opening Google ...")
        await page.goto("https://www.google.com", wait_until="domcontentloaded")
        await page.wait_for_timeout(2000)

        # Cookie popup dismiss
        for btn in ["Accept all", "I agree"]:
            try:
                await page.click(f"button:has-text('{btn}')", timeout=2000)
                break
            except:
                pass

        log('Searching "google patents" ...')
        search_box = page.locator("textarea[name='q'], input[name='q']").first
        await search_box.click()
        await search_box.fill("google patents")
        await search_box.press("Enter")
        await page.wait_for_load_state("domcontentloaded")
        await page.wait_for_timeout(3000)  # ✅ Google load wait

        # ── STEP 3: Google Patents link click ─────────────
        log("Clicking Google Patents link ...")
        found = False
        all_links = await page.locator("a").all()
        for link in all_links:
            try:
                href = await link.get_attribute("href") or ""
                if "patents.google.com" in href:
                    await link.scroll_into_view_if_needed()
                    await link.click()
                    found = True
                    log(f"Found and clicked: {href}")
                    break
            except:
                continue

        if not found:
            log("Direct navigation to patents.google.com")  # ✅ Fallback
            await page.goto("https://patents.google.com", wait_until="domcontentloaded")

        await page.wait_for_load_state("domcontentloaded")
        log(f"On page: {page.url}")

        # ── STEP 4: "stent" search ────────────────────────
        log(f'Searching "{SEARCH_QUERY}" on Google Patents ...')
        patent_search = page.locator(
            "input#searchInput, input[name='q'], input[placeholder*='Search']"
        ).first
        await patent_search.wait_for(state="visible", timeout=TIMEOUT_MS)
        await patent_search.click()
        await patent_search.fill(SEARCH_QUERY)
        await patent_search.press("Enter")
        await page.wait_for_load_state("domcontentloaded")

        # ── STEP 5: First result click ────────────────────
        log("Waiting for results to fully load ...")
        await page.wait_for_load_state("networkidle", timeout=TIMEOUT_MS)

        log("Opening first patent result ...")
        first_result = page.locator("a[href*='/patent/']").first
        await first_result.wait_for(state="visible", timeout=TIMEOUT_MS)
        await first_result.scroll_into_view_if_needed()
        await first_result.click()

        await page.wait_for_load_state("domcontentloaded")
        await page.wait_for_load_state("networkidle", timeout=TIMEOUT_MS)
        log(f"Patent page: {page.url}")

        # ── STEP 6: PDF Link શોધો ─────────────────────────
        log("Looking for PDF download link ...")
        pdf_selectors = [
            "a[href$='.pdf']",
            "a:has-text('Download PDF')",
            "a:has-text('PDF')",
            "button:has-text('PDF')",
            "#pdf-link",
            "[data-track-click='pdf_link']",
            ".knowledge-card a[href*='pdf']",
            "a[href*='storage.googleapis.com']",
        ]

        pdf_link = None
        pdf_url  = None

        for sel in pdf_selectors:
            candidate = page.locator(sel).first
            try:
                await candidate.wait_for(state="visible", timeout=5_000)
                if await candidate.is_visible():
                    pdf_link = candidate
                    pdf_url  = await candidate.get_attribute("href")
                    log(f"Found PDF with selector: {sel}")
                    log(f"PDF URL: {pdf_url}")
                    break
            except PlaywrightTimeoutError:
                continue

        # Fallback: બધા hrefs scan
        if pdf_url is None:
            log("Selector miss — scanning all hrefs ...")
            hrefs = await page.eval_on_selector_all(
                "a[href]", "els => els.map(e => e.href)"
            )
            pdf_hrefs = [
                h for h in hrefs
                if ".pdf" in h.lower() or "storage.googleapis" in h.lower()
            ]
            if pdf_hrefs:
                pdf_url  = pdf_hrefs[0]
                pdf_link = page.locator(f"a[href='{pdf_url}']").first
                log(f"Found PDF via scan: {pdf_url}")

        if pdf_url is None:
            log("No PDF found on this patent page.")
            await page.screenshot(path="debug_no_pdf.png")
            await browser.close()
            return

        # ── STEP 7: PDF Download ──────────────────────────
        log("Downloading PDF ...")
        save_path = None
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/124 Safari/537.36"
            ),
            "Referer": page.url,
        }

        # ── METHOD A: Direct HTTP download ─────────────────
        try:
            import httpx
            log("Trying METHOD A — direct HTTP download ...")

            cookies     = await context.cookies()
            cookie_dict = {c["name"]: c["value"] for c in cookies}

            async with httpx.AsyncClient(
                follow_redirects=True, timeout=60
            ) as client:
                response = await client.get(
                    pdf_url, headers=headers, cookies=cookie_dict
                )

            if response.status_code == 200 and b"%PDF" in response.content[:10]:
                cd    = response.headers.get("content-disposition", "")
                match = re.search(r'filename="?([^";\n]+)"?', cd)
                filename = (
                    match.group(1).strip()
                    if match
                    else pdf_url.split("/")[-1].split("?")[0]
                ) or f"{SEARCH_QUERY}_patent.pdf"
                if not filename.endswith(".pdf"):
                    filename += ".pdf"

                save_path = download_dir / filename
                save_path.write_bytes(response.content)
                log("METHOD A success!")
            else:
                log(f"METHOD A failed — HTTP {response.status_code}")

        except ImportError:
            log("httpx not installed — run: pip install httpx")
        except Exception as e:
            log(f"METHOD A error: {e}")

        # ── METHOD B: Playwright download event ────────────
        if save_path is None:
            log("Trying METHOD B — Playwright download event ...")
            try:
                async with context.expect_page(timeout=8_000) as new_page_info:
                    await pdf_link.click()

                new_page = await new_page_info.value
                await new_page.wait_for_load_state("domcontentloaded")
                new_pdf_url = new_page.url
                await new_page.close()

                import httpx
                async with httpx.AsyncClient(follow_redirects=True, timeout=60) as c2:
                    r2 = await c2.get(new_pdf_url, headers=headers)

                if r2.status_code == 200:
                    filename  = f"{SEARCH_QUERY}_patent.pdf"
                    save_path = download_dir / filename
                    save_path.write_bytes(r2.content)
                    log("METHOD B (new tab → HTTP) success!")
                else:
                    log(f"METHOD B new-tab HTTP failed: {r2.status_code}")

            except PlaywrightTimeoutError:
                try:
                    async with page.expect_download(timeout=30_000) as dl_info:
                        await pdf_link.click()

                    download  = await dl_info.value
                    filename  = download.suggested_filename or f"{SEARCH_QUERY}_patent.pdf"
                    save_path = download_dir / filename
                    await download.save_as(save_path)
                    log("METHOD B (same-page download) success!")

                except Exception as e2:
                    log(f"METHOD B same-page failed: {e2}")

            except Exception as e:
                log(f"METHOD B error: {e}")

        # ── STEP 8: Verify ────────────────────────────────
        if save_path and save_path.exists() and save_path.stat().st_size > 1024:
            size_kb = save_path.stat().st_size / 1024
            log("PDF downloaded successfully!")
            log(f"   File : {save_path.resolve()}")
            log(f"   Size : {size_kb:.1f} KB")

            with open(save_path, "rb") as f:
                header = f.read(5)
            if header == b"%PDF-":
                log("   Valid PDF confirmed (%PDF- header found)")
            else:
                log("   WARNING: File may not be a valid PDF")
        else:
            log("Download failed or file too small.")
            await page.screenshot(path="debug_download_fail.png")
            log("Debug screenshot saved: debug_download_fail.png")

        await browser.close()
        log("Done!")


if __name__ == "__main__":
    asyncio.run(run())