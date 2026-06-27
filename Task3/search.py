"""
search.py — query the FAISS vector index built by build_index.py.

Usage:
    # interactive
    python Task3/search.py

    # one-shot
    python Task3/search.py --query "Who is Kael Voss?" --top_k 3
"""

import argparse
import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

INDEX_PATH = Path("Task3/vector_index/faiss.index")
META_PATH  = Path("Task3/vector_index/metadata.json")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_TOP_K = 5


def load_index_and_meta():
    if not INDEX_PATH.exists():
        raise FileNotFoundError(
            f"Index not found at {INDEX_PATH}. Run build_index.py first."
        )
    index = faiss.read_index(str(INDEX_PATH))
    with META_PATH.open(encoding="utf-8") as f:
        metadata = json.load(f)
    return index, metadata


def search(query: str, index, metadata: list[dict],
           model: SentenceTransformer, top_k: int = DEFAULT_TOP_K):
    # Prefix 'query:' mirrors the 'passage:' prefix used at indexing time
    embedding = model.encode(
        f"query: {query}",
        normalize_embeddings=True,
        convert_to_numpy=True,
    )
    scores, indices = index.search(np.array([embedding]), top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        chunk = metadata[idx]
        results.append({
            "score":    float(score),
            "source":   chunk["source"],
            "category": chunk["category"],
            "chunk_id": chunk["id"],
            "text":     chunk["text"],
        })
    return results


def print_results(query: str, results: list[dict]) -> None:
    print(f"\nQuery: {query!r}\n" + "=" * 70)
    for i, r in enumerate(results, 1):
        print(f"\n[{i}] Score: {r['score']:.4f} | Category: {r['category']}")
        print(f"    Source: {r['source']}")
        print(f"    {r['text'][:350].replace(chr(10), ' ')}…")
        print("─" * 70)


def main():
    parser = argparse.ArgumentParser(description="Search the Vorynthia knowledge base.")
    parser.add_argument("--query",  default=None, help="Search query (omit for interactive mode)")
    parser.add_argument("--top_k",  type=int, default=DEFAULT_TOP_K, help="Results to return")
    args = parser.parse_args()

    print("Loading model and index…")
    model    = SentenceTransformer(MODEL_NAME)
    index, metadata = load_index_and_meta()
    print(f"Index ready: {index.ntotal} chunks\n")

    if args.query:
        results = search(args.query, index, metadata, model, args.top_k)
        print_results(args.query, results)
    else:
        while True:
            query = input("Enter query (or 'quit'): ").strip()
            if query.lower() in {"quit", "exit", "q"}:
                break
            if not query:
                continue
            results = search(query, index, metadata, model, args.top_k)
            print_results(query, results)


if __name__ == "__main__":
    main()
