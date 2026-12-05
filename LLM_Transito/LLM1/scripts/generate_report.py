"""Genera el informe Markdown a partir de artefactos ya producidos por el pipeline."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import tiktoken

from common import jsonl_read


def md_counter(counter: Counter) -> str:
    return "\n".join(f"- `{key}`: {value}" for key, value in counter.most_common()) or "- Sin datos"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("."), help="Raíz del proyecto con data/")
    parser.add_argument("--out", type=Path, default=Path("reports/data_report.md"))
    parser.add_argument("--tokenizer", type=Path, help="tokenizer.json propio opcional")
    args = parser.parse_args(); root = args.input
    extracted = list(jsonl_read(root / "data/extracted/manifest.jsonl"))
    failed = list(jsonl_read(root / "data/extracted/failed.jsonl"))
    discarded = list(jsonl_read(root / "data/discarded/discarded.jsonl"))
    duplicates = list(jsonl_read(root / "data/deduped/dedupe_report.jsonl"))
    records = list(jsonl_read(root / "data/clean/corpus.jsonl"))
    text = (root / "data/clean/corpus.txt").read_text(encoding="utf-8") if (root / "data/clean/corpus.txt").exists() else ""
    encoder = tiktoken.get_encoding("r50k_base")
    chars, words = len(text), len(text.split())
    topics = Counter(topic for row in records for topic in row.get("temas", []))
    types = Counter(row.get("tipo", "desconocido") for row in records)
    years = Counter(row.get("anio", "desconocido") for row in records)
    ocr = sum(row.get("paginas_ocr", 0) > 0 for row in extracted)
    unknown = sorted({row.get("fuente_pdf", "desconocido") for row in records if row.get("vigencia") == "desconocido"})
    custom_tokens = "No disponible (no se proporcionó --tokenizer)."
    if args.tokenizer and args.tokenizer.exists():
        from tokenizers import Tokenizer
        custom_tokens = str(len(Tokenizer.from_file(str(args.tokenizer)).encode(text).ids))
    warning = ("**Advertencia:** el corpus es demasiado pequeño para preentrenar un LLM desde cero. "
               "Se recomienda RAG sobre estas fuentes y/o SFT de un modelo base en español; amplíe el corpus general y jurídico antes de intentar preentrenamiento.")
    estimated_tokens = len(encoder.encode(text, allowed_special={"<|endoftext|>"}))
    report = f"""# Informe del corpus jurídico de tránsito colombiano

## Resumen

- PDFs extraídos: {len(extracted)}; con OCR: {ocr}; fallidos: {len(failed)}.
- Documentos descartados: {len(discarded)}.
- Bloques jurídicos: {len(records)}.
- Caracteres: {chars:,}; palabras: {words:,}; tokens estimados (`r50k_base`): {estimated_tokens:,}.
- Tokens con tokenizer propio: {custom_tokens}
- Duplicados eliminados: {len(duplicates)}.

{warning}

## Distribución por tema

{md_counter(topics)}

## Distribución por tipo de norma

{md_counter(types)}

## Distribución por año

{md_counter(years)}

## Descartes y fallos

{md_counter(Counter(item.get('motivo', item.get('error', 'desconocido')) for item in discarded + failed))}

## Vigencia para revisión manual

""" + ("\n".join(f"- {name}" for name in unknown) if unknown else "- Sin documentos pendientes.") + "\n"
    target = args.out if args.out.is_absolute() else root / args.out
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(report, encoding="utf-8")
    print(f"Informe creado: {target}")


if __name__ == "__main__":
    main()
