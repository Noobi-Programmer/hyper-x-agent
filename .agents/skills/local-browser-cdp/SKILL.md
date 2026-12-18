---
name: local-browser-cdp
description: Attaches agents to a persistent local Chrome session via CDP port 9222 and auto-launches DaVinci Resolve via scripts/app_launcher.py.
---

# Local Agentic Browse & App Launcher

## 1. Launch / Verify Local Apps
Always run `scripts/app_launcher.py` before tasks that need local Chrome (authenticated sessions) or DaVinci Resolve:
```powershell
python scripts/app_launcher.py --app chrome
python scripts/app_launcher.py --app resolve --project "Yugaantar26"
```

## 2. Attach Playwright to Live Local Chrome (CDP)
Once `http://127.0.0.1:9222/json/version` responds, attach Playwright directly to reuse your persistent cookies/tabs in `C:\agent_chrome_profile`:
```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    page = browser.contexts[0].new_page()
    page.goto("https://example.com")
```

## 3. Rules
- Stop immediately and notify the user if any site presents a CAPTCHA or login wall; never attempt to bypass verification challenges.
- Prefer direct APIs/MCPs (`context7`, `search_web`, `cutpilot-resolve`) over browser UI clicks when available.
