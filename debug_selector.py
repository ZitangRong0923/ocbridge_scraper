"""Debug script to inspect page structure and find correct selectors."""
import asyncio
from urllib.parse import urlencode
from playwright.async_api import async_playwright

SEARCH_URL = "https://www.semanticscholar.org/search"
SEARCH_QUERY = "computer architecture"


async def debug_page():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        try:
            params = {"q": SEARCH_QUERY, "sort": "Relevance", "offset": 0}
            url = f"{SEARCH_URL}?{urlencode(params)}"
            print(f"Navigating to: {url}")

            await page.goto(url, wait_until="networkidle", timeout=30000)
            print("Page loaded. Waiting 3 seconds for JavaScript to render content...")
            await asyncio.sleep(3)

            # Check if we got an error page
            error_text = await page.evaluate("() => document.body.innerText")
            if "error" in error_text.lower() or "trouble" in error_text.lower():
                print(f"\n⚠️  ERROR PAGE DETECTED:\n{error_text[:500]}\n")
                print("This might be a temporary server issue. The selectors should be correct when the page loads normally.")

            # Take a screenshot
            await page.screenshot(path="debug_screenshot.png")
            print("Screenshot saved to debug_screenshot.png")

            # Try different selectors
            selectors_to_try = [
                "article.cl-paper-row",
                "div[data-paper-id]",
                "article",
                "[data-test='paper-row']",
                "div.paper-row",
                "[class*='paper']",
            ]

            for selector in selectors_to_try:
                try:
                    count = len(await page.query_selector_all(selector))
                    if count > 0:
                        print(f"\n✓ Found {count} elements with selector: {selector}")
                except:
                    print(f"✗ No elements with selector: {selector}")

            # Get the first element that looks like a paper
            print("\n\nInspecting page structure...")
            html = await page.evaluate("""
                () => {
                    // Try different approaches to find paper elements
                    let papers = [];

                    // Look for articles
                    papers = Array.from(document.querySelectorAll('article'));
                    if (papers.length > 0) {
                        return {
                            found: 'article elements',
                            count: papers.length,
                            firstElement: papers[0].outerHTML.substring(0, 500)
                        };
                    }

                    // Look for divs with data attributes
                    papers = Array.from(document.querySelectorAll('[data-paper-id]'));
                    if (papers.length > 0) {
                        return {
                            found: '[data-paper-id] elements',
                            count: papers.length,
                            firstElement: papers[0].outerHTML.substring(0, 500)
                        };
                    }

                    // Look for paper-row classes
                    papers = Array.from(document.querySelectorAll('[class*="paper"]'));
                    if (papers.length > 0) {
                        return {
                            found: '[class*="paper"] elements',
                            count: papers.length,
                            firstElement: papers[0].outerHTML.substring(0, 500)
                        };
                    }

                    return { found: 'none', count: 0 };
                }
            """)

            print(f"\nFound: {html['found']}")
            print(f"Count: {html['count']}")
            if html['count'] > 0:
                print(f"First element HTML snippet:\n{html['firstElement']}...\n")

            # Get full HTML of first paper
            full_html = await page.evaluate("""
                () => {
                    let el = document.querySelector('article') ||
                             document.querySelector('[data-paper-id]') ||
                             document.querySelector('[class*="paper"]');
                    return el ? el.outerHTML : 'No element found';
                }
            """)

            print("\n" + "="*80)
            print("FULL HTML OF FIRST PAPER ELEMENT:")
            print("="*80)
            print(full_html[:2000])  # Print first 2000 chars
            if len(full_html) > 2000:
                print(f"\n... ({len(full_html) - 2000} more characters)")

        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(debug_page())
