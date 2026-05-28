"""webRenderCraw MCP server exposing web crawling tools via FastMCP."""

from __future__ import annotations

import asyncio
import logging
import signal
import sys
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from .crawler import (
    fetch_page as _fetch_page,
    crawl_docs as _crawl_docs,
    crawl_site as _crawl_site,
    shutdown_browser,
    PageResult,
)
from .image_handler import process_markdown_images

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# FastMCP instance
# ---------------------------------------------------------------------------

mcp = FastMCP("webRenderCraw")

# ---------------------------------------------------------------------------
# Tool: fetch_page
# ---------------------------------------------------------------------------


@mcp.tool()
async def fetch_page(url: str) -> dict[str, str]:
    """
    Fetch a single web page and return its content as Markdown.

    Uses a headless Chromium browser (via Playwright) and waits for the page
    to fully load JavaScript before converting the HTML to Markdown.  Navigation
    chrome such as headers, footers, sidebars, and cookie banners is stripped
    before conversion for a cleaner result.

    Args:
        url: The full URL to fetch (must start with http:// or https://).

    Returns:
        A dict with keys:
          - url      (str)  The canonical URL that was fetched.
          - title    (str)  Page title extracted from <title> or <h1>.
          - markdown (str)  Clean Markdown representation of the page content.
    """
    logger.info("Tool fetch_page called: url=%s", url)
    result: PageResult = await _fetch_page(url)
    return dict(result)


# ---------------------------------------------------------------------------
# Tool: crawl_docs
# ---------------------------------------------------------------------------


@mcp.tool()
async def crawl_docs(url: str, max_pages: int = 50) -> list[dict[str, str]]:
    """
    Crawl a documentation site by following sidebar / navigation links.

    Fetches the given URL, detects sidebar navigation elements (nav, aside,
    elements with class names containing "sidebar", "menu", "toc", etc.) and
    collects all same-origin links within them.  Each discovered page is then
    fetched and converted to Markdown.

    This tool is optimised for documentation sites where the table of contents
    or sidebar contains most of the relevant links.  It is faster than
    crawl_site for docs sites because it does not follow every link
    recursively.

    Args:
        url:       The URL of the documentation landing page to start from.
        max_pages: Maximum number of pages to crawl (default 50).

    Returns:
        A list of dicts, each with keys:
          - url      (str)  The page URL.
          - title    (str)  Page title.
          - markdown (str)  Clean Markdown content (or an error message if
                            the page could not be fetched).
    """
    logger.info("Tool crawl_docs called: url=%s max_pages=%d", url, max_pages)
    results: list[PageResult] = await _crawl_docs(url, max_pages=max_pages)
    return [dict(r) for r in results]


# ---------------------------------------------------------------------------
# Tool: crawl_site
# ---------------------------------------------------------------------------


@mcp.tool()
async def crawl_site(url: str, max_pages: int = 50) -> list[dict[str, str]]:
    """
    Recursively crawl an entire website, staying within the same origin.

    Starting from the given URL, follows all <a href> links that point to the
    same origin (scheme + host).  Binary file URLs (PDF, images, archives,
    fonts, etc.) are skipped automatically.  The crawl uses breadth-first
    ordering so pages closer to the start URL are visited first.

    Args:
        url:       The seed URL.  Only pages on the same origin will be visited.
        max_pages: Maximum number of unique pages to crawl (default 50).

    Returns:
        A list of dicts, each with keys:
          - url      (str)  The page URL.
          - title    (str)  Page title.
          - markdown (str)  Clean Markdown content (or an error message if
                            the page could not be fetched).
    """
    logger.info("Tool crawl_site called: url=%s max_pages=%d", url, max_pages)
    results: list[PageResult] = await _crawl_site(url, max_pages=max_pages)
    return [dict(r) for r in results]


# ---------------------------------------------------------------------------
# Tool: fetch_page_with_images (MEJORADO)
# ---------------------------------------------------------------------------


@mcp.tool()
async def fetch_page_with_images(
    url: str,
    download_images: bool = True,
    output_dir: str = "",
) -> dict[str, str]:
    """
    Fetch a single web page with automatic image downloading.

    Similar to fetch_page, but with enhanced features:
    - Automatically downloads all images referenced in the page
    - Updates Markdown to use local image references (./images/)
    - Saves images in a separate 'images' subdirectory
    - Includes image count in response

    Args:
        url:               The full URL to fetch (must start with http:// or https://)
        download_images:   Whether to download and embed images (default: True)
        output_dir:        Optional output directory for images (default: temp dir)

    Returns:
        A dict with keys:
          - url           (str)  The canonical URL that was fetched.
          - title         (str)  Page title extracted from <title> or <h1>.
          - markdown      (str)  Markdown with local image references.
          - images_count  (int)  Number of images downloaded.
          - output_dir    (str)  Directory where images were saved.
    """
    logger.info(
        "Tool fetch_page_with_images called: url=%s download_images=%s",
        url,
        download_images,
    )

    # Obtener página básica
    result: dict = dict(await _fetch_page(url))

    if not download_images:
        result["images_count"] = 0
        return result

    # Procesar imágenes
    if not output_dir:
        import tempfile

        output_dir = tempfile.mkdtemp(prefix="webrendercraw_")

    output_path = Path(output_dir)

    markdown, images_count = await process_markdown_images(
        result["markdown"], url, output_path
    )

    result["markdown"] = markdown
    result["images_count"] = images_count
    result["output_dir"] = str(output_path)

    logger.info("✓ Descargadas %d imágenes", images_count)

    return result


# ---------------------------------------------------------------------------
# Tool: crawl_docs_with_images (MEJORADO)
# ---------------------------------------------------------------------------


@mcp.tool()
async def crawl_docs_with_images(
    url: str,
    max_pages: int = 50,
    download_images: bool = True,
    output_dir: str = "",
    include_all_sidebar: bool = False,
) -> list[dict[str, str]]:
    """
    Crawl a documentation site with image downloading and sidebar detection.

    Enhanced version of crawl_docs that:
    - Downloads and embeds images for each page
    - Detects sidebar menu items
    - Offers to download complete sidebar navigation
    - Saves all content with images to output directory

    Args:
        url:                  The documentation landing page URL.
        max_pages:            Maximum number of pages to crawl (default 50).
        download_images:      Whether to download images (default: True).
        output_dir:           Output directory for content and images.
        include_all_sidebar:  Download entire sidebar menu (default: False).

    Returns:
        A list of dicts with:
          - url            (str)   The page URL.
          - title          (str)   Page title.
          - markdown       (str)   Markdown content with local images.
          - images_count   (int)   Number of images downloaded for this page.
    """
    logger.info(
        "Tool crawl_docs_with_images called: url=%s max_pages=%d "
        "include_all_sidebar=%s",
        url,
        max_pages,
        include_all_sidebar,
    )

    if not output_dir:
        import tempfile

        output_dir = tempfile.mkdtemp(prefix="webrendercraw_docs_")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    effective_max = 500 if include_all_sidebar else max_pages
    results: list[dict] = [dict(r) for r in await _crawl_docs(url, max_pages=effective_max)]

    if not download_images:
        return results

    # Procesar imágenes para cada página
    for i, result in enumerate(results, 1):
        logger.info(f"Procesando imágenes: página {i}/{len(results)}")

        markdown, images_count = await process_markdown_images(
            result["markdown"], result["url"], output_path
        )

        result["markdown"] = markdown
        result["images_count"] = images_count

    logger.info("✓ Crawl completado: %d páginas, imágenes descargadas", len(results))

    return results



def _install_shutdown_handlers() -> None:
    """Register SIGINT / SIGTERM handlers to close the browser cleanly."""

    def _handle_signal(signum: int, frame: Any) -> None:  # noqa: ANN401
        logger.info("Received signal %d — shutting down.", signum)
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(shutdown_browser())
        else:
            loop.run_until_complete(shutdown_browser())
        sys.exit(0)

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> None:
    """Start the MCP server (called by the webRenderCraw-mcp console script)."""
    _install_shutdown_handlers()
    logger.info("Starting webRenderCraw MCP server.")
    mcp.run()
