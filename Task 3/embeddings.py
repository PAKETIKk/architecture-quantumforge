import json
from pathlib import Path
import torch
import time

from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
CHUNKS_FILE = ROOT / "chunks.jsonl"
OUTPUT_FILE = ROOT / "embeddings.jsonl"
MODEL_ID = "Qwen/Qwen3-Embedding-0.6B"
BATCH_SIZE = 8

USE_CUDA = torch.cuda.is_available()
DEVICE = "cuda" if USE_CUDA else "cpu"
DTYPE = torch.float16 if USE_CUDA else torch.float32
BATCH_SIZE = 16 if USE_CUDA else 2

model = SentenceTransformer(
    MODEL_ID,
    device=DEVICE,
    model_kwargs={"torch_dtype": DTYPE},
)

print(f"Устройство: {DEVICE}")
if USE_CUDA:
    print(f"GPU: {torch.cuda.get_device_name(0)}")

chunks = [
    json.loads(line)
    for line in CHUNKS_FILE.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

start_time = time.perf_counter()

vectors = model.encode(
    [chunk["text"] for chunk in chunks],
    batch_size=BATCH_SIZE,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True,
)

elapsed = time.perf_counter() - start_time
print(f"Время формирования эмбеддингов: {elapsed:.2f} сек.")

with OUTPUT_FILE.open("w", encoding="utf-8") as output:
    for chunk, vector in zip(chunks, vectors):
        record = {
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "metadata": chunk["metadata"],
            "embedding_model": MODEL_ID,
            "embedding_dimension": len(vector),
            "embedding": vector.tolist(),
        }
        output.write(json.dumps(record, ensure_ascii=False) + "\n")

print(f"Сохранено векторов: {len(vectors)}")
print(f"Размерность: {len(vectors[0]) if len(vectors) else 0}")
print(f"Файл: {OUTPUT_FILE}")