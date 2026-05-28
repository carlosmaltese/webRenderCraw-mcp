"""Playwright-based async web crawling logic."""

from __future__ import annotations

import asyncio
import logging
from typing import TypedDict
from urllib.parse import urljoin, urlparse, urldefrag

from bs4 import BeautifulSoup
from playwright.async_api import (
    async_playwright,
    Browser,
    BrowserContext,
    PlaywrightContextManager,
    TimeoutError as PlaywrightTimeoutError,
)

from .converter import html_to_markdown, extract_title

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------

class PageResult(TypedDict):
    url: str
    title: str
    markdown: str


# ---------------------------------------------------------------------------
# Binary / non-HTML extensions to skip during site crawls
# ---------------------------------------------------------------------------

_SKIP_EXTENSIONS = frozenset(
    {
        ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico",
        ".zip", ".tar", ".gz", ".bz2", ".7z", ".rar",
        ".exe", ".dmg", ".pkg", ".deb", ".rpm",
        ".mp3", ".mp4", ".wav", ".ogg", ".webm", ".avi", ".mov",
        ".woff", ".woff2", ".ttf", ".otf", ".eot",
        ".css", ".js", ".json", ".xml", ".csv",
        ".map",
    }
)

# ---------------------------------------------------------------------------
# Sidebar / navigation selectors for docs crawling
# ---------------------------------------------------------------------------

_SIDEBAR_SELECTORS = [
    "nav",
    "aside",
    "[class*='sidebar']",
    "[class*='side-bar']",
    "[class*='menu']",
    "[class*='toc']",
    "[class*='table-of-contents']",
    "[role='navigation']",
]

# ---------------------------------------------------------------------------
# Browser singleton
# ---------------------------------------------------------------------------

_playwright_ctx: PlaywrightContextManager | None = None
_browser: Browser | None = None
_browser_lock = asyncio.Lock()


async def _get_browser() -> Browser:
    """Return the shared Chromium browser, launching it on first use."""
    global _playwright_ctx, _browser

    async with _browser_lock:
        if _browser is None or not _browser.is_connected():
            _playwright_ctx = async_playwright()
            pw = await _playwright_ctx.__aenter__()
            _browser = await pw.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                ],
            )
            logger.info("Chromium browser launched.")

    return _browser


async def shutdown_browser() -> None:
    """Close the shared browser and Playwright context gracefully."""
    global _playwright_ctx, _browser

    async with _browser_lock:
        if _browser is not None and _browser.is_connected():
            await _browser.close()
            logger.info("Chromium browser closed.")
        _browser = None

        if _playwright_ctx is not None:
            await _playwright_ctx.__aexit__(None, None, None)
            _playwright_ctx = None


# ---------------------------------------------------------------------------
# Low-level page fetching
# ---------------------------------------------------------------------------

async def _fetch_html(url: str, context: BrowserContext) -> str:
    """
    Open *url* in a new page, wait for network idle, and return raw HTML.

    For JS-heavy SPAs (e.g. Salesforce LWC), also waits for the first visible
    text block to appear so we don't capture a loading skeleton.

    Raises on navigation errors; caller is responsible for handling exceptions.
    """
    page = await context.new_page()
    try:
        await page.goto(url, wait_until="networkidle", timeout=60_000)

        # Wait for meaningful content to appear (handles LWC / React / Angular SPAs)
        for selector in [
            "article", "main", "[role='main']",
            ".articleBody", ".content", ".documentation",
            "h1", "h2",
        ]:
            try:
                await page.wait_for_selector(selector, timeout=10_000, state="visible")
                break
            except Exception:
                continue

        # Extra settle time for hydration / lazy-loaded content
        await page.wait_for_timeout(1_500)

        # Use outerHTML from the live DOM (not the initial static HTML),
        # so JS-rendered content (LWC, React, Angular) is included.
        html = await page.evaluate("document.documentElement.outerHTML")
        return html
    finally:
        await page.close()


async def _make_context(browser: Browser) -> BrowserContext:
    """Create a browser context with realistic user-agent settings."""
    return await browser.new_context(
        user_agent=(
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        viewport={"width": 1280, "height": 900},
        java_script_enabled=True,
        ignore_https_errors=True,
    )


# ---------------------------------------------------------------------------
# URL helpers
# ---------------------------------------------------------------------------

def _normalise(url: str) -> str:
    """Strip fragment from a URL and return the canonical form."""
    defragged, _ = urldefrag(url)
    return defragged.rstrip("/")


def _same_origin(url: str, origin: str) -> bool:
    """Return True if *url* is on the same origin (scheme + host) as *origin*."""
    parsed_url = urlparse(url)
    parsed_origin = urlparse(origin)
    return (
        parsed_url.scheme in ("http", "https")
        and parsed_url.netloc == parsed_origin.netloc
    )


_SKIP_PATH_PATTERNS = (
    "/search-result",
    "/search_result",
    "/s/search",
    "/login",
    "/logout",
    "/community/",
    "/feed/",
)


def _should_skip(url: str) -> bool:
    """Return True for URLs that are not worth crawling (binary files, search pages, etc.)."""
    parsed = urlparse(url)
    path = parsed.path.lower()
    _, _, ext = path.rpartition(".")
    if f".{ext}" in _SKIP_EXTENSIONS:
        return True
    return any(pattern in path for pattern in _SKIP_PATH_PATTERNS)


def _extract_links(html: str, base_url: str) -> list[str]:
    """Return all absolute <a href> links found in *html*."""
    soup = BeautifulSoup(html, "lxml")
    links: list[str] = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith(("#", "mailto:", "javascript:")):
            continue
        absolute = urljoin(base_url, href)
        links.append(_normalise(absolute))
    return links


def _extract_sidebar_links(html: str, base_url: str) -> list[str]:
    """
    Return links that appear inside sidebar / nav elements.

    Looks for elements matching any selector in _SIDEBAR_SELECTORS and
    collects all <a href> links within them that are same-origin.
    """
    soup = BeautifulSoup(html, "lxml")
    seen: set[str] = set()
    links: list[str] = []

    for selector in _SIDEBAR_SELECTORS:
        for container in soup.select(selector):
            for a in container.find_all("a", href=True):
                href = a["href"].strip()
                if not href or href.startswith(("#", "mailto:", "javascript:")):
                    continue
                absolute = _normalise(urljoin(base_url, href))
                if absolute not in seen and _same_origin(absolute, base_url):
                    seen.add(absolute)
                    links.append(absolute)

    return links


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def fetch_page(url: str) -> PageResult:
    """
    Fetch a single URL with Playwright and return a PageResult dict.

    Returns a result with an error message in the *markdown* field if the
    page cannot be fetched, rather than raising.
    """
    browser = await _get_browser()
    context = await _make_context(browser)
    try:
        html = await _fetch_html(url, context)
        return PageResult(
            url=url,
            title=extract_title(html),
            markdown=html_to_markdown(html, base_url=url),
        )
    except PlaywrightTimeoutError:
        logger.warning("Timeout fetching %s", url)
        return PageResult(url=url, title="", markdown=f"Error: timed out fetching {url}")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Error fetching %s: %s", url, exc)
        return PageResult(url=url, title="", markdown=f"Error fetching {url}: {exc}")
    finally:
        await context.close()


async def crawl_docs(start_url: str, max_pages: int = 50) -> list[PageResult]:
    """
    Crawl a documentation site by detecting sidebar navigation links.

    1. Fetches *start_url*.
    2. Parses sidebar / nav elements to collect same-origin links.
    3. Fetches each discovered link (up to *max_pages* total, including the
       start page).

    Each page is fetched concurrently in small batches to avoid overwhelming
    the target server.

    Returns a list of PageResult dicts (one per successfully-or-partially
    crawled page).
    """
    browser = await _get_browser()
    context = await _make_context(browser)

    results: list[PageResult] = []
    visited: set[str] = set()

    try:
        # --- Step 1: fetch the landing page ---
        start_norm = _normalise(start_url)
        visited.add(start_norm)

        try:
            html = await _fetch_html(start_url, context)
        except Exception as exc:  # noqa: BLE001
            return [PageResult(url=start_url, title="", markdown=f"Error fetching {start_url}: {exc}")]

        results.append(
            PageResult(
                url=start_url,
                title=extract_title(html),
                markdown=html_to_markdown(html, base_url=start_url),
            )
        )

        # --- Step 2: collect sidebar links ---
        sidebar_links = _extract_sidebar_links(html, base_url=start_url)

        # De-dup, skip already-visited, respect max_pages
        queue: list[str] = []
        for link in sidebar_links:
            if link not in visited and not _should_skip(link):
                visited.add(link)
                queue.append(link)
                if len(results) + len(queue) >= max_pages:
                    break

        # --- Step 3: fetch queued pages in batches of 5 ---
        batch_size = 5
        for i in range(0, len(queue), batch_size):
            batch = queue[i : i + batch_size]
            tasks = [_fetch_page_in_context(url, context) for url in batch]
            batch_results = await asyncio.gather(*tasks, return_exceptions=False)
            results.extend(batch_results)
            if len(results) >= max_pages:
                break

    finally:
        await context.close()

    return results[:max_pages]


async def crawl_site(start_url: str, max_pages: int = 50) -> list[PageResult]:
    """
    Recursively crawl all pages on the same origin as *start_url*.

    Uses a BFS queue. Skips binary file URLs. Stops after *max_pages* unique
    pages have been collected.

    Returns a list of PageResult dicts.
    """
    browser = await _get_browser()
    context = await _make_context(browser)

    results: list[PageResult] = []
    visited: set[str] = set()
    queue: list[str] = [_normalise(start_url)]

    try:
        while queue and len(results) < max_pages:
            # Take a batch from the front of the queue
            batch_size = min(5, max_pages - len(results), len(queue))
            batch = queue[:batch_size]
            queue = queue[batch_size:]

            # Mark as visited before dispatching to avoid duplicate fetches
            for url in batch:
                visited.add(url)

            tasks = [_fetch_page_with_links(url, context, start_url) for url in batch]
            batch_results: list[tuple[PageResult, list[str]]] = await asyncio.gather(
                *tasks, return_exceptions=False
            )

            for page_result, discovered_links in batch_results:
                results.append(page_result)
                for norm in discovered_links:
                    if norm not in visited and norm not in queue:
                        queue.append(norm)

    finally:
        await context.close()

    return results[:max_pages]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

async def _fetch_page_in_context(url: str, context: BrowserContext) -> PageResult:
    """Fetch a single page using the provided browser context."""
    try:
        html = await _fetch_html(url, context)
        return PageResult(
            url=url,
            title=extract_title(html),
            markdown=html_to_markdown(html, base_url=url),
        )
    except PlaywrightTimeoutError:
        logger.warning("Timeout fetching %s", url)
        return PageResult(url=url, title="", markdown=f"Error: timed out fetching {url}")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Error fetching %s: %s", url, exc)
        return PageResult(url=url, title="", markdown=f"Error fetching {url}: {exc}")


async def _fetch_page_with_links(
    url: str,
    context: BrowserContext,
    origin: str,
) -> tuple[PageResult, list[str]]:
    """
    Fetch a page and return both the PageResult and a de-duplicated list of
    same-origin links found on the page.

    Reuses the single HTML fetch for both content conversion and link
    extraction — no second request needed.
    """
    try:
        html = await _fetch_html(url, context)
        result = PageResult(
            url=url,
            title=extract_title(html),
            markdown=html_to_markdown(html, base_url=url),
        )
        # Extract links from the already-fetched HTML (no extra request)
        raw_links = _extract_links(html, base_url=url)
        filtered: list[str] = []
        seen: set[str] = set()
        for link in raw_links:
            norm = _normalise(link)
            if (
                norm not in seen
                and _same_origin(norm, origin)
                and not _should_skip(norm)
            ):
                seen.add(norm)
                filtered.append(norm)
        return result, filtered
    except PlaywrightTimeoutError:
        logger.warning("Timeout fetching %s", url)
        return PageResult(url=url, title="", markdown=f"Error: timed out fetching {url}"), []
    except Exception as exc:  # noqa: BLE001
        logger.warning("Error fetching %s: %s", url, exc)
        return PageResult(url=url, title="", markdown=f"Error fetching {url}: {exc}"), []
