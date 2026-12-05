"""Partición reproducible sin fuga: todos los bloques de una norma quedan juntos."""
from __future__ import annotations

import argparse
import random
from collections import Counter, defaultdict
from pathlib import Path

from common import jsonl_read, jsonl_write


def write_split(root: Path, name: str, rows: list[dict]) -> None:
    target = root / name; target.mkdir(parents=True, exist_ok=True)
    jsonl_write(target / "corpus.jsonl", rows)
    (target / "corpus.txt").write_text("\n<|endoftext|>\n".join(x["texto"] for x in rows) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--train", type=float, default=0.90)
    parser.add_argument("--valid", type=float, default=0.05)
    parser.add_argument("--test", type=float, default=0.05)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if abs(args.train + args.valid + args.test - 1) > 1e-9:
        raise ValueError("train + valid + test debe sumar 1")
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in jsonl_read(args.input):
        groups[row["norma"]].append(row)
    keys = list(groups); random.Random(args.seed).shuffle(keys)
    # Norma completa es el grupo anti-fuga. La proporción se calcula por norma,
    # no por número de artículos, para impedir que una norma grande monopolice validación.
    n = len(keys)
    n_train = max(1, round(n * args.train))
    n_valid = max(1, round(n * args.valid))
    n_test = n - n_train - n_valid
    if n_test < 1:
        n_test = 1; n_train = max(1, n_train - 1)
    partitions = {"train": keys[:n_train], "valid": keys[n_train:n_train + n_valid], "test": keys[n_train + n_valid:]}
    assigned = {name: [row for key in part_keys for row in groups[key]] for name, part_keys in partitions.items()}
    for name, rows in assigned.items():
        write_split(args.out, name, rows)
    topic_report = {name: dict(Counter(topic for row in rows for topic in row["temas"])) for name, rows in assigned.items()}
    jsonl_write(args.out / "split_manifest.jsonl", [{"split": name, "bloques": len(rows), "normas": len({r['norma'] for r in rows}), "temas": topic_report[name]} for name, rows in assigned.items()])
    print("Partición:", {name: len(rows) for name, rows in assigned.items()})


if __name__ == "__main__":
    main()
