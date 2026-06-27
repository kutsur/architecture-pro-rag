# Задание 2. Подготовка базы знаний

## 1. Выбор предметной области

**Исходная вселенная:** Game of Thrones / «Песнь льда и огня» (Джордж Р.Р. Мартин)

**Целевая вселенная:** Chronicles of Vorynthia («Хроники Воринтии»)

**Почему GoT:** Вселенная хорошо известна LLM по обучающим данным (книги, сценарии сериала, фанвики). Если загрузить оригинальные тексты, модель будет отвечать из памяти, не обращаясь к индексу. После переименования все факты становятся «новыми» для модели — именно то, что нужно для честного тестирования RAG.

---

## 2. Структура базы знаний

```
knowledge_base/
├── characters/     — 14 персонажей
├── locations/      —  8 локаций
├── factions/       —  9 фракций и домов
├── concepts/       —  4 концепции и технологии
├── events/         —  4 ключевых события
└── terms_map.json  — словарь замен
```

**Итого: 39 документов + terms_map.json**

| Категория | Кол-во | Примеры |
|-----------|--------|---------|
| Персонажи | 14 | Kael Voss, Sera Drakmor, Elric Goldvane, Mira Goldvane, Lyra Vraan |
| Локации | 8 | Frostholm, Ashenveil, The Veil, Ashenmere, Silvara, Old Drakmar |
| Фракции | 9 | House Vraan, House Goldvane, Veil Guard, Karaveth, Pale Ones |
| Концепции | 4 | Ashwyrms, Dusksteel, Voidfire, Shard Throne |
| События | 4 | War of Five Lords, The Scarlet Feast, The Great Cold, Stonemark Uprising |

---

## 3. Словарь замен (краткий)

Полный словарь: `knowledge_base/terms_map.json`

### Персонажи

| Оригинал | Замена |
|----------|--------|
| Jon Snow | Kael Voss |
| Daenerys Targaryen | Sera Drakmor |
| Tyrion Lannister | Elric Goldvane |
| Cersei Lannister | Mira Goldvane |
| Jaime Lannister | Daven Goldvane |
| Ned Stark | Aldric Vraan |
| Arya Stark | Lyra Vraan |
| Bran Stark | Bren Vraan |
| Theon Greyjoy | Theron Tidemark |
| Melisandre | Melara |
| Night King | Pale Sovereign |
| Petyr Baelish | Petyr Shadowthorn |

### Локации

| Оригинал | Замена |
|----------|--------|
| Westeros | Vorynthia |
| Winterfell | Frostholm |
| King's Landing | Ashenveil |
| The Wall | The Veil |
| Dragonstone | Ashenmere |
| Braavos | Silvara |
| Casterly Rock | Goldspire |
| Old Valyria | Old Drakmar |

### Концепции и технологии

| Оригинал | Замена |
|----------|--------|
| Iron Throne | Shard Throne |
| Valyrian Steel | Dusksteel |
| Wildfire | Voidfire |
| Dragons | Ashwyrms |
| Direwolves | Ironhounds |
| White Walkers | Pale Ones / Frostborn |
| The Long Night | The Great Cold |
| Night's Watch | The Veil Guard |
| Dothraki | Karaveth |
| Faceless Men | Shadowbound |
| R'hllor / Lord of Light | The Flamecaller |
| Warg / Warging | Mindwalker / Mindwalking |
| Greensight | Dreamsight |

---

## 4. Логика замены терминов

### Принципы

1. **Фонетическая похожесть там, где она помогает запоминанию** — например, `Kael Voss` сохраняет краткость и твёрдость `Jon Snow`; `Melara` звучит похоже на `Melisandre`.

2. **Семантическая связь для названий локаций** — `Ashenveil` (пепельная завеса) вместо `King's Landing` отсылает к теме огня и гибели, свойственной Ашенвейлу по сюжету; `Frostholm` (holm = остров/поселение в скандинавских языках) подчёркивает северный контекст Винтерфелла.

3. **Консистентность внутри семей** — все Старки стали Враан, все Ланнистеры — Голдвейн, все Таргариены — Дракмор. Это сохраняет читабельность документов и позволяет RAG правильно связывать упоминания.

4. **Некоторые концепции оставлены неизменными** — `guest right`, `wight`, `kingsguard`. Они достаточно универсальны и не выдают оригинальную вселенную.

### Скрипт для замены в уже существующих текстах

```python
import json
import re
from pathlib import Path


def build_replacer(terms_map_path: str):
    """Build sorted (longest-first) replacement rules from terms_map.json."""
    with open(terms_map_path, encoding="utf-8") as f:
        raw = json.load(f)

    flat: dict[str, str] = {}
    for section_key, section_val in raw.items():
        if section_key == "_metadata":
            continue
        if isinstance(section_val, dict):
            flat.update(section_val)

    # Sort longest first to avoid partial replacements (e.g. "Ned" inside "Eddard Ned Stark")
    rules = sorted(flat.items(), key=lambda x: len(x[0]), reverse=True)
    return rules


def replace_text(text: str, rules: list[tuple[str, str]]) -> str:
    for original, replacement in rules:
        pattern = r"\b" + re.escape(original) + r"\b"
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    return text


def process_directory(input_dir: Path, output_dir: Path, rules):
    output_dir.mkdir(parents=True, exist_ok=True)
    for src in input_dir.rglob("*.txt"):
        rel = src.relative_to(input_dir)
        dst = output_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(replace_text(src.read_text(encoding="utf-8"), rules), encoding="utf-8")
        print(f"  {src} → {dst}")


if __name__ == "__main__":
    rules = build_replacer("knowledge_base/terms_map.json")
    process_directory(Path("raw_texts"), Path("knowledge_base/replaced"), rules)
```

---

## 5. Проверка уникальности

Чтобы убедиться, что база не «угадывается» моделью из памяти, были выбраны следующие критерии:

| Критерий | Статус |
|----------|--------|
| Ни одно имя персонажа не совпадает с оригиналом | ✅ |
| Ни одно название локации не совпадает с оригиналом | ✅ |
| Ни одно название дома/фракции не совпадает с оригиналом | ✅ |
| Ключевые объекты (Trône, épée, créatures) переименованы | ✅ |
| Текст читаемый и логически связный | ✅ |
| Внутренняя перекрёстная ссылочность (документы ссылаются друг на друга) | ✅ |

Тест: запрос «Кто такой Kael Voss?» без RAG вернёт «не знаю» или галлюцинацию. С RAG — точный ответ из `characters/kael_voss.md`.
