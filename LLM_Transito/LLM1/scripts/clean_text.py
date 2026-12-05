"""Limpieza conservadora: corrige forma, nunca cifras ni redacción jurídica."""
from __future__ import annotations

import argparse
import re
import shutil
import unicodedata
from collections import Counter
from pathlib import Path

from ftfy import fix_text
from langdetect import DetectorFactory, detect
from tqdm import tqdm

from common import PAGE_MARKER, jsonl_read, jsonl_write, safe_stem, setup_logging

DetectorFactory.seed = 42
LEGAL_BOUNDARY = re.compile(r"(?im)^\s*((?:art[ií]culo|par[aá]grafo|cap[ií]tulo|t[ií]tulo|numeral)\s+(?:[\wIVXLCM]+)[^\n]*)")
RELEVANT = re.compile(r"\b(tr[aá]nsito|transporte|veh[ií]culo|conductor|carretera|v[ií]a|comparendo|licencia|soat|movilidad|señalizaci[oó]n|runt|automotor|infracci[oó]n)\b", re.I)


def repeated_margin_lines(text: str) -> set[str]:
    """Detecta encabezados/pies repetidos, no frases jurídicas ocasionales."""
    pages = PAGE_MARKER.split(text)
    candidates: list[str] = []
    for idx in range(2, len(pages), 2):
        lines = [x.strip() for x in pages[idx].splitlines() if x.strip()]
        candidates.extend(lines[:2] + lines[-2:])
    threshold = max(3, len(pages) // 3)
    return {line for line, count in Counter(candidates).items() if count >= threshold and len(line) < 180}


def clean_document(raw: str) -> str:
    text = unicodedata.normalize("NFC", fix_text(raw))
    margins = repeated_margin_lines(text)
    lines = []
    for line in text.splitlines():
        if line.strip() in margins:
            continue
        # Solo elimina números que son una línea aislada; preserva numeración jurídica.
        if re.fullmatch(r"\s*\d{1,5}\s*", line) and not re.search(r"art[ií]culo", line, re.I):
            continue
        lines.append(line.rstrip())
    text = "\n".join(lines)
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)  # palabras cortadas
    text = re.sub(r"(?<!\n)\n(?!\[\[PAGE:|\s*(?:Art[ií]culo|Par[aá]grafo|Cap[ií]tulo|T[ií]tulo|Numeral)\b)", " ", text)
    text = LEGAL_BOUNDARY.sub(r"\n\1", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def discard_reason(text: str) -> str | None:
    sample = PAGE_MARKER.sub("", text)[:10000]
    if len(sample.strip()) < 100:
        return "sin_texto_util"
    try:
        if detect(sample) != "es":
            return "idioma_no_espanol"
    except Exception:
        return "idioma_no_determinable"
    if not RELEVANT.search(sample):
        return "sin_relacion_detectable_con_transito_transporte"
    return None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--discarded", type=Path, default=Path("data/discarded"))
    args = parser.parse_args()
    logger = setup_logging(__name__)
    args.out.mkdir(parents=True, exist_ok=True); args.discarded.mkdir(parents=True, exist_ok=True)
    manifest = {x["salida"]: x for x in jsonl_read(args.input / "manifest.jsonl")}
    kept, discarded = [], []
    for source in tqdm(sorted(args.input.glob("*.txt")), desc="Limpiando", unit="doc"):
        if source.name in {"manifest.jsonl", "failed.jsonl"}:
            continue
        raw = source.read_text(encoding="utf-8", errors="replace")
        reason = discard_reason(raw)
        base = manifest.get(source.name, {})
        if reason:
            shutil.copy2(source, args.discarded / source.name)
            discarded.append({"archivo": source.name, "fuente_pdf": base.get("archivo", "desconocido"), "motivo": reason})
            continue
        cleaned = clean_document(raw)
        target = args.out / source.name
        target.write_text(cleaned, encoding="utf-8")
        kept.append({**base, "archivo_limpio": target.name, "caracteres_limpios": len(cleaned)})
    jsonl_write(args.out / "clean_manifest.jsonl", kept)
    jsonl_write(args.discarded / "discarded.jsonl", discarded)
    logger.info("Limpieza: %d conservados; %d descartados", len(kept), len(discarded))


if __name__ == "__main__":
    main()
