# Задание 3. Создание векторного индекса базы знаний

## Используемая модель

| Параметр | Значение |
|---|---|
| Название | sentence-transformers/all-MiniLM-L6-v2 |
| Размер эмбеддинга | 384 |
| Язык | English |
| Ссылка | https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 |

## База знаний

Использована база знаний Chronicles of Vorynthia (42 файла Markdown, 5 категорий), подготовленная в Task 2.

| Категория | Файлов |
|---|---|
| characters | 20 |
| locations | 7 |
| factions | 9 |
| concepts | 4 |
| events | 2 |

## Статистика индекса

| Параметр | Значение |
|---|---|
| Количество чанков | 3 002 |
| Размер чанка | 700 символов |
| Перекрытие | 100 символов |
| Тип индекса | FAISS IndexFlatIP |
| Время генерации | 17.3 с |
| Размер файла | 4 503 KB |

## Запуск

```bash
source Task2/.venv/bin/activate

# сборка индекса (один раз)
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task3/build_index.py

# поиск
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task3/search.py
```

## Пример запроса к индексу

```
Query: 'What happened at the Scarlet Feast?'

[1] Score: 0.7474 | Source: Task2/knowledge_base/events/42_Red_Wedding.md
    The Scarlet Feast was a massacre that took place during the War of the Five Kings,
    arranged by Lord Walder Greybridge as revenge against Jaeron Vraan...

[2] Score: 0.6114 | Source: Task2/knowledge_base/events/42_Red_Wedding.md
    The events of the Scarlet Feast effectively end the conflict between
    House Vraan and House Goldvane in a decisive victory for the Goldvanes...
```
