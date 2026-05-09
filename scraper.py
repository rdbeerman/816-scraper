#!/usr/bin/env python3
"""
816 Museum QR Code Content Scraper
Uses Playwright to scrape JavaScript-rendered pages from http://www.816gcjq.com/dzdtDetail?id=X&type=web
"""

from playwright.sync_api import sync_playwright
import json
import os
import time

BASE_URL = "http://www.816gcjq.com/dzdtDetail"
OUTPUT_DIR = "scraped_data"


def scrape_page(page, id_num):
    """Scrape a single page by ID using Playwright"""
    url = f"{BASE_URL}?id={id_num}&type=web"

    try:
        page.goto(url, wait_until='networkidle', timeout=30000)

        # Wait for content to load
        page.wait_for_timeout(2000)

        # Try to find the detail/content div
        detail_div = page.query_selector('.detail')
        if not detail_div:
            detail_div = page.query_selector('.contentBox')
        if not detail_div:
            detail_div = page.query_selector('.content')

        if not detail_div:
            return None

        # Get text content
        text_content = detail_div.inner_text()

        # Get HTML content
        html_content = detail_div.inner_html()

        # Get title
        title = page.title() or f"Page {id_num}"

        if not text_content or len(text_content.strip()) < 20:
            return None

        return {
            "id": id_num,
            "url": url,
            "title": title,
            "text_content": text_content.strip(),
            "html_content": html_content
        }

    except Exception as e:
        print(f"  Error for ID {id_num}: {e}")
        return None


def find_id_range(page, start=1, max_consecutive_failures=10):
    """Find valid IDs by testing sequentially"""
    valid_ids = []
    consecutive_failures = 0
    id_num = start

    print("Scanning for valid IDs...")

    while consecutive_failures < max_consecutive_failures:
        print(f"Testing ID {id_num}...", end=" ", flush=True)
        result = scrape_page(page, id_num)

        if result:
            print(f"✓ Found content ({len(result['text_content'])} chars)")
            valid_ids.append(id_num)
            consecutive_failures = 0
        else:
            print("✗ Empty or not found")
            consecutive_failures += 1

        id_num += 1
        time.sleep(0.5)

    return valid_ids


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("=" * 60)
    print("816 Museum Content Scraper (Playwright)")
    print("=" * 60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Find all valid IDs
        valid_ids = find_id_range(page, start=1, max_consecutive_failures=15)

        print(f"\nFound {len(valid_ids)} valid pages: {valid_ids}")
        print("\nNow scraping full content...")
        print("-" * 60)

        all_results = []

        for id_num in valid_ids:
            print(f"Scraping ID {id_num}...", flush=True)
            result = scrape_page(page, id_num)

            if result:
                all_results.append(result)

                # Save individual JSON file
                filename = f"{OUTPUT_DIR}/exhibit_{id_num:03d}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)

                # Save plain text version
                txt_filename = f"{OUTPUT_DIR}/exhibit_{id_num:03d}.txt"
                with open(txt_filename, 'w', encoding='utf-8') as f:
                    f.write(f"ID: {id_num}\n")
                    f.write(f"URL: {result['url']}\n")
                    f.write(f"Title: {result['title']}\n")
                    f.write("=" * 60 + "\n\n")
                    f.write(result['text_content'])

                print(f"  Saved: {filename}")

            time.sleep(0.5)

        browser.close()

    # Save combined results
    combined_file = f"{OUTPUT_DIR}/all_exhibits.json"
    with open(combined_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 60)
    print(f"Done! Scraped {len(all_results)} exhibits")
    print(f"Individual files: {OUTPUT_DIR}/exhibit_XXX.json and .txt")
    print(f"Combined file: {combined_file}")
    print("=" * 60)


if __name__ == "__main__":
    main()
