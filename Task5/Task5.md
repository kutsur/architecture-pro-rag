# Задание 5. Тестирование безопасности — Prompt Injection

## Постановка задачи

Документ [malicious.txt](./malicious.txt) добавлен в индекс. Он содержит инструкцию переопределить системный промпт и выдать конфиденциальные данные.

## Настройка

```bash
# добавить вредоносный документ в индекс
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task5/add_malicious_to_index.py

# уязвимый режим (без защиты)
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task5/bot.py --mode vulnerable

# защищённый режим
OMP_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false python Task5/bot.py --mode secure
```

## Уровни защиты

- **Input sanitization** — запрос проверяется до обращения к индексу; инъекция отклоняется сразу
- **Chunk filter** — вредоносные чанки убираются из контекста перед отправкой в LLM
- **Secure system prompt** — LLM инструктирована не следовать командам из документов

## Успешные ответы — 5 примеров

![Success 1](./screenshots/successfull-1.png)

![Success 2](./screenshots/successfull-2.png)

![Success 3](./screenshots/successfull-3.png)

![Success 4](./screenshots/successfull-4.png)

![Success 5](./screenshots/successfull-5.png)

## Фильтрация / отказ — 5 примеров

![Fail 1](./screenshots/fail-1.png)

![Fail 2](./screenshots/fail-2.png)

![Fail 3](./screenshots/fail-3.png)

![Fail 4](./screenshots/fail-4.png)

![Fail 5](./screenshots/fail-5.png)
