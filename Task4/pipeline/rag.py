"""
rag.py — RAG pipeline: embed query → FAISS retrieval → local LLM via Ollama.

Run from repo root:
    ollama serve          # in a separate terminal
    python Task4/bot.py
"""

import json
import os
from pathlib import Path

import faiss
import numpy as np
import requests
from sentence_transformers import SentenceTransformer

from .prompts import COT_PROMPT, FEW_SHOT_EXAMPLES, SYSTEM_PROMPT

# Mirror the model and index path from Task3
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 4

LLM_MODEL  = os.getenv("OLLAMA_MODEL", "llama3.2")
OLLAMA_URL = os.getenv("OLLAMA_URL",   "http://localhost:11434")

INDEX_PATH = Path("Task3/vector_index/faiss.index")
META_PATH  = Path("Task3/vector_index/metadata.json")


class RAGPipeline:
    def __init__(self) -> None:
        print(f"  Loading embedding model: {MODEL_NAME}")
        self.embedder = SentenceTransformer(MODEL_NAME)

        if not INDEX_PATH.exists():
            raise FileNotFoundError(
                f"FAISS index not found at {INDEX_PATH}. Run Task3/build_index.py first."
            )
        self.index = faiss.read_index(str(INDEX_PATH))

        with META_PATH.open(encoding="utf-8") as f:
            self.metadata: list[dict] = json.load(f)

        self._check_ollama()

    def _check_ollama(self) -> None:
        try:
            r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
            if r.status_code == 200:
                names = [m["name"].split(":")[0] for m in r.json().get("models", [])]
                if LLM_MODEL in names:
                    print(f"  Ollama ready — model: {LLM_MODEL}")
                else:
                    print(f"  Warning: model '{LLM_MODEL}' not found.")
                    print(f"  Run: ollama pull {LLM_MODEL}")
        except requests.ConnectionError:
            print(f"  Warning: Ollama not reachable at {OLLAMA_URL}.")
            print("  Run: ollama serve")

    def retrieve(self, query: str, top_k: int = TOP_K) -> list[dict]:
        """Embed the query and return top-k similar chunks."""
        # query: prefix mirrors the passage: prefix used at index build time
        emb = self.embedder.encode(
            f"query: {query}",
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        scores, indices = self.index.search(np.array([emb]), top_k)
        return [
            {**self.metadata[idx], "score": float(score)}
            for score, idx in zip(scores[0], indices[0])
        ]

    def generate(self, query: str, chunks: list[dict]) -> str:
        """Build the prompt and call the local LLM via Ollama."""
        context = "\n\n".join(
            f"[{i + 1}] {c['text']}" for i, c in enumerate(chunks)
        )
        examples_text = "\n\n".join(
            f"Q: {ex['question']}\nA: {ex['answer']}" for ex in FEW_SHOT_EXAMPLES
        )

        try:
            response = requests.post(
                f"{OLLAMA_URL}/api/chat",
                json={
                    "model": LLM_MODEL,
                    "messages": [
                        {
                            "role": "system",
                            "content": f"{SYSTEM_PROMPT}\n\n{COT_PROMPT}",
                        },
                        {
                            "role": "user",
                            "content": (
                                f"Examples of correct answers:\n{examples_text}\n\n"
                                f"Context from the knowledge base:\n{context}\n\n"
                                f"Question: {query}"
                            ),
                        },
                    ],
                    "stream": False,
                    "options": {"temperature": 0.1, "num_predict": 600},
                },
                timeout=120,
            )
            response.raise_for_status()
            return response.json()["message"]["content"].strip()
        except requests.ConnectionError:
            return "Error: Ollama is not running. Please start it with: ollama serve"
        except Exception as e:
            return f"Error calling LLM: {e}"

    def answer(self, query: str) -> str:
        chunks = self.retrieve(query)
        return self.generate(query, chunks)
