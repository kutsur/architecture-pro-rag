"""
update_index.py — incremental update of the FAISS knowledge-base index.

Scans Task6/docs/ for new or changed Markdown / text files, embeds them,
and appends the resulting vectors to the existing Task3 index.

Usage (from repo root):
    source Task2/.venv/bin/activate
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task6/update_index.py

    # custom paths
    python Task6/update_index.py --docs Task6/docs --index Task3/vector_index

Cron (daily at 06:00):
    0 6 * * * cd /path/to/repo && source Task2/.venv/bin/activate && \\
        OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \\
        python Task6/update_index.py >> Task6/logs/cron.log 2>&1
"""

import argparse
import hashlib
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

import faiss
import numpy as np
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

# ── defaults ────────────────────────────────────────────────────────────────
DOCS_DIR    = Path("Task6/docs")
INDEX_DIR   = Path("Task3/vector_index")
LOG_DIR     = Path("Task6/logs")
STATE_FILE  = "docs_state.json"
LOG_FILE    = "update_index.log"

MODEL_NAME    = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_SIZE    = 700
CHUNK_OVERLAP = 100
SUPPORTED_EXT = {".md", ".txt"}


# ── logging ─────────────────────────────────────────────────────────────────
def setup_logger(log_path: Path) -> logging.Logger:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("update_index")
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter(
        "%(asctime)s  %(levelname)-8s  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    for handler in [logging.FileHandler(log_path, encoding="utf-8"),
                    logging.StreamHandler(sys.stdout)]:
        handler.setFormatter(fmt)
        logger.addHandler(handler)
    return logger


# ── MD5 helpers ─────────────────────────────────────────────────────────────
def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65_536), b""):
            h.update(block)
    return h.hexdigest()


def load_state(state_path: Path) -> dict:
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {}


def save_state(state: dict, state_path: Path) -> None:
    state_path.write_text(
        json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8"
    )


# ── change detection ─────────────────────────────────────────────────────────
def find_changed(docs_dir: Path, state: dict) -> list[Path]:
    """Return files that are new or whose MD5 has changed since last run."""
    changed = []
    for path in sorted(docs_dir.rglob("*")):
        if path.suffix.lower() not in SUPPORTED_EXT:
            continue
        key = str(path)
        md5 = file_md5(path)
        if state.get(key, {}).get("md5") != md5:
            changed.append(path)
    return changed


# ── chunking ─────────────────────────────────────────────────────────────────
def chunk_file(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8", errors="replace")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    parts = splitter.split_text(text)
    category = path.parent.name if path.parent.name != "docs" else "docs"
    return [
        {
            "id":           f"{path.stem}__{i}",
            "text":         part,
            "source":       str(path),
            "category":     category,
            "filename":     path.name,
            "chunk_index":  i,
            "total_chunks": len(parts),
        }
        for i, part in enumerate(parts)
    ]


# ── main ──────────────────────────────────────────────────────────────────────
def run(docs_dir: Path, index_dir: Path, logger: logging.Logger) -> dict:
    start = time.time()
    stats = {
        "started_at":  datetime.now().isoformat(timespec="seconds"),
        "files_added": 0,
        "chunks_added": 0,
        "errors":      [],
    }

    state_path = index_dir / STATE_FILE
    state = load_state(state_path)

    logger.info("Scanning %s for changes…", docs_dir.resolve())
    changed = find_changed(docs_dir, state)

    if not changed:
        logger.info("No changes detected — index is up to date.")
        stats["finished_at"] = datetime.now().isoformat(timespec="seconds")
        stats["elapsed_sec"] = round(time.time() - start, 1)
        return stats

    logger.info("Changed / new files: %d", len(changed))

    # Load existing index and metadata
    index_path = index_dir / "faiss.index"
    meta_path  = index_dir / "metadata.json"

    if not index_path.exists():
        logger.error("FAISS index not found at %s. Run Task3/build_index.py first.", index_path)
        sys.exit(1)

    index = faiss.read_index(str(index_path))
    with meta_path.open(encoding="utf-8") as f:
        metadata: list[dict] = json.load(f)

    # Load embedding model once
    logger.info("Loading embedding model: %s", MODEL_NAME)
    model = SentenceTransformer(MODEL_NAME)

    new_chunks: list[dict] = []

    for path in changed:
        try:
            chunks = chunk_file(path)
            new_chunks.extend(chunks)
            state[str(path)] = {
                "md5":        file_md5(path),
                "indexed_at": datetime.now().isoformat(timespec="seconds"),
            }
            stats["files_added"] += 1
            logger.info("  ✓ %s  →  %d chunks", path.name, len(chunks))
        except Exception as exc:
            msg = f"{path.name}: {exc}"
            stats["errors"].append(msg)
            logger.error("  ✗ %s", msg)

    if new_chunks:
        texts = [f"passage: {c['text']}" for c in new_chunks]
        embeddings = model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=True,
            batch_size=64,
        ).astype(np.float32)

        index.add(embeddings)
        metadata.extend(new_chunks)

        faiss.write_index(index, str(index_path))
        with meta_path.open("w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        save_state(state, state_path)

        stats["chunks_added"]  = len(new_chunks)
        stats["total_vectors"] = index.ntotal
        logger.info(
            "Index updated. +%d chunks | total vectors: %d | size: %.1f KB",
            len(new_chunks),
            index.ntotal,
            index_path.stat().st_size / 1024,
        )

    stats["finished_at"] = datetime.now().isoformat(timespec="seconds")
    stats["elapsed_sec"] = round(time.time() - start, 1)
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Incremental FAISS index updater")
    parser.add_argument("--docs",  default=str(DOCS_DIR),  help="Source documents folder")
    parser.add_argument("--index", default=str(INDEX_DIR), help="FAISS index directory")
    parser.add_argument("--log",   default=str(LOG_DIR / LOG_FILE), help="Log file path")
    args = parser.parse_args()

    docs_dir  = Path(args.docs)
    index_dir = Path(args.index)
    log_path  = Path(args.log)

    logger = setup_logger(log_path)
    logger.info("=" * 60)
    logger.info("update_index.py started")

    if not docs_dir.exists():
        logger.error("Docs directory not found: %s", docs_dir)
        sys.exit(1)

    stats = run(docs_dir, index_dir, logger)

    # Required log format from the assignment
    ts     = stats["started_at"][:10]
    added  = stats["files_added"]
    errors = len(stats["errors"])
    logger.info("index updated at %s, %d files added, %d errors", ts, added, errors)
    logger.info("Finished in %.1f sec", stats["elapsed_sec"])
    logger.info("=" * 60)

    # JSON stats alongside the index
    last_run_path = log_path.parent / "last_run.json"
    last_run_path.parent.mkdir(parents=True, exist_ok=True)
    with last_run_path.open("w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)

    sys.exit(1 if stats["errors"] else 0)


if __name__ == "__main__":
    main()
