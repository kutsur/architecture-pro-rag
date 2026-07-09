"""
bot.py — console REPL for the Chronicles of Vorynthia RAG bot.

Usage:
    # from repo root
    source Task2/.venv/bin/activate

    # start Ollama in a separate terminal
    ollama serve
    ollama pull llama3.2   # first time only

    # run the bot
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task4/bot.py

    # use a different model
    OLLAMA_MODEL=mistral python Task4/bot.py
"""

import sys
from pathlib import Path

# Allow 'from pipeline.rag import ...' when running from repo root
sys.path.insert(0, str(Path(__file__).parent))

from pipeline.rag import RAGPipeline  # noqa: E402

BANNER = """
╔══════════════════════════════════════════════╗
║   Chronicles of Vorynthia — RAG Bot          ║
║   Powered by FAISS + Ollama (local LLM)      ║
║   Type 'quit' or 'exit' to stop              ║
╚══════════════════════════════════════════════╝
"""


def main() -> None:
    print(BANNER)
    print("Loading embedding model and FAISS index…")
    rag = RAGPipeline()
    print(f"Ready — {rag.index.ntotal} chunks indexed.\n")

    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break

        if not query:
            continue
        if query.lower() in {"quit", "exit", "q"}:
            print("Goodbye.")
            break

        print("Bot: ", end="", flush=True)
        answer = rag.answer(query)
        print(answer)
        print()


if __name__ == "__main__":
    main()
