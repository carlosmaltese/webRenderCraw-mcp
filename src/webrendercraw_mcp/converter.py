"""HTML to Markdown conversion with noise removal."""

import re
from bs4 import BeautifulSoup, Tag
from markdownify import markdownify


# Tags that represent navigation chrome, banners, and other non-content elements
_NOISE_SELECTORS = [
    "nav",
    "header",
    "footer",
    # Cookie / GDPR banners
    "[id*='cookie']",
    "[class*='cookie']",
    "[id*='consent']",
    "[class*='consent']",
    "[id*='gdpr']",
    "[class*='gdpr']",
    # Announcement bars
    "[class*='banner']",
    "[id*='banner']",
    "[class*='announcement']",
    # Sidebars — removed before converting so they do not clutter the output
    "[class*='sidebar']",
    "[class*='side-bar']",
    "[class*='side_bar']",
    "[class='toc']",
    "[id='toc']",
    "[class*='table-of-contents']",
    # Typical skip-navigation / breadcrumb helpers
    "[class*='breadcrumb']",
    "[class*='skip-']",
    # Social share widgets
    "[class*='share']",
    "[class*='social']",
    # Feedback / rating widgets
    "[class*='feedback']",
    "[class*='rating']",
    # Edit-on-GitHub type links
    "[class*='edit-link']",
    "[class*='edit_link']",
    # Pagination controls
    "[class*='pagination']",
    "[class*='pager']",
    # Modals / overlays — but NOT [class*='modal'] as it's too broad and can
    # match legitimate content wrappers on some sites
    "[role='dialog']",
    # Advertisement slots
    "[class*='advert']",
    "[class*='ad-']",
    "[id*='ad-']",
]


# Selectors that should NEVER be removed, even if they match a noise selector.
# These are checked before decomposing any element.
_PRESERVE_SELECTORS = [
    "#content",
    ".slds-text-longform",
    "article",
    "main",
    "[role='main']",
]


def _remove_noise(soup: BeautifulSoup) -> None:
    """Remove navigation chrome, scripts, styles, and non-content elements in-place."""
    # Always strip scripts and styles first — they pollute markdownify output
    for tag in soup.find_all(["script", "style", "noscript", "template"]):
        tag.decompose()

    # Build a set of preserved nodes so noise removal never nukes actual content
    preserved: set = set()
    for sel in _PRESERVE_SELECTORS:
        for node in soup.select(sel):
            preserved.add(id(node))
            for child in node.find_all(True):
                preserved.add(id(child))

    for selector in _NOISE_SELECTORS:
        for tag in soup.select(selector):
            if id(tag) not in preserved:
                tag.decompose()


def _find_main_content(soup: BeautifulSoup) -> Tag:
    """
    Return the most content-rich element.

    Tries selectors from most specific to least specific, picking the first
    match that has enough text to be real content (>100 chars). Falls back
    to <body> if nothing matches.
    """
    for selector in (
        # Salesforce / LWC specific
        "#content",
        ".slds-text-longform",
        "[class*='articleBody']",
        "[class*='article-body']",
        "[class*='cuf-content']",
        # Generic semantic
        "main",
        "[role='main']",
        "article",
        # Common docs frameworks
        "[class*='docs-content']",
        "[class*='page-content']",
        "[class*='post-content']",
        "[class*='markdown-body']",
        "[class*='prose']",
        # Wide fallback — only if text is substantial
        "[class*='content']",
    ):
        node = soup.select_one(selector)
        if node and len(node.get_text(strip=True)) > 100:
            return node

    return soup.body or soup


def _clean_markdown(text: str) -> str:
    """
    Post-process raw markdownify output:
      - Collapse runs of more than 2 consecutive blank lines to exactly 2.
      - Strip leading / trailing whitespace from the whole string.
      - Remove Windows-style carriage returns.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Collapse 3+ consecutive newlines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Remove lines that contain only whitespace
    lines = [line if line.strip() else "" for line in text.split("\n")]
    text = "\n".join(lines)
    # Final pass: collapse again after whitespace-only line cleanup
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def html_to_markdown(html: str, base_url: str = "") -> str:
    """
    Convert an HTML string to clean Markdown.

    Steps:
      1. Parse with BeautifulSoup.
      2. Strip noise elements.
      3. Isolate the main content region.
      4. Convert to Markdown via markdownify.
      5. Clean up excessive blank lines.

    Args:
        html:     Raw HTML source of the page.
        base_url: Optional base URL used to resolve relative links
                  (passed through to markdownify).

    Returns:
        Cleaned Markdown string.
    """
    soup = BeautifulSoup(html, "lxml")

    _remove_noise(soup)

    content_node = _find_main_content(soup)

    md = markdownify(
        str(content_node),
        heading_style="ATX",          # Use # style headings
        bullets="-",                   # Consistent bullet character
        strip=["script", "style"],
        convert_links=True,
    )

    return _clean_markdown(md)


def extract_title(html: str) -> str:
    """
    Extract a human-readable page title from HTML.

    Tries (in order):
      1. <title> tag text
      2. First <h1> tag text
      3. Empty string fallback
    """
    soup = BeautifulSoup(html, "lxml")

    title_tag = soup.find("title")
    if title_tag and title_tag.get_text(strip=True):
        return title_tag.get_text(strip=True)

    h1_tag = soup.find("h1")
    if h1_tag and h1_tag.get_text(strip=True):
        return h1_tag.get_text(strip=True)

    return ""
