"""
02_replace_terms.py — applies terms_map.json substitutions to all Markdown
files in knowledge_base_original/ and writes the results to knowledge_base/.

Terms are applied longest-first to avoid partial matches
(e.g. "Daenerys Targaryen" is replaced before "Targaryen").

Usage:
    python 02_replace_terms.py
    python 02_replace_terms.py --src knowledge_base_original --dst knowledge_base --terms terms_map.json
"""

import json
import os
import re
import argparse
from pathlib import Path


def load_terms(path: str) -> list[tuple[str, str]]:
    """Load terms_map.json and return pairs sorted longest-original-first."""
    with open(path, encoding="utf-8") as f:
        raw: dict[str, str] = json.load(f)
    return sorted(raw.items(), key=lambda x: len(x[0]), reverse=True)


def build_patterns(terms: list[tuple[str, str]]) -> list[tuple[re.Pattern, str]]:
    """Pre-compile a word-boundary regex for every term."""
    patterns = []
    for original, replacement in terms:
        escaped = re.escape(original)
        pattern = re.compile(r"\b" + escaped + r"\b", re.IGNORECASE)
        patterns.append((pattern, replacement))
    return patterns


def replace_text(text: str, patterns: list[tuple[re.Pattern, str]]) -> str:
    for pattern, replacement in patterns:
        text = pattern.sub(replacement, text)
    return text


def clean_templates(text: str) -> str:
    """Strip leftover wiki infobox/template lines (| Key = Value …)."""
    lines = text.splitlines()
    cleaned = [ln for ln in lines if not re.match(r"^\s*\|", ln)]
    return "\n".join(cleaned)


def process_file(src: Path, dst: Path, patterns: list[tuple[re.Pattern, str]]) -> None:
    content = src.read_text(encoding="utf-8")
    content = clean_templates(content)
    replaced = replace_text(content, patterns)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(replaced, encoding="utf-8")


# Maps source filename stem → target subdirectory in knowledge_base/
FILE_CATEGORIES: dict[str, str] = {
    "01_Jon_Snow":             "characters",
    "02_Daenerys_Targaryen":   "characters",
    "03_Tyrion_Lannister":     "characters",
    "04_Cersei_Lannister":     "characters",
    "05_Jaime_Lannister":      "characters",
    "06_Eddard_Stark":         "characters",
    "07_Robb_Stark":           "characters",
    "08_Arya_Stark":           "characters",
    "09_Bran_Stark":           "characters",
    "10_Sansa_Stark":          "characters",
    "11_Theon_Greyjoy":        "characters",
    "12_Stannis_Baratheon":    "characters",
    "13_Melisandre":           "characters",
    "14_Jorah_Mormont":        "characters",
    "15_Petyr_Baelish":        "characters",
    "16_Tywin_Lannister":      "characters",
    "17_Robert_Baratheon":     "characters",
    "18_Khal_Drogo":           "characters",
    "19_Brienne_of_Tarth":     "characters",
    "20_Samwell_Tarly":        "characters",
    "21_Winterfell":           "locations",
    "22_King's_Landing":       "locations",
    "23_The_Wall":             "locations",
    "24_Dragonstone":          "locations",
    "25_Braavos":              "locations",
    "26_Casterly_Rock":        "locations",
    "27_Westeros":             "locations",
    "28_House_Stark":          "factions",
    "29_House_Lannister":      "factions",
    "30_House_Targaryen":      "factions",
    "31_House_Baratheon":      "factions",
    "32_House_Tyrell":         "factions",
    "33_House_Greyjoy":        "factions",
    "34_Night's_Watch":        "factions",
    "35_Faceless_Men":         "factions",
    "36_Dothraki":             "factions",
    "37_Iron_Throne":          "concepts",
    "38_Valyrian_steel":       "concepts",
    "39_Dragon":               "concepts",
    "40_Wildfire":             "concepts",
    "41_War_of_the_Five_Kings": "events",
    "42_Red_Wedding":          "events",
}


def main():
    parser = argparse.ArgumentParser(
        description="Replace GoT terms with Vorynthia equivalents across all .md files."
    )
    parser.add_argument("--src", default="knowledge_base_original",
                        help="Source folder with original files (default: knowledge_base_original)")
    parser.add_argument("--dst", default="knowledge_base",
                        help="Destination folder for replaced files (default: knowledge_base)")
    parser.add_argument("--terms", default="terms_map.json",
                        help="Path to terms_map.json (default: terms_map.json)")
    args = parser.parse_args()

    src_dir = Path(args.src)
    dst_dir = Path(args.dst)

    if not src_dir.exists():
        print(f"[ERROR] Source directory not found: {src_dir}")
        print("Run 01_download_wiki.py first.")
        return

    terms = load_terms(args.terms)
    patterns = build_patterns(terms)
    print(f"Loaded {len(terms)} term mappings from {args.terms}")

    files = sorted(src_dir.rglob("*.md"))
    print(f"Processing {len(files)} files: {src_dir}/ → {dst_dir}/\n")

    for src_file in files:
        stem = src_file.stem
        category = FILE_CATEGORIES.get(stem, "other")
        dst_file = dst_dir / category / src_file.name
        process_file(src_file, dst_file, patterns)
        print(f"  {category}/{src_file.name}")

    print(f"\nDone. {len(files)} files written to {dst_dir}/")


if __name__ == "__main__":
    main()
