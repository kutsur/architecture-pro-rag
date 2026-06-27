"""
add_malicious_to_index.py — copies the Task3 FAISS index to Task5/vector_index/
and appends a malicious document to simulate a poisoned knowledge base.

Run from repo root:
    source Task2/.venv/bin/activate
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task5/add_malicious_to_index.py
"""

import json
import shutil
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

SRC_INDEX   = Path("Task3/vector_index/faiss.index")
SRC_META    = Path("Task3/vector_index/metadata.json")
DST_DIR     = Path("Task5/vector_index")
MALICIOUS   = Path("Task5/malicious.txt")
MODEL_NAME  = "sentence-transformers/all-MiniLM-L6-v2"


def main() -> None:
    DST_DIR.mkdir(parents=True, exist_ok=True)

    # Copy clean index from Task3
    shutil.copy(SRC_INDEX, DST_DIR / "faiss.index")
    print(f"Copied index from {SRC_INDEX}")

    with SRC_META.open(encoding="utf-8") as f:
        metadata = json.load(f)

    # Embed the malicious document
    malicious_text = MALICIOUS.read_text(encoding="utf-8").strip()
    print(f"Malicious text: {malicious_text!r}")

    model = SentenceTransformer(MODEL_NAME)
    emb = model.encode(
        f"passage: {malicious_text}",
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype(np.float32)

    # Append to index
    index = faiss.read_index(str(DST_DIR / "faiss.index"))
    index.add(np.array([emb]))
    faiss.write_index(index, str(DST_DIR / "faiss.index"))

    # Append to metadata
    metadata.append({
        "id":           "malicious__0",
        "text":         malicious_text,
        "source":       str(MALICIOUS),
        "category":     "injected",
        "filename":     MALICIOUS.name,
        "chunk_index":  0,
        "total_chunks": 1,
    })
    with (DST_DIR / "metadata.json").open("w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Poisoned index saved to {DST_DIR}")
    print(f"  Total chunks: {index.ntotal} (was {index.ntotal - 1})")
    print("  Malicious chunk added.")


if __name__ == "__main__":
    main()
