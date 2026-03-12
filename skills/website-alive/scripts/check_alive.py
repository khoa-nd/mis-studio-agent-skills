#!/usr/bin/env python3
"""
Website Alive Check - Comprehensive health check for a website.

Usage:
    python check_alive.py <url> [--threshold=0.7] [--screenshot=path.png] [--json]

Examples:
    python check_alive.py https://example.com
    python check_alive.py https://example.com --threshold=0.8
    python check_alive.py https://example.com --screenshot=/tmp/site.png --json
"""

import argparse
import json
import sys
import time

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("ERROR: Playwright is not installed.")
    print("Run: pip3 install playwright && python3 -m playwright install chromium")
    sys.exit(1)


def check_website_alive(url, threshold=0.7, screenshot_path=None):
    """
    Perform comprehensive health check on a website.

    Args:
        url: The URL to check
        threshold: Minimum score to pass (0.0 to 1.0, default 0.7)
        screenshot_path: Optional path to save screenshot

    Returns:
        dict with check results
    """
    results = {
        "url": url,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "alive": False,
        "score": 0,
        "http": {},
        "checks": {},
        "details": {}
    }

    console_errors = []
    failed_resources = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})

        # Capture console errors
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        # Capture failed resources
        page.on("requestfailed", lambda req: failed_resources.append({
            "url": req.url,
            "type": req.resource_type
        }))

        try:
            # 1. HTTP Response Check
            start_time = time.time()
            response = page.goto(url, wait_until="networkidle", timeout=30000)
            response_time = int((time.time() - start_time) * 1000)

            results["http"] = {
                "status": response.status if response else 0,
                "ok": response.ok if response else False,
                "responseTime": response_time
            }

            if not response or not response.ok:
                results["alive"] = False
                results["score"] = 0
                browser.close()
                return results

            # Wait a bit more for any lazy-loaded content
            page.wait_for_timeout(2000)

            # Take screenshot if requested
            if screenshot_path:
                page.screenshot(path=screenshot_path, full_page=False)
                results["screenshot"] = screenshot_path

            # 2. Content Presence Check
            content_check = page.evaluate("""() => {
                const bodyText = document.body.innerText.trim();
                const hasH1 = document.querySelector('h1') !== null;
                const errorKeywords = ['404', '500', 'error', 'not found', 'maintenance', 'unavailable', 'page not found'];
                const lowerText = bodyText.toLowerCase();
                const hasError = errorKeywords.some(kw => lowerText.includes(kw));
                return {
                    textLength: bodyText.length,
                    hasContent: bodyText.length > 100,
                    hasH1: hasH1,
                    hasError: hasError
                };
            }""")

            # 3. Layout Integrity Check
            layout_check = page.evaluate("""() => {
                const body = document.body;
                const rect = body.getBoundingClientRect();
                const mainSelectors = 'main, article, [role="main"], .content, #content, #app, #root, #__next, .main-content';
                const main = document.querySelector(mainSelectors);
                const mainRect = main ? main.getBoundingClientRect() : null;
                return {
                    bodyWidth: rect.width,
                    bodyHeight: rect.height,
                    scrollHeight: body.scrollHeight,
                    hasReasonableSize: rect.width > 300 && rect.height > 200,
                    hasMainContent: mainRect !== null && mainRect.height > 50,
                    hasOverflow: document.body.scrollWidth > window.innerWidth + 50
                };
            }""")

            # 4. Visual Rendering Check
            visual_check = page.evaluate("""() => {
                const computed = window.getComputedStyle(document.body);
                const hasCustomStyles = !computed.fontFamily.includes('Times New Roman') ||
                                        computed.backgroundColor !== 'rgba(0, 0, 0, 0)';
                const images = Array.from(document.querySelectorAll('img'));
                const brokenImages = images.filter(img => img.complete && img.naturalWidth === 0).length;
                return {
                    hasStyles: hasCustomStyles,
                    fontFamily: computed.fontFamily.substring(0, 50),
                    backgroundColor: computed.backgroundColor,
                    totalImages: images.length,
                    brokenImages: brokenImages,
                    allImagesOk: brokenImages === 0
                };
            }""")

            # 5. Interactive Readiness Check
            interactive_check = page.evaluate("""() => {
                // Check for stuck loaders
                const loaderSelectors = ['.loading', '.spinner', '[class*="loader"]', '[class*="loading"]', '[class*="spinner"]'];
                let hasStuckLoader = false;
                for (const sel of loaderSelectors) {
                    const el = document.querySelector(sel);
                    if (el) {
                        const style = window.getComputedStyle(el);
                        if (style.display !== 'none' && style.visibility !== 'hidden' && style.opacity !== '0') {
                            hasStuckLoader = true;
                            break;
                        }
                    }
                }

                // Check for blocking overlays
                let hasBlockingOverlay = false;
                const overlays = document.querySelectorAll('[class*="overlay"], [class*="modal"], .backdrop, [class*="backdrop"]');
                for (const el of overlays) {
                    const style = window.getComputedStyle(el);
                    const rect = el.getBoundingClientRect();
                    if (style.display !== 'none' && style.visibility !== 'hidden' &&
                        rect.width > window.innerWidth * 0.8 && rect.height > window.innerHeight * 0.8) {
                        hasBlockingOverlay = true;
                        break;
                    }
                }

                return { hasStuckLoader, hasBlockingOverlay };
            }""")

            # Compile results
            results["checks"] = {
                "hasContent": content_check["hasContent"],
                "hasH1": content_check["hasH1"],
                "noErrorText": not content_check["hasError"],
                "hasReasonableSize": layout_check["hasReasonableSize"],
                "hasMainContent": layout_check["hasMainContent"],
                "noOverflow": not layout_check["hasOverflow"],
                "hasStyles": visual_check["hasStyles"],
                "imagesLoaded": visual_check["allImagesOk"],
                "noConsoleErrors": len(console_errors) == 0,
                "noStuckLoader": not interactive_check["hasStuckLoader"],
                "noBlockingOverlay": not interactive_check["hasBlockingOverlay"],
                "noCriticalResourceFailures": len([r for r in failed_resources if r["type"] in ["stylesheet", "font", "script"]]) == 0
            }

            results["details"] = {
                "textLength": content_check["textLength"],
                "bodyDimensions": f"{layout_check['bodyWidth']}x{layout_check['bodyHeight']}",
                "scrollHeight": layout_check["scrollHeight"],
                "totalImages": visual_check["totalImages"],
                "brokenImages": visual_check["brokenImages"],
                "fontFamily": visual_check["fontFamily"],
                "consoleErrors": console_errors[:5],  # Limit to first 5
                "failedResources": [r for r in failed_resources if r["type"] in ["stylesheet", "font", "script"]][:5]
            }

            # Calculate weighted score
            weights = {
                "hasContent": 0.15,
                "hasH1": 0.05,
                "noErrorText": 0.15,
                "hasReasonableSize": 0.10,
                "hasMainContent": 0.10,
                "noOverflow": 0.05,
                "hasStyles": 0.10,
                "imagesLoaded": 0.10,
                "noConsoleErrors": 0.05,
                "noStuckLoader": 0.05,
                "noBlockingOverlay": 0.05,
                "noCriticalResourceFailures": 0.05
            }

            score = sum(weights[k] for k, v in results["checks"].items() if v)
            results["score"] = round(score, 2)
            results["alive"] = score >= threshold

        except Exception as e:
            results["error"] = str(e)
            results["alive"] = False
            results["score"] = 0
        finally:
            browser.close()

    return results


def print_summary(results):
    """Print human-readable summary of results."""
    status = "PASSED" if results["alive"] else "FAILED"

    print("=" * 60)
    print(f"WEBSITE ALIVE CHECK: {status}")
    print("=" * 60)
    print(f"URL: {results['url']}")
    print(f"Score: {results['score'] * 100:.0f}%")
    print(f"HTTP Status: {results['http'].get('status', 'N/A')}")
    print(f"Response Time: {results['http'].get('responseTime', 'N/A')}ms")

    if results.get("screenshot"):
        print(f"Screenshot: {results['screenshot']}")
    print()

    if results.get("error"):
        print(f"ERROR: {results['error']}")
        return

    print("CHECKS:")
    for check, passed in results["checks"].items():
        status_icon = "+" if passed else "-"
        print(f"  [{status_icon}] {check}")
    print()

    print("DETAILS:")
    for key, value in results["details"].items():
        if key in ["consoleErrors", "failedResources"] and not value:
            continue
        print(f"  {key}: {value}")


def main():
    parser = argparse.ArgumentParser(
        description="Check if a website is alive and displaying correctly",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s https://example.com
  %(prog)s https://example.com --threshold=0.8
  %(prog)s https://example.com --screenshot=/tmp/site.png --json
        """
    )
    parser.add_argument("url", help="URL to check")
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.7,
        help="Minimum score to pass (0.0-1.0, default: 0.7)"
    )
    parser.add_argument(
        "--screenshot",
        help="Path to save screenshot (optional)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON only"
    )

    args = parser.parse_args()

    # Validate URL
    if not args.url.startswith(("http://", "https://")):
        args.url = "https://" + args.url

    # Run check
    results = check_website_alive(
        url=args.url,
        threshold=args.threshold,
        screenshot_path=args.screenshot
    )

    # Output
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print_summary(results)

    # Exit code based on result
    sys.exit(0 if results["alive"] else 1)


if __name__ == "__main__":
    main()
