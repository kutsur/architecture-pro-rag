# Task 6. Automatic Knowledge Base Update

## Data source

Local folder `Task6/docs/` — drop any `.md` or `.txt` file there and the next
scheduled run will pick it up automatically.

**How new files are detected:**
- File appears → not in `docs_state.json` → indexed
- File changes → MD5 doesn't match stored hash → re-indexed
- File deleted → removed from state (existing vectors stay in FAISS; full rebuild needed to purge)

For other sources the scan step can be swapped out:

| Source      | Replacement                                           |
|-------------|-------------------------------------------------------|
| S3          | `boto3` + object ETag instead of MD5                  |
| Git repo    | `git pull` + `git diff --name-only HEAD~1`            |
| Google Drive| `google-api-python-client` + `modifiedTime`           |
| RSS feed    | `feedparser` + store processed `guid` values          |

---

## Running manually

```bash
# from repo root
source Task2/.venv/bin/activate

# first run — indexes new docs, creates docs_state.json
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task6/update_index.py

# second run — detects no changes, exits immediately
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task6/update_index.py

# custom paths
python Task6/update_index.py --docs Task6/docs --index Task3/vector_index --log Task6/logs/update_index.log
```

---

## Periodic scheduling

### macOS / Linux — cron

```bash
crontab -e
```

Add (daily at 06:00, absolute paths required):

```cron
0 6 * * * cd /Users/nikitakutsur/Storage/courses/git-repos/-architecture-pro-rag && \
    source Task2/.venv/bin/activate && \
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
    python Task6/update_index.py >> Task6/logs/cron.log 2>&1
```

On error: script exits with code `1`, error is written to the log. Cron retries at the next scheduled time (next day).

### Windows — Task Scheduler

```powershell
$Action  = New-ScheduledTaskAction -Execute "python.exe" -Argument "Task6\update_index.py"
$Trigger = New-ScheduledTaskTrigger -Daily -At 6:00AM
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries
Register-ScheduledTask -TaskName "RAGIndexUpdate" -Action $Action -Trigger $Trigger -Settings $Settings
```

### Docker

```yaml
services:
  index-updater:
    build: .
    command: >
      sh -c "while true; do
        python Task6/update_index.py;
        sleep 86400;
      done"
    volumes:
      - ./Task6/docs:/app/Task6/docs
      - ./Task3/vector_index:/app/Task3/vector_index
    restart: unless-stopped
```

---

## Logging

Every run appends to `Task6/logs/update_index.log`:

```
2026-06-27 16:32:03  INFO      ============================================================
2026-06-27 16:32:03  INFO      update_index.py started
2026-06-27 16:32:03  INFO      Scanning .../Task6/docs for changes…
2026-06-27 16:32:03  INFO      Changed / new files: 2
2026-06-27 16:32:03  INFO      Loading embedding model: sentence-transformers/all-MiniLM-L6-v2
2026-06-27 16:32:07  INFO        ✓ Shadowbound.md  →  3 chunks
2026-06-27 16:32:07  INFO        ✓ Shard_Throne.md  →  2 chunks
2026-06-27 16:32:08  INFO      Index updated. +5 chunks | total vectors: 3007 | size: 4510.5 KB
2026-06-27 16:32:08  INFO      index updated at 2026-06-27, 2 files added, 0 errors
2026-06-27 16:32:08  INFO      Finished in 5.1 sec
2026-06-27 16:32:08  INFO      ============================================================
```

Stats of the last run are also saved to `Task6/logs/last_run.json`:

```json
{
  "started_at": "2026-06-27T16:32:03",
  "files_added": 2,
  "chunks_added": 5,
  "errors": [],
  "total_vectors": 3007,
  "finished_at": "2026-06-27T16:32:08",
  "elapsed_sec": 5.1
}
```

---

## Architecture diagram

[arch.puml](./arch.puml)

![Architecture](./arch.png)
