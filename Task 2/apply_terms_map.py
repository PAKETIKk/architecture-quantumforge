"""Apply terms_map.json to the full, cleaned articles from task 2."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "task2_documents"
OUTPUT_DIR = ROOT / "task3_documents"
TERMS_FILE = ROOT / "terms_map.json"
SOURCES_FILE = ROOT / "task2_sources.json"
REPORT_FILE = ROOT / "task3_replacement_report.json"


def make_replacer(mapping: dict[str, str]):
    ordered = sorted(mapping.items(), key=lambda item: len(item[0]), reverse=True)
    pattern = re.compile(
        r"(?<!\w)(?:" + "|".join(re.escape(old) for old, _ in ordered) + r")(?!\w)",
        flags=re.IGNORECASE,
    )
    replacements = {old.casefold(): new for old, new in ordered}
    counts = {old: 0 for old in mapping}

    def replace(text: str) -> str:
        def sub(match: re.Match[str]) -> str:
            original = match.group(0)
            key = original.casefold()
            counts[next(old for old in mapping if old.casefold() == key)] += 1
            replacement = replacements[key]
            preceding = match.string[max(0, match.start() - 5) : match.start()]
            if re.search(r"\bthe\s+$", preceding, flags=re.IGNORECASE) and replacement.startswith("The "):
                replacement = replacement[4:]
            return replacement

        return pattern.sub(sub, text)

    return replace, counts


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "entity"


def main() -> None:
    mapping = json.loads(TERMS_FILE.read_text(encoding="utf-8"))
    sources = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    replacer, counts = make_replacer(mapping)
    docs: dict[str, str] = {}
    used: set[str] = set()

    for source_file in sorted(INPUT_DIR.glob("*.txt")):
        source = sources.get(source_file.name)
        if source is None:
            raise RuntimeError(f"No source metadata for {source_file.name}")
        original_entity = source["entity"]
        alias = mapping.get(original_entity, original_entity)
        base = slug(alias)
        filename = base + ".txt"
        suffix = 2
        while filename in used:
            filename = f"{base}_{suffix}.txt"
            suffix += 1
        used.add(filename)
        text = source_file.read_text(encoding="utf-8")
        docs[filename] = replacer(text).rstrip() + "\n"

    if len(docs) < 30:
        raise RuntimeError(f"Expected 30+ documents, found {len(docs)}")

    OUTPUT_DIR.mkdir(exist_ok=True)
    for old in OUTPUT_DIR.glob("*.txt"):
        old.unlink()
    for filename, text in docs.items():
        (OUTPUT_DIR / filename).write_text(text, encoding="utf-8")
    REPORT_FILE.write_text(
        json.dumps(
            {
                "documents": len(docs),
                "total_replacements": sum(counts.values()),
                "counts_by_original_term": counts,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Created {len(docs)} transformed documents in {OUTPUT_DIR}")
    print(f"Applied {sum(counts.values())} term replacements")


if __name__ == "__main__":
    main()
