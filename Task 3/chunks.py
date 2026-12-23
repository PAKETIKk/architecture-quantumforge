import json
import re
from pathlib import Path

from transformers import AutoTokenizer
from langchain_text_splitters import RecursiveCharacterTextSplitter

MODEL_ID = "Qwen/Qwen3-Embedding-0.6B"
SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_DIR = SCRIPT_DIR.parent / "Task 2" / "knowledge_base"
OUTPUT_FILE = SCRIPT_DIR / "chunks.jsonl"

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)

splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
    tokenizer,
    chunk_size=800,
    chunk_overlap=160,
    add_start_index=True,
    separators=["\n\n", "\n", ". ", " ", ""],
)

with OUTPUT_FILE.open("w", encoding="utf-8") as out:
    for path in sorted(INPUT_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        documents = splitter.create_documents([text])

        for i, document in enumerate(documents):
            start = document.metadata.get("start_index", 0)
            chunk = document.page_content

            record = {
                "chunk_id": f"{path.stem}:{i:04d}",
                "text": chunk,
                "metadata": {
                    "file": str(path),
                    "entity": path.stem,
                    "chunk_index": i,
                    "start_char": start,
                    "end_char": start + len(chunk),
                    "token_count": len(
                        tokenizer.encode(chunk, add_special_tokens=False)
                    ),
                    "model": MODEL_ID,
                },
            }
            out.write(json.dumps(record, ensure_ascii=False) + "\n")

print(f"Чанки сохранены в {OUTPUT_FILE}")