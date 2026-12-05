"""Deduplicación documental exacta y por Jaccard/MinHash, con informe auditable."""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

from datasketch import MinHash
from tqdm import tqdm

from common import jsonl_read, jsonl_write, setup_logging, sha256_text, year_from_text


def shingles(text: str, size: int = 5) -> set[str]:
    words = re.findall(r"\w+", text.lower(), re.UNICODE)
    return {" ".join(words[i:i + size]) for i in range(max(0, len(words) - size + 1))} or {" ".join(words)}


def minhash(tokens: set[str], permutations: int) -> MinHash:
    value = MinHash(num_perm=permutations)
    for token in tokens:
        value.update(token.encode("utf-8"))
    return value


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--threshold", type=float, default=0.90)
    parser.add_argument("--num-perm", type=int, default=128)
    args = parser.parse_args()
    logger = setup_logging(__name__); args.out.mkdir(parents=True, exist_ok=True)
    metadata = {x["archivo_limpio"]: x for x in jsonl_read(args.input / "clean_manifest.jsonl")}
    docs = []
    for path in tqdm(sorted(args.input.glob("*.txt")), desc="Indexando duplicados", unit="doc"):
        text = path.read_text(encoding="utf-8")
        docs.append({"path": path, "text": text, "hash": sha256_text(text), "shingles": shingles(text)})
    keep: list[dict] = []; report: list[dict] = []
    for doc in docs:
        duplicate_of = None; similarity = 0.0; exact = False
        for previous in keep:
            if doc["hash"] == previous["hash"]:
                duplicate_of, similarity, exact = previous, 1.0, True
                break
            # Jaccard real: corpus pequeño, más transparente que confiar solo en la estimación.
            union = len(doc["shingles"] | previous["shingles"])
            score = len(doc["shingles"] & previous["shingles"]) / union if union else 0.0
            if score >= args.threshold and score > similarity:
                duplicate_of, similarity = previous, score
        if duplicate_of:
            current_year = int(year_from_text(doc["path"].name, doc["text"][:3000]).replace("desconocido", "0"))
            old_year = int(year_from_text(duplicate_of["path"].name, duplicate_of["text"][:3000]).replace("desconocido", "0"))
            if current_year > old_year:  # Conserva la versión más reciente conocida.
                keep.remove(duplicate_of); keep.append(doc)
                report.append({"eliminado": duplicate_of["path"].name, "conservado": doc["path"].name, "similitud_jaccard": similarity, "exacto": exact, "motivo": "version_mas_reciente"})
            else:
                report.append({"eliminado": doc["path"].name, "conservado": duplicate_of["path"].name, "similitud_jaccard": similarity, "exacto": exact, "motivo": "duplicado"})
        else:
            keep.append(doc)
    kept_meta = []
    for doc in keep:
        shutil.copy2(doc["path"], args.out / doc["path"].name)
        kept_meta.append(metadata.get(doc["path"].name, {"archivo_limpio": doc["path"].name}))
    jsonl_write(args.out / "dedupe_manifest.jsonl", kept_meta)
    jsonl_write(args.out / "dedupe_report.jsonl", report)
    logger.info("Deduplicación: %d conservados, %d eliminados", len(keep), len(report))


if __name__ == "__main__":
    main()
