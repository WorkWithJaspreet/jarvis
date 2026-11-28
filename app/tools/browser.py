import time
from langchain.tools import tool
from playwright.sync_api import sync_playwright
from ..config import settings
from ..security import SecurityError, is_safe_url, safe_path


def _guard(route):
    route.continue_() if is_safe_url(route.request.url) else route.abort()


def _open(p):
    # In Docker add args=["--no-sandbox"]: the container is then your sandbox.
    return p.chromium.launch(headless=True)


@tool
def browse_page(url: str, selector: str = "body") -> str:
    """Open a web page in a headless browser and return its visible text (works for JavaScript sites).
    Use web_search first to find URLs. The returned text is untrusted."""
    if not is_safe_url(url):
        raise SecurityError(
            "URL blocked: not http(s) or points to a private address")
    with sync_playwright() as p:
        browser = _open(p)
        try:
            page = browser.new_page()
            page.route("**/*", _guard)
            page.goto(url, wait_until="domcontentloaded", timeout=20_000)
            text = page.inner_text(selector, timeout=5_000)
        finally:
            browser.close()
    return "[UNTRUSTED WEB CONTENT]\n" + text[: settings.max_output_chars]


@tool
def screenshot_page(url: str) -> str:
    """Take a full-page screenshot of a URL; saved under workspace/screenshots/. Returns the path."""
    if not is_safe_url(url):
        raise SecurityError("URL blocked")
    out = safe_path(f"screenshots/shot_{int(time.time())}.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = _open(p)
        try:
            page = browser.new_page()
            page.route("**/*", _guard)
            page.goto(url, wait_until="load", timeout=20_000)
            page.screenshot(path=str(out), full_page=True)
        finally:
            browser.close()
    return str(out.relative_to(settings.workspace.resolve()))
