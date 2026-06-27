# Задание 4. Реализация RAG-бота с техниками промптинга

## Запуск

```bash
source Task2/.venv/bin/activate
ollama serve  # в отдельном терминале

OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task4/bot.py
```

## Используемые техники промптинга

- **Few-shot** — в каждый промпт включены 2 примера вопрос-ответ из базы знаний
- **Chain-of-Thought** — системный промпт требует пошагового рассуждения перед ответом

## Примеры диалогов

### Успешные ответы

![Success 1](./screenshots/success-1.png)

![Success 2](./screenshots/success-2.png)

![Success 3](./screenshots/success-3.png)

### Бот не знает ответа

![Failed 1](./screenshots/failed-1.png)

![Failed 2](./screenshots/failed-2.png)
