"""Prepare clean, one-entity plain-text documents from downloaded source pages."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "source_pages"
OUTPUT_DIR = ROOT / "task2_documents"
SOURCE_INDEX = ROOT / "sources.json"
MANIFEST = ROOT / "task2_sources.json"


def clean_article(raw: str) -> tuple[dict[str, str], str]:
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    header_text, separator, body = raw.partition("\n---\n")
    if not separator:
        raise ValueError("missing downloader metadata separator")

    metadata: dict[str, str] = {}
    for line in header_text.splitlines():
        key, sep, value = line.partition(": ")
        if sep:
            metadata[key.strip().lower()] = value.strip()

    title = metadata.get("title")
    if not title:
        raise ValueError("missing article title")

    body = html.unescape(body).replace("\u00a0", " ")
    lines = [line.rstrip() for line in body.splitlines()]
    body = "\n".join(lines).strip()
    body = re.sub(r"\n{3,}", "\n\n", body)
    if "Did you mean:" in body:
        raise ValueError("source is a disambiguation page, not an article")
    if len(body) < 100:
        raise ValueError(f"article text is unexpectedly short ({len(body)} characters)")
    if re.search(r"<\s*/?[a-zA-Z][^>]*>", body):
        raise ValueError("HTML markup remains in the extracted text")
    return metadata, f"# {title}\n\n{body}\n"


def file_slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return slug or "entity"


def main() -> None:
    index = json.loads(SOURCE_INDEX.read_text(encoding="utf-8"))
    prepared: dict[str, str] = {}
    manifest: dict[str, dict[str, str]] = {}
    used: set[str] = set()

    for source_path in sorted(SOURCE_DIR.glob("*.txt")):
        metadata, document = clean_article(source_path.read_text(encoding="utf-8"))
        source = index.get(source_path.stem + ".md", {})
        entity = source.get("source_entity", metadata["title"])
        base = file_slug(entity)
        filename = base + ".txt"
        suffix = 2
        while filename in used:
            filename = f"{base}_{suffix}.txt"
            suffix += 1
        used.add(filename)
        prepared[filename] = document
        manifest[filename] = {
            "entity": entity,
            "article_title": metadata["title"],
            "original_fandom_reference": metadata.get("original fandom reference", ""),
            "retrieved_from": metadata.get("retrieved from", ""),
        }

    if len(prepared) < 30:
        raise RuntimeError(f"expected at least 30 articles, found {len(prepared)}")

    OUTPUT_DIR.mkdir(exist_ok=True)
    for old in OUTPUT_DIR.glob("*.txt"):
        old.unlink()
    for filename, text in prepared.items():
        (OUTPUT_DIR / filename).write_text(text, encoding="utf-8")
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(prepared)} clean article documents in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
