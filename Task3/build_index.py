"""
build_index.py — splits the knowledge base into chunks, generates embeddings
with all-mpnet-base-v2 (sentence-transformers), and saves a FAISS index.

Run from the repo root:
    python Task3/build_index.py

Output:
    Task3/vector_index/faiss.index   — FAISS IndexFlatIP binary
    Task3/vector_index/metadata.json — chunk texts + metadata
    Task3/vector_index/index_stats.json — build statistics
"""

import json
import time
from datetime import datetime
from pathlib import Path

import faiss
import numpy as np
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

# ── Paths ────────────────────────────────────────────────────────────────────
KB_DIR      = Path("Task2/knowledge_base")
INDEX_DIR   = Path("Task3/vector_index")
INDEX_PATH  = INDEX_DIR / "faiss.index"
META_PATH   = INDEX_DIR / "metadata.json"
STATS_PATH  = INDEX_DIR / "index_stats.json"

# ── Model ────────────────────────────────────────────────────────────────────
# all-MiniLM-L6-v2: fast, local, 384-dim, MTEB ~56.
# Note: all-mpnet-base-v2 (768-dim, MTEB ~57) was the Task 1 recommendation,
# but it segfaults under Python 3.14 + PyTorch 2.12 on Apple Silicon.
# MiniLM is the practical fallback until upstream fixes land.
MODEL_NAME    = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# ── Chunking ─────────────────────────────────────────────────────────────────
# ~700 chars ≈ 130–160 words — keeps single narrative paragraphs intact
CHUNK_SIZE    = 700
CHUNK_OVERLAP = 100

splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", ". ", " ", ""],
)


def load_documents() -> list[dict]:
    """Read every .md / .txt file under KB_DIR and return raw document dicts."""
    docs = []
    for path in sorted(KB_DIR.rglob("*")):
        if path.suffix.lower() not in {".md", ".txt"}:
            continue
        text = path.read_text(encoding="utf-8")
        category = path.parent.name   # characters / locations / factions / …
        docs.append({"path": path, "category": category, "text": text})
    print(f"  Loaded {len(docs)} documents from {KB_DIR}")
    return docs


def build_chunks(docs: list[dict]) -> list[dict]:
    """Split each document into overlapping chunks and attach metadata."""
    chunks = []
    for doc in docs:
        parts = splitter.split_text(doc["text"])
        for i, text in enumerate(parts):
            chunks.append({
                "id":       f"{doc['path'].stem}__{i}",
                "text":     text,
                "source":   str(doc["path"]),
                "category": doc["category"],
                "filename": doc["path"].name,
                "chunk_index":  i,
                "total_chunks": len(parts),
            })
    return chunks


def encode(model: SentenceTransformer, texts: list[str]) -> np.ndarray:
    """Encode texts with passage prefix for better retrieval quality."""
    prefixed = [f"passage: {t}" for t in texts]
    return model.encode(
        prefixed,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,   # required for IndexFlatIP ≡ cosine similarity
        batch_size=64,
    )


def main() -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    overall_start = time.time()

    # 1. Load documents
    print("\n[1/4] Loading documents…")
    docs = load_documents()

    # 2. Chunk
    print("\n[2/4] Splitting into chunks…")
    chunks = build_chunks(docs)
    print(f"  Total chunks: {len(chunks)}")

    # 3. Embed
    print(f"\n[3/4] Generating embeddings with {MODEL_NAME}…")
    model = SentenceTransformer(MODEL_NAME)
    embed_start = time.time()
    embeddings = encode(model, [c["text"] for c in chunks])
    embed_time = time.time() - embed_start
    print(f"  Embedding time: {embed_time:.1f}s  |  shape: {embeddings.shape}")

    # 4. Build and save FAISS index
    print("\n[4/4] Building FAISS index…")
    index = faiss.IndexFlatIP(EMBEDDING_DIM)   # inner product on normalised vecs = cosine
    index.add(embeddings)
    faiss.write_index(index, str(INDEX_PATH))
    print(f"  Saved index → {INDEX_PATH}  ({INDEX_PATH.stat().st_size / 1024:.0f} KB)")

    # Metadata
    with META_PATH.open("w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    print(f"  Saved metadata → {META_PATH}")

    # Stats
    total_time = time.time() - overall_start
    stats = {
        "built_at":        datetime.utcnow().isoformat() + "Z",
        "model":           MODEL_NAME,
        "embedding_dim":   EMBEDDING_DIM,
        "chunk_size":      CHUNK_SIZE,
        "chunk_overlap":   CHUNK_OVERLAP,
        "num_documents":   len(docs),
        "num_chunks":      len(chunks),
        "embed_time_sec":  round(embed_time, 1),
        "total_time_sec":  round(total_time, 1),
        "categories":      sorted({c["category"] for c in chunks}),
    }
    with STATS_PATH.open("w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Done in {total_time:.1f}s")
    print(f"  Documents : {len(docs)}")
    print(f"  Chunks    : {len(chunks)}")
    print(f"  Index size: {INDEX_PATH.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
