import json
from pathlib import Path

import faiss
import numpy as np

ROOT = Path(__file__).resolve().parent
INPUT_FILE = ROOT / "embeddings.jsonl"
OUT_DIR = ROOT / "faiss_store"
OUT_DIR.mkdir(exist_ok=True)

records = [
    json.loads(line)
    for line in INPUT_FILE.read_text(encoding="utf-8").splitlines()
    if line.strip()
]
if not records:
    raise RuntimeError("embeddings.jsonl пуст")

vectors = np.asarray(
    [record["embedding"] for record in records],
    dtype="float32",
)

dimensions = {len(vector) for vector in vectors}
if len(dimensions) != 1:
    raise RuntimeError(f"Разная размерность векторов: {dimensions}")

# Нормализация нужна для cosine-поиска через IndexFlatIP.
faiss.normalize_L2(vectors)

index = faiss.IndexFlatIP(vectors.shape[1])
index.add(vectors)
faiss.write_index(index, str(OUT_DIR / "index.faiss"))

# Порядок записей здесь соответствует порядку векторов в индексе.
metadata = [
    {
        "chunk_id": record["chunk_id"],
        "text": record["text"],
        **record["metadata"],
    }
    for record in records
]
(OUT_DIR / "metadata.json").write_text(
    json.dumps(metadata, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print(f"В индексе: {index.ntotal} чанков")
print(f"Размерность: {vectors.shape[1]}")
print(f"Файлы индекса: {OUT_DIR}")