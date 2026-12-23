"""Download full article text for local study, keeping the original attribution."""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES_FILE = ROOT / "sources.json"
OUTPUT_DIR = ROOT / "source_pages"
API_URL = "https://hollowknight.wiki/mw/api.php"
ACTIVE_WIKI = "https://hollowknight.wiki/w/"
TITLE_OVERRIDES = {
    # The active wiki disambiguates Hornet's Hollow Knight article from the Silksong character.
    "silk_sentinel.md": "Hornet (Hollow Knight)",
    "the_chasm.md": "The Abyss (Hollow Knight)",
}


def api_extract(title: str) -> tuple[str, str] | None:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "prop": "extracts",
            "titles": title,
            "redirects": "1",
            "explaintext": "1",
            "exsectionformat": "plain",
            "format": "json",
            "formatversion": "2",
        }
    )
    request = urllib.request.Request(
        f"{API_URL}?{params}",
        headers={"User-Agent": "QuantumForgeStudyDownloader/1.0 (personal study)"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = json.loads(response.read().decode("utf-8"))

    pages = payload.get("query", {}).get("pages", [])
    if not pages or "missing" in pages[0]:
        return None
    page = pages[0]
    text = page.get("extract", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not text:
        return None
    return page.get("title", title), text


def main() -> int:
    if not SOURCES_FILE.exists():
        print(f"Missing source index: {SOURCES_FILE}", file=sys.stderr)
        return 2

    source_index = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []
    downloaded = 0
    requested_files = {arg.removesuffix(".txt") for arg in sys.argv[1:]}

    for filename, entry in source_index.items():
        if requested_files and Path(filename).stem not in requested_files:
            continue
        old_url = entry["url"]
        slug = urllib.parse.unquote(urllib.parse.urlparse(old_url).path.rsplit("/", 1)[-1])
        requested_title = TITLE_OVERRIDES.get(filename, slug.replace("_", " "))
        try:
            result = api_extract(requested_title)
            if result is None and entry.get("source_entity") != requested_title:
                result = api_extract(entry["source_entity"])
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            failures.append(f"{filename}: {exc}")
            continue

        if result is None:
            failures.append(f"{filename}: article not found ({requested_title})")
            continue

        page_title, article_text = result
        page_url = ACTIVE_WIKI + urllib.parse.quote(page_title.replace(" ", "_"))
        output_name = Path(filename).with_suffix(".txt").name
        header = (
            f"Title: {page_title}\n"
            f"Original Fandom reference: {old_url}\n"
            f"Retrieved from: {page_url}\n"
            "---\n\n"
        )
        (OUTPUT_DIR / output_name).write_text(header + article_text + "\n", encoding="utf-8")
        print(f"Saved {page_title} ({len(article_text):,} characters)")
        downloaded += 1
        time.sleep(0.5)

    if failures:
        print("\nSome pages could not be downloaded:", file=sys.stderr)
        print("\n".join(failures), file=sys.stderr)
        return 1

    print(f"\nDownloaded {downloaded} pages into {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
