"""Tokeniza el dataset práctico v2 y enmascara todo excepto la respuesta."""
from __future__ import annotations

import json
from pathlib import Path

import h5py
import numpy as np
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]


def read(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def encode(rows: list[dict], tokenizer: Tokenizer, context: int, out: Path) -> tuple[int, list[str]]:
    pad = tokenizer.token_to_id("<|pad|>")
    encoded, skipped = [], []
    for row in rows:
        system, user, assistant = row["messages"]
        prefix = f"<|bos|>{system['content']}\n<|user|>\n{user['content']}\n<|assistant|>\n"
        prompt_ids, answer_ids = tokenizer.encode(prefix).ids, tokenizer.encode(assistant["content"] + "<|endoftext|>").ids
        if len(answer_ids) >= context:
            skipped.append(row["id"]); continue
        overflow = max(0, len(prompt_ids) + len(answer_ids) - context)
        ids = (prompt_ids + answer_ids)[-context:]
        assistant_start = max(0, len(prompt_ids) - overflow)
        inputs = ids + [pad] * (context - len(ids))
        shifted = inputs[1:] + [pad]
        targets = np.full(context, -100, dtype=np.int64)
        for position in range(max(0, assistant_start - 1), len(ids) - 1):
            targets[position] = shifted[position]
        encoded.append((inputs, targets))
    values = np.asarray(encoded, dtype=np.int64)
    out.parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(out, "w") as h5:
        h5.create_dataset("input_ids", data=values[:, 0], compression="gzip")
        h5.create_dataset("target_ids", data=values[:, 1], compression="gzip")
        h5.attrs.update(context_length=context, vocab_size=tokenizer.get_vocab_size(), num_sequences=len(values), assistant_only_loss=True)
    return len(encoded), skipped


def main() -> None:
    tokenizer = Tokenizer.from_file(str(ROOT / "data" / "tokenizer" / "tokenizer.json"))
    source, target = ROOT / "data" / "sft_v2", ROOT / "data" / "sft_v2" / "processed"
    report = {}
    for split in ("train", "valid", "test"):
        rows = read(source / f"{split}_practico_{ {'train': 192, 'valid': 24, 'test': 24}[split] }.jsonl")
        report[split] = encode(rows, tokenizer, 256, target / f"{split}_sft_v2.h5")
    print(report)


if __name__ == "__main__":
    main()
