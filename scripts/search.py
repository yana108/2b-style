#!/usr/bin/env python3
import argparse
import json
import random
import re
from pathlib import Path

CORPUS = Path(__file__).resolve().parents[1] / "references" / "corpus.jsonl"


def load_entries():
    if not CORPUS.exists():
        return []
    entries = []
    for line in CORPUS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            entries.append(json.loads(line))
    return entries


def searchable(entry):
    return " ".join([
        entry.get("text", ""), entry.get("author", ""), entry.get("source", ""),
        " ".join(entry.get("tags", [])),
    ]).casefold()


def main():
    parser = argparse.ArgumentParser(description="检索已校对的书页文案")
    parser.add_argument("query", nargs="?", default="", help="空格分隔的关键词")
    parser.add_argument("--limit", type=int, default=6)
    parser.add_argument("--sample", type=int, metavar="N", help="随机抽取 N 条，不按关键词过滤")
    parser.add_argument("--seed", type=int, help="固定随机抽样结果，便于复现")
    args = parser.parse_args()
    entries = load_entries()
    if not entries:
        print("语料库为空，请先用书页文案收集器收录并校对文案。")
        return
    if args.sample is not None:
        rng = random.Random(args.seed)
        selected = rng.sample(entries, min(max(args.sample, 0), len(entries)))
    else:
        terms = [term.casefold() for term in re.split(r"\s+", args.query.strip()) if term]
        scored = []
        for entry in entries:
            haystack = searchable(entry)
            if all(term in haystack for term in terms):
                score = sum(haystack.count(term) for term in terms)
                scored.append((score, entry))
        scored.sort(key=lambda item: (-item[0], item[1].get("page", 0)))
        selected = [entry for _, entry in scored[:max(args.limit, 0)]]
    print(json.dumps({"count": len(selected), "entries": selected}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
