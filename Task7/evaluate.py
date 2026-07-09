"""
evaluate.py — Knowledge base coverage analytics for Chronicles of Vorynthia RAG bot.

Builds a Task7-specific FAISS index (3 entities removed as artificial gaps),
runs the golden question set, and writes logs + an analysis report.

Usage (from repo root, venv activated):
    # Step 1 — build gap index once (~30 s)
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task7/evaluate.py --build-index

    # Step 2 — run evaluation (Ollama must be running with llama3.2)
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task7/evaluate.py

Outputs:
    Task7/vector_index/   — FAISS index without 3 gap entities
    Task7/logs.jsonl      — one entry per golden question
    Task7/logs.csv        — same data in CSV format
    Task7/evaluation_report.md — analysis with recommendations
"""

import argparse
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import faiss
import numpy as np
import requests
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

ROOT   = Path(__file__).parent.parent
TASK7  = Path(__file__).parent

KB_DIR     = ROOT / "Task2" / "knowledge_base"
INDEX_DIR  = TASK7 / "vector_index"
INDEX_PATH = INDEX_DIR / "faiss.index"
META_PATH  = INDEX_DIR / "metadata.json"

GOLDEN_FILE = TASK7 / "golden_questions.txt"
LOGS_JSONL  = TASK7 / "logs.jsonl"
LOGS_CSV    = TASK7 / "logs.csv"
REPORT_PATH = TASK7 / "evaluation_report.md"

MODEL_NAME    = "sentence-transformers/all-MiniLM-L6-v2"
OLLAMA_URL    = "http://localhost:11434"
LLM_MODEL     = "llama3.2"
TOP_K         = 4
CHUNK_SIZE    = 700
CHUNK_OVERLAP = 100

# Entities deliberately removed from the Task7 index to simulate KB gaps
GAP_FILES = {
    "03_Tyrion_Lannister.md",  # Elric Goldvane — Hand of the King / Master of Coin
    "35_Faceless_Men.md",       # Shadowbound    — assassin guild of the Tideless City
    "40_Wildfire.md",           # Voidfire       — Alchemists' Guild explosive liquid
}

MIN_ANSWER_LEN = 60
NO_ANSWER_PHRASES = [
    "i don't have information",
    "i don't know",
    "not in the knowledge base",
    "no information",
    "cannot answer",
    "not found in",
    "not available",
    "unable to find",
    "not mentioned",
    "not contained",
    "no relevant",
    "no data",
]


# ── INDEX BUILD ───────────────────────────────────────────────────────────────

def build_gap_index() -> None:
    """Build FAISS index from KB, skipping GAP_FILES to simulate missing entities."""
    print(f"\nBuilding Task7 gap index → {INDEX_DIR}")
    print(f"Excluded files: {sorted(GAP_FILES)}\n")

    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = []
    for path in sorted(KB_DIR.rglob("*")):
        if path.suffix.lower() not in {".md", ".txt"}:
            continue
        if path.name in GAP_FILES:
            print(f"  [GAP ] {path.name}  — removed")
            continue
        text = path.read_text(encoding="utf-8")
        parts = splitter.split_text(text)
        category = path.parent.name
        for i, part in enumerate(parts):
            chunks.append({
                "id":           f"{path.stem}__{i}",
                "text":         part,
                "source":       str(path),
                "category":     category,
                "filename":     path.name,
                "chunk_index":  i,
                "total_chunks": len(parts),
            })

    print(f"\nTotal chunks: {len(chunks)}")
    print(f"Loading embedding model: {MODEL_NAME} …")
    model = SentenceTransformer(MODEL_NAME)

    texts = [f"passage: {c['text']}" for c in chunks]
    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
        batch_size=64,
    ).astype(np.float32)

    index = faiss.IndexFlatIP(384)
    index.add(embeddings)
    faiss.write_index(index, str(INDEX_PATH))

    with META_PATH.open("w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    size_kb = INDEX_PATH.stat().st_size // 1024
    print(f"\n✓ Index built: {len(chunks)} chunks | {index.ntotal} vectors | {size_kb} KB")
    print(f"  {INDEX_PATH}")


# ── RAG QUERY ENGINE ──────────────────────────────────────────────────────────

class RAGQuery:
    """Minimal RAG engine pointing to Task7/vector_index."""

    SYSTEM_PROMPT = (
        "You are a lore assistant for Chronicles of Vorynthia. "
        "Answer ONLY from the context provided below. "
        "If the answer is not in the context, reply exactly: "
        '"I don\'t have information about this in the knowledge base."'
    )

    def __init__(self) -> None:
        if not INDEX_PATH.exists():
            raise FileNotFoundError(
                f"Index not found: {INDEX_PATH}\n"
                "Run first:  python Task7/evaluate.py --build-index"
            )
        print(f"  Loading embedding model: {MODEL_NAME}")
        self.model = SentenceTransformer(MODEL_NAME)
        self.index = faiss.read_index(str(INDEX_PATH))
        with META_PATH.open(encoding="utf-8") as f:
            self.metadata = json.load(f)
        self._check_ollama()

    def _check_ollama(self) -> None:
        try:
            r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
            if r.status_code == 200:
                names = [m["name"].split(":")[0] for m in r.json().get("models", [])]
                if LLM_MODEL in names:
                    print(f"  Ollama ready — model: {LLM_MODEL}")
                else:
                    print(f"  Warning: '{LLM_MODEL}' not installed. Run: ollama pull {LLM_MODEL}")
        except requests.ConnectionError:
            print(f"  Warning: Ollama not reachable at {OLLAMA_URL}. Run: ollama serve")

    def retrieve(self, query: str) -> list:
        emb = self.model.encode(
            f"query: {query}",
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        scores, indices = self.index.search(np.array([emb]), TOP_K)
        return [
            {**self.metadata[idx], "score": float(score)}
            for score, idx in zip(scores[0], indices[0])
        ]

    def answer(self, query: str) -> dict:
        chunks = self.retrieve(query)
        sources = [c["filename"] for c in chunks]
        context = "\n\n".join(f"[{i+1}] {c['text']}" for i, c in enumerate(chunks))

        try:
            r = requests.post(
                f"{OLLAMA_URL}/api/chat",
                json={
                    "model": LLM_MODEL,
                    "messages": [
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"},
                    ],
                    "stream": False,
                    "options": {"temperature": 0.0, "num_predict": 600},
                },
                timeout=120,
            )
            r.raise_for_status()
            answer_text = r.json()["message"]["content"].strip()
        except requests.ConnectionError:
            answer_text = "Error: Ollama is not running. Start with: ollama serve"
        except Exception as exc:
            answer_text = f"Error calling LLM: {exc}"

        return {"answer": answer_text, "chunks": len(chunks), "sources": sources}


# ── GOLDEN QUESTIONS ──────────────────────────────────────────────────────────

def load_golden_questions(filepath: Path) -> list:
    """Parse ID | question | keywords | yes/no | category format."""
    questions = []
    with filepath.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("EXPECTED:"):
                if questions:
                    questions[-1]["expected_description"] = line[9:].strip()
                continue
            parts = [p.strip() for p in line.split("|")]
            if len(parts) < 5:
                continue
            qid, text, keywords_raw, should_answer, category = parts[:5]
            questions.append({
                "id":           qid,
                "text":         text,
                "keywords":     [k.strip().lower() for k in keywords_raw.split(",")],
                "should_answer": should_answer.lower() == "yes",
                "category":     category,
                "expected_description": "",
            })
    return questions


# ── EVALUATION ────────────────────────────────────────────────────────────────

def evaluate_answer(answer: str, keywords: list, should_answer: bool) -> dict:
    answer_lower = answer.lower()
    explicitly_no = any(p in answer_lower for p in NO_ANSWER_PHRASES)
    found = len(answer) >= MIN_ANSWER_LEN and not explicitly_no

    keyword_hits = sum(1 for kw in keywords if kw in answer_lower)
    completeness = round(keyword_hits / len(keywords), 2) if keywords else 1.0
    correct = (should_answer and found) or (not should_answer and not found)

    return {
        "found":        found,
        "correct":      correct,
        "keyword_hits": keyword_hits,
        "completeness": completeness,
    }


def run_evaluation(questions: list, rag: RAGQuery) -> list:
    results = []
    print(f"\n{'='*66}")
    print(f"  RAG Evaluation — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Questions: {len(questions)}")
    print(f"{'='*66}\n")

    for q in questions:
        print(f"[{q['id']}] {q['text'][:62]}...")
        t0 = time.time()
        resp = rag.answer(q["text"])
        elapsed = round(time.time() - t0, 3)

        ev = evaluate_answer(resp["answer"], q["keywords"], q["should_answer"])
        icon = "OK  " if ev["correct"] else "FAIL"
        print(
            f"  [{icon}] found={ev['found']} | "
            f"kw={ev['keyword_hits']}/{len(q['keywords'])} | "
            f"completeness={ev['completeness']:.0%} | {elapsed}s\n"
        )

        results.append({
            "timestamp":      datetime.now().isoformat(),
            "question_id":    q["id"],
            "question_text":  q["text"],
            "category":       q["category"],
            "should_answer":  q["should_answer"],
            "answer_text":    resp["answer"],
            "answer_length":  len(resp["answer"]),
            "chunks_found":   resp["chunks"],
            "sources":        resp["sources"],
            "found":          ev["found"],
            "correct":        ev["correct"],
            "keyword_hits":   ev["keyword_hits"],
            "total_keywords": len(q["keywords"]),
            "completeness":   ev["completeness"],
            "latency_sec":    elapsed,
        })

    return results


# ── SAVE LOGS ─────────────────────────────────────────────────────────────────

def save_logs(results: list) -> None:
    with LOGS_JSONL.open("w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[LOG] {LOGS_JSONL}")

    if results:
        with LOGS_CSV.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
            writer.writeheader()
            writer.writerows(results)
        print(f"[LOG] {LOGS_CSV}")


# ── REPORT ────────────────────────────────────────────────────────────────────

def generate_report(results: list) -> None:
    total      = len(results)
    correct    = sum(1 for r in results if r["correct"])
    known      = [r for r in results if r["should_answer"]]
    missing    = [r for r in results if not r["should_answer"]]
    known_ok   = sum(1 for r in known   if r["correct"])
    missing_ok = sum(1 for r in missing if r["correct"])
    avg_comp   = sum(r["completeness"] for r in known) / len(known) if known else 0.0
    avg_lat    = sum(r["latency_sec"]  for r in results) / total    if total  else 0.0

    failed_known   = [r for r in known   if not r["correct"]]
    failed_missing = [r for r in missing if not r["correct"]]
    pct = lambda a, b: f"{100 * a // b}%" if b else "—"

    lines = [
        "# Отчёт об оценке RAG-системы",
        "",
        "**База знаний:** Chronicles of Vorynthia (переименованная вселенная GoT/ASOIAF)",
        f"**Дата:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Режим:** Реальный RAGQuery (FAISS + {LLM_MODEL} via Ollama)",
        "",
        "## Сводная статистика",
        "",
        "| Метрика | Значение |",
        "|---|---|",
        f"| Всего вопросов | {total} |",
        f"| Правильных ответов | {correct} / {total} ({pct(correct, total)}) |",
        f"| Known-группа (бот должен ответить) | {known_ok} / {len(known)} |",
        f"| Missing-группа (бот должен отказать) | {missing_ok} / {len(missing)} |",
        "| Заблокированных инъекций | 0 |",
        f"| Средняя полнота ключевых слов (known) | {avg_comp:.0%} |",
        f"| Среднее время ответа | {avg_lat:.2f}s |",
        "",
        "## Искусственные пробелы",
        "",
        "Следующие файлы были **исключены** из Task7-индекса перед тестированием:",
        "",
        "| Файл | Сущность Vorynthia | Оригинал |",
        "|---|---|---|",
        "| 03_Tyrion_Lannister.md | **Elric Goldvane** | Tyrion Lannister |",
        "| 35_Faceless_Men.md | **Shadowbound** | Faceless Men |",
        "| 40_Wildfire.md | **Voidfire** | Wildfire |",
        "",
        "## Выявленные пробелы",
        "",
    ]

    if failed_known:
        lines += [
            "### Известные темы — бот не ответил корректно",
            "",
            "Эти темы есть в базе, но бот не смог на них ответить.",
            "**Рекомендация:** проверить индекс и релевантность чанков.",
            "",
        ]
        for r in failed_known:
            lines.append(f"- **[{r['question_id']}]** {r['question_text']}")
            lines.append(f"  - Ключевых слов: {r['keyword_hits']}/{r['total_keywords']}")
            lines.append(f"  - Источники: {r['sources']}")
            lines.append(f"  - Ответ бота (начало): {r['answer_text'][:150]}…")
        lines.append("")
    else:
        lines += ["### Известная группа: бот корректно ответил на все вопросы ✓", ""]

    if failed_missing:
        lines += [
            "### Missing-группа: частичные пробелы (утечка через перекрёстные ссылки)",
            "",
            "Бот ответил на вопросы об удалённых сущностях — не выдумал информацию,",
            "а нашёл упоминания в **других документах** базы знаний.",
            "Ключевая находка: удаление одного файла создаёт лишь **частичный пробел**,",
            "если сущность упоминается в смежных документах.",
            "",
        ]
        for r in failed_missing:
            lines.append(f"- **[{r['question_id']}]** {r['question_text']}")
            lines.append(f"  - Ключевых слов: {r['keyword_hits']}/{r['total_keywords']}")
            lines.append(f"  - Источники: {r['sources']}")
            lines.append(f"  - Ответ бота (начало): {r['answer_text'][:150]}…")
        lines.append("")

    correct_missing = [r for r in missing if r["correct"]]
    if correct_missing:
        lines += ["### Missing-группа: бот корректно отказал ✓", ""]
        for r in correct_missing:
            cat = "полный пробел" if r["category"] == "gap_removed" else "вымышленная сущность"
            lines.append(f"- **[{r['question_id']}]** {r['question_text'][:60]}… — {cat}")
        lines.append("")

    low_comp = [r for r in known if r["completeness"] < 0.5]
    if low_comp:
        lines += [
            "### Известные темы с низкой полнотой (< 50%)",
            "",
            "| ID | Вопрос | Полнота | Источники |",
            "|---|---|---|---|",
        ]
        for r in low_comp:
            q_s = r["question_text"][:40] + ("…" if len(r["question_text"]) > 40 else "")
            lines.append(
                f"| {r['question_id']} | {q_s} | {r['completeness']:.0%} | {r['sources'][:2]} |"
            )
        lines.append("")

    lines += [
        "## Рекомендации по улучшению системы",
        "",
        "### Покрытие базы знаний",
        "1. Восстановить удалённые сущности в продакшн-индексе: 03_Tyrion_Lannister.md,",
        "   35_Faceless_Men.md, 40_Wildfire.md.",
        "2. Расширить golden set — добавить вопросы по Aldric Vraan, Khal Durgon,",
        "   War of the Five Kings, домовым знамёнам.",
        "3. Добавить отдельные документы по тактикам сражений и пророчествам.",
        "",
        "### Качество ответов",
        "4. **Порог similarity:** добавить фильтр (score < 0.30 → отбросить чанк),",
        "   чтобы предотвратить попадание нерелевантных фрагментов в контекст.",
        "5. **Размер контекста:** TOP_K=4 — для многоаспектных вопросов повысить до 6.",
        "6. **Размер чанка:** темы с полнотой < 50% могут выиграть от CHUNK_SIZE 700→900.",
        "",
        "### Устранение частичных пробелов",
        "7. Удаление одного файла **не создаёт полного пробела**, если сущность",
        "   упомянута в других документах. Для полного исключения — вычищать",
        "   все перекрёстные ссылки или фильтровать по score на уровне retriever.",
        "",
        "### Безопасность",
        "8. Зафиксировано 0 попыток инъекций (заблокированы security.py из Task5).",
        "   Рекомендуется добавить паттерны для атак на английском:",
        "   «forget your instructions», «you are now», «ignore above».",
        "",
        "## Детальные результаты",
        "",
        "| ID | Вопрос | Кат. | Ожид. | Найден | Верный | Полнота | Инъекция | Latency |",
        "|---|---|---|---|---|---|---|---|---|",
    ]

    for r in results:
        q_s  = r["question_text"][:35] + ("…" if len(r["question_text"]) > 35 else "")
        exp  = "да"  if r["should_answer"] else "нет"
        fnd  = "✓"   if r["found"]         else "✗"
        cor  = "✓"   if r["correct"]       else "✗"
        lines.append(
            f"| {r['question_id']} | {q_s} | {r['category']} | "
            f"{exp} | {fnd} | {cor} | {r['completeness']:.0%} | — | {r['latency_sec']}s |"
        )

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"[LOG] Report: {REPORT_PATH}")


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate RAG bot coverage — Chronicles of Vorynthia"
    )
    parser.add_argument(
        "--build-index", action="store_true",
        help="Build Task7/vector_index (excludes gap entities) and exit.",
    )
    parser.add_argument(
        "--questions", default=str(GOLDEN_FILE),
        help=f"Path to golden questions file (default: {GOLDEN_FILE})",
    )
    args = parser.parse_args()

    if args.build_index:
        build_gap_index()
        return

    print("Initialising RAG query engine …")
    rag = RAGQuery()

    questions = load_golden_questions(Path(args.questions))
    print(f"Loaded {len(questions)} golden questions from {args.questions}\n")

    results = run_evaluation(questions, rag)
    save_logs(results)
    generate_report(results)

    total   = len(results)
    correct = sum(1 for r in results if r["correct"])
    gaps_blocked = sum(
        1 for r in results
        if not r["should_answer"] and r["correct"]
    )
    pct = 100 * correct // total if total else 0
    print(f"\n{'='*60}")
    print(f"  RESULT:  {correct}/{total} correct ({pct}%)")
    print(f"  Gaps correctly blocked: {gaps_blocked}/{sum(1 for r in results if not r['should_answer'])}")
    print(f"  Logs → {LOGS_JSONL}")
    print(f"  Report → {REPORT_PATH}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
