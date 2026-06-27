# Задание 6. Автоматическое ежедневное обновление базы знаний

## Скрипт обновления индекса

Скрипт [update_index.py](./update_index.py) сканирует папку `Task6/docs/` на наличие новых или изменённых файлов и дозаписывает их в индекс:

1. Для каждого файла вычисляется MD5-хэш и сравнивается с сохранённым в `docs_state.json`
2. Новые и изменённые файлы разбиваются на чанки, эмбеддируются и добавляются в FAISS-индекс
3. Состояние обновляется, статистика сохраняется в `logs/last_run.json`

## Запуск

```bash
source Task2/.venv/bin/activate
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task6/update_index.py
```

## Настройка периодического запуска (cron)

```bash
crontab -e
```

```
0 6 * * * cd /path/to/repo && source Task2/.venv/bin/activate && \
    OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false \
    python Task6/update_index.py >> Task6/logs/cron.log 2>&1
```

## Формат лога

```
2026-06-27 16:32:03  INFO      update_index.py started
2026-06-27 16:32:03  INFO      Scanning .../Task6/docs for changes…
2026-06-27 16:32:07  INFO        ✓ Shadowbound.md  →  3 chunks
2026-06-27 16:32:07  INFO        ✓ Shard_Throne.md  →  2 chunks
2026-06-27 16:32:08  INFO      index updated at 2026-06-27, 2 files added, 0 errors
```

## Архитектурная диаграмма

[arch.puml](./arch.puml)

<div align="center">

![Архитектурная диаграмма](./arch.png)

</div>
