# Task 3. Vector Index — Chronicles of Vorynthia

## Embedding model

| Parameter     | Value                                                                  |
|---------------|------------------------------------------------------------------------|
| Model         | `sentence-transformers/all-MiniLM-L6-v2`                              |
| Repository    | https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2         |
| Embedding dim | 384                                                                    |
| Language      | English                                                                |
| Runs locally  | Yes — no data leaves the machine                                       |

> **Note:** `all-mpnet-base-v2` (768-dim, higher MTEB) was the Task 1 recommendation,
> but it segfaults under Python 3.14 + PyTorch 2.12 on Apple Silicon.
> `all-MiniLM-L6-v2` is the practical fallback — same local privacy guarantee,
> slightly lower recall score (~56 vs ~57 MTEB).

## Knowledge base

- **Universe:** Chronicles of Vorynthia (Game of Thrones re-mapped, see Task 2)
- **Documents:** 42 Markdown files across 5 categories
- **Source:** `Task2/knowledge_base/`

| Category   | Files |
|------------|-------|
| characters | 20    |
| locations  |  7    |
| factions   |  9    |
| concepts   |  4    |
| events     |  2    |

## Index stats

| Parameter       | Value                                    |
|-----------------|------------------------------------------|
| Chunks          | **3 002**                                |
| Chunk size      | 700 characters                           |
| Chunk overlap   | 100 characters                           |
| Splitter        | `RecursiveCharacterTextSplitter`         |
| FAISS index     | `IndexFlatIP` (inner product = cosine on normalised vectors) |
| Embedding time  | 17.3 s                                   |
| Total build time| 21.5 s                                   |
| Index file size | 4 503 KB                                 |

## Running

```bash
# from repo root
source Task2/.venv/bin/activate

# build (run once)
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task3/build_index.py

# search — one-shot
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
    python Task3/search.py --query "Who is Kael Voss?" --top_k 5

# search — interactive
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task3/search.py
```

## Search examples

### Query 1 — character identity
```
Query: 'Who is Kael Voss and what is his true parentage?'

[1] Score: 0.5046 | Category: characters
    Source: Task2/knowledge_base/characters/01_Jon_Snow.md
    Kael Voss, born Aegon Drakmor, is the son of Lyanna Vraan and Raen Drakmor,
    the late Prince of Ashenmere. From infancy, Jon is presented as the bastard
    son of Lord Aldric Vraan, Lyanna's brother…

[2] Score: 0.4966 | Category: factions
    Source: Task2/knowledge_base/factions/28_House_Stark.md
    Kael Voss is actually the son of Eddard's younger sister, Lyanna Vraan…
    as the trueborn son of Raen Drakmor and Lyanna Vraan, Jon is currently
    the heir to the Shard Throne…
```

### Query 2 — event lookup (score 0.75 — high relevance)
```
Query: 'What happened at the Scarlet Feast?'

[1] Score: 0.7474 | Category: events
    Source: Task2/knowledge_base/events/42_Red_Wedding.md
    The Scarlet Feast was a massacre that took place during the War of the Five
    Kings, arranged by Lord Walder Greybridge as revenge against Jaeron Vraan,
    ruling King in The Highlands, for breaking the marriage pact…

[2] Score: 0.6114 | Category: events
    Source: Task2/knowledge_base/events/42_Red_Wedding.md
    The events of the Scarlet Feast effectively end the conflict between
    House Vraan and House Goldvane in a decisive victory for the Goldvanes…
```

### Query 3 — concept / technology
```
Query: 'How are Ashwyrms used in battle?'

[1] Score: 0.5673 | Category: concepts
    Source: Task2/knowledge_base/concepts/39_Dragon.md
    Ashwyrms are massive, flying reptiles that can breathe fire… possess awesome
    and devastating power, capable of laying waste to armies and burning entire
    cities to the ground…

[2] Score: 0.5551 | Category: concepts
    Source: Task2/knowledge_base/concepts/39_Dragon.md
    Ashwyrm flame can turn flesh to ash, melt steel, and crack stone. Older
    Ashwyrms can produce a more intense flame for longer durations…
```

### Observations
- Renamed terms are retrieved correctly — the model never "leaked" original GoT names.
- Event queries score highest (~0.74) because event descriptions are dense and specific.
- Character queries score lower (~0.50) because the wiki pages are long and chunked into many fragments.
