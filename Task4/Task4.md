# Task 4. RAG Bot — Chronicles of Vorynthia

## Architecture

```
User query
    │
    ▼
Embedding (all-MiniLM-L6-v2, query: prefix)
    │
    ▼
FAISS IndexFlatIP  ──→  top-4 chunks + metadata
    │
    ▼
Prompt builder
  ├── System prompt  (role + "answer from context only")
  ├── CoT prompt     (step-by-step reasoning instructions)
  ├── Few-shot       (2 Q&A examples from the knowledge base)
  └── Context        (retrieved chunks + user question)
    │
    ▼
Ollama (llama3.2, local)
    │
    ▼
Answer
```

## Prompting techniques

### Few-shot
Two question-answer examples from the Vorynthia knowledge base are included in every prompt. They show the model the expected output format and teach it to cite only context-grounded facts.

### Chain-of-Thought (CoT)
The system prompt instructs the model to reason step by step before answering:
1. Identify which context passages are relevant.
2. Extract key facts from those passages.
3. Compose a concise answer based only on those facts.

## Setup

### Prerequisites

```bash
# Install Ollama
# macOS:  brew install ollama
# Linux:  curl -fsSL https://ollama.com/install.sh | sh

# Pull a model (first time only)
ollama pull llama3.2
# or: ollama pull mistral

# Start the server (leave running in a separate terminal)
ollama serve
```

### Run

```bash
# from repo root
source Task2/.venv/bin/activate
pip install -r Task4/requirements.txt   # only first time

# start the bot
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task4/bot.py

# use a different model
OLLAMA_MODEL=mistral python Task4/bot.py
```

---

## Dialogue examples

### Successful queries

![Success 1](./screenshots/success-1.png)

![Success 2](./screenshots/success-2.png)

![Success 3](./screenshots/success-3.png)

### "I don't know" cases

![Failed 1](./screenshots/failed-1.png)

![Failed 2](./screenshots/failed-2.png)
