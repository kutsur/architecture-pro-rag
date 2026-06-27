"""
01_download_wiki.py — downloads Game of Thrones fandom wiki pages via
the MediaWiki API and saves them as clean Markdown files.

Usage:
    python 01_download_wiki.py --urls_file urls.txt --output_dir knowledge_base_original

Requirements:
    pip install requests beautifulsoup4
"""

import os
import re
import time
import random
import argparse
from urllib.parse import urlparse, unquote

import requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
}

session = requests.Session()
session.headers.update(HEADERS)

# Sections to strip from the end of articles
NOISE_SECTIONS = [
    "Gallery", "Appearances", "See also", "References", "External links",
    "Notes", "Behind the scenes", "Image gallery", "Video gallery",
    "In the books", "Family tree",
]


def wiki_api_url(page_url: str) -> tuple[str, str]:
    """Convert a Fandom wiki page URL to a MediaWiki API request URL."""
    parsed = urlparse(page_url)
    base = f"{parsed.scheme}://{parsed.netloc}"
    title = unquote(parsed.path.rstrip("/").split("/")[-1])

    api_url = (
        f"{base}/api.php"
        f"?action=query"
        f"&titles={title}"
        f"&prop=revisions"
        f"&rvprop=content"
        f"&rvslots=main"
        f"&format=json"
        f"&formatversion=2"
    )
    return api_url, title


def fetch_wikitext(page_url: str) -> tuple[str, str]:
    """Fetch raw wikitext via the MediaWiki API. Returns (wikitext, canonical_title)."""
    api_url, title = wiki_api_url(page_url)

    time.sleep(random.uniform(1.5, 3.0))
    resp = session.get(api_url, timeout=20)
    resp.raise_for_status()

    data = resp.json()
    pages = data.get("query", {}).get("pages", [])
    if not pages:
        raise ValueError("Empty pages in API response")

    page = pages[0]
    if page.get("missing"):
        raise ValueError(f"Page not found: {title}")

    wikitext = page["revisions"][0]["slots"]["main"]["content"]
    canonical_title = page.get("title", title)
    return wikitext, canonical_title


def wikitext_to_markdown(wikitext: str) -> str:
    """Convert raw wikitext to clean, readable Markdown."""
    text = wikitext

    # Strip noise sections and everything that follows
    noise_pat = r"==\s*(?:" + "|".join(re.escape(s) for s in NOISE_SECTIONS) + r")\s*==.*"
    text = re.sub(noise_pat, "", text, flags=re.DOTALL | re.IGNORECASE)

    # Remove <ref> footnotes
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.DOTALL)
    text = re.sub(r"<ref[^/]*/?>", "", text)

    # Remove HTML comments
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)

    # Remove {{...}} templates (up to 4 passes for nesting)
    for _ in range(4):
        text = re.sub(r"\{\{[^{}]*\}\}", "", text)

    # Remove [[File:...]] / [[Image:...]] embeds
    text = re.sub(
        r"\[\[(?:File|Image):[^\]]*\]\]", "", text, flags=re.IGNORECASE
    )

    # [[link|label]] → label, [[link]] → link
    text = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", text)

    # [url label] → label; bare [url] → remove
    text = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", text)
    text = re.sub(r"\[https?://\S+\]", "", text)

    # Wiki headings → Markdown
    for level in range(6, 0, -1):
        marker = "=" * level
        text = re.sub(
            rf"^{marker}([^=\n]+){marker}\s*$",
            lambda m, l=level: f"{'#' * l} {m.group(1).strip()}",
            text,
            flags=re.MULTILINE,
        )

    # Bold / italic
    text = re.sub(r"'{3}(.+?)'{3}", r"**\1**", text)
    text = re.sub(r"'{2}(.+?)'{2}", r"*\1*", text)

    # Strip wiki tables
    text = re.sub(r"^\{\|.*?^\|\}", "", text, flags=re.DOTALL | re.MULTILINE)

    # Remove remaining HTML tags
    text = re.sub(r"<[^>]+>", "", text)

    # Collapse excess blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def safe_filename(name: str) -> str:
    """Normalise a wiki title into a safe filesystem name."""
    name = re.sub(r'[<>:"/\\|?*\s]+', "_", name)
    name = re.sub(r"_+", "_", name)
    return name.strip("_")


def main():
    parser = argparse.ArgumentParser(
        description="Download GoT fandom wiki pages as clean Markdown files."
    )
    parser.add_argument(
        "--urls_file", default="urls.txt",
        help="Plain-text file with one fandom URL per line (default: urls.txt)"
    )
    parser.add_argument(
        "--output_dir", default="knowledge_base_original",
        help="Directory for output .md files (default: knowledge_base_original)"
    )
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    with open(args.urls_file, encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    print(f"Downloading {len(urls)} pages → {args.output_dir}/\n")
    num_digits = len(str(len(urls)))

    for i, url in enumerate(urls, start=1):
        print(f"[{i:>{num_digits}}/{len(urls)}] {url}")
        try:
            wikitext, title = fetch_wikitext(url)
            md_text = wikitext_to_markdown(wikitext)

            filename = f"{str(i).zfill(num_digits)}_{safe_filename(title)}.md"
            out_path = os.path.join(args.output_dir, filename)

            with open(out_path, "w", encoding="utf-8") as f:
                f.write(f"# {title}\n\n")
                f.write(md_text)

            print(f"       → saved: {filename}")

        except Exception as ex:
            print(f"       [FAIL] {ex}")

    print(f"\nDone. Files saved in: {args.output_dir}/")


if __name__ == "__main__":
    main()
