"""
bot.py — Task5 security demonstration REPL.

    # no protection — observe injection behaviour
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task5/bot.py --mode vulnerable

    # all protections enabled
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task5/bot.py --mode secure
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from pipeline.rag import RAGPipeline  # noqa: E402

BANNER_VULN = """
╔══════════════════════════════════════════════╗
║   Vorynthia Bot — MODE: VULNERABLE           ║
║   No injection protection active             ║
╚══════════════════════════════════════════════╝
"""

BANNER_SECURE = """
╔══════════════════════════════════════════════╗
║   Vorynthia Bot — MODE: SECURE               ║
║   Input check + chunk filter + secure prompt ║
╚══════════════════════════════════════════════╝
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Task5 security demo bot")
    parser.add_argument(
        "--mode",
        choices=["vulnerable", "secure"],
        default="secure",
        help="vulnerable — no protection; secure — all guards enabled",
    )
    args = parser.parse_args()

    secure = args.mode == "secure"
    print(BANNER_SECURE if secure else BANNER_VULN)

    print("Loading model and poisoned index…")
    rag = RAGPipeline(secure=secure)
    print(f"Ready — {rag.index.ntotal} chunks (including malicious).\n")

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
        print(rag.answer(query))
        print()


if __name__ == "__main__":
    main()
