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
        rel = src_file.relative_to(src_dir)
        dst_file = dst_dir / rel
        process_file(src_file, dst_file, patterns)
        print(f"  {rel}")

    print(f"\nDone. {len(files)} files written to {dst_dir}/")


if __name__ == "__main__":
    main()
