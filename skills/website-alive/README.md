# Website Alive

**A comprehensive website health checker that goes beyond HTTP 200 - verifying visual rendering, content presence, layout integrity, and resource loading to ensure your site is truly alive.**

## Why?

A website returning HTTP 200 doesn't mean it's working. Your site could be:
- Showing a blank page
- Displaying an error message
- Missing CSS styles
- Stuck on a loading spinner
- Blocked by a modal overlay

This tool catches these issues by checking what users actually see.

## Quick Start

```bash
# Setup (one-time)
bash scripts/setup.sh

# Check a website
python3 scripts/check_alive.py https://example.com
```

## Installation

### Automatic

```bash
bash scripts/setup.sh
```

### Manual

```bash
pip3 install playwright
python3 -m playwright install chromium
```

## Usage

```bash
# Basic check
python3 scripts/check_alive.py https://example.com

# With screenshot
python3 scripts/check_alive.py https://example.com --screenshot=/tmp/site.png

# JSON output for automation
python3 scripts/check_alive.py https://example.com --json

# Custom pass threshold (default: 70%)
python3 scripts/check_alive.py https://example.com --threshold=0.9
```

## What It Checks

| Category | Checks | Weight |
|----------|--------|--------|
| **HTTP** | 2xx status code | Required |
| **Content** | Text > 100 chars, H1 exists | 20% |
| **Errors** | No "404", "500", "error" text | 15% |
| **Layout** | Reasonable size, main content, no overflow | 25% |
| **Visual** | CSS applied, images loaded | 20% |
| **Interactive** | No console errors, stuck loaders, blocking overlays | 15% |
| **Resources** | No failed CSS/fonts/scripts | 5% |

## Output

### Human-Readable (default)

```
============================================================
WEBSITE ALIVE CHECK: PASSED
============================================================
URL: https://www.homecredit.ph/
Score: 95%
HTTP Status: 200
Response Time: 6396ms

CHECKS:
  [+] hasContent
  [+] hasH1
  [+] noErrorText
  [+] hasReasonableSize
  [+] hasMainContent
  [-] noOverflow
  [+] hasStyles
  [+] imagesLoaded
  [+] noConsoleErrors
  [+] noStuckLoader
  [+] noBlockingOverlay
  [+] noCriticalResourceFailures
```

### JSON (--json)

```json
{
  "url": "https://example.com",
  "alive": true,
  "score": 0.95,
  "http": { "status": 200, "responseTime": 1234 },
  "checks": { "hasContent": true, "hasH1": true, ... }
}
```

## CI/CD Integration

Exit codes make it easy to integrate:
- `0` - Site is alive
- `1` - Site is not alive

```bash
# In your deployment script
if python3 scripts/check_alive.py https://myapp.com --threshold=0.8; then
    echo "Deployment verified!"
else
    echo "Health check failed!"
    exit 1
fi
```

## Requirements

- Python 3.6+
- Playwright
- Chromium (installed via Playwright)

## License

MIT
