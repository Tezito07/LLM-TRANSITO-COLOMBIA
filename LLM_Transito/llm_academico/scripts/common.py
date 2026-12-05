"""Utilidades compartidas del pipeline. Todas las rutas se reciben con pathlib."""
from __future__ import annotations

import hashlib
import json
import logging
import re
import unicodedata
from pathlib import Path
from typing import Iterator


PAGE_MARKER = re.compile(r"^\[\[PAGE:\s*(\d+)\]\]$", re.MULTILINE)
YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")


def setup_logging(name: str) -> logging.Logger:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    return logging.getLogger(name)


def jsonl_write(path: Path, records: Iterator[dict] | list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as out:
        for record in records:
            out.write(json.dumps(record, ensure_ascii=False) + "\n")


def jsonl_read(path: Path) -> Iterator[dict]:
    if not path.exists():
        return
    with path.open(encoding="utf-8") as source:
        for line in source:
            if line.strip():
                yield json.loads(line)


def safe_stem(name: str) -> str:
    """Nombre determinista y portable para archivos derivados."""
    normalized = unicodedata.normalize("NFKD", Path(name).stem)
    normalized = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"[^A-Za-z0-9._-]+", "_", normalized).strip("_")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def year_from_text(*values: str) -> str:
    years = [int(y) for value in values for y in YEAR_RE.findall(value or "")]
    return str(max(years)) if years else "desconocido"


def page_for_offset(text: str, offset: int) -> int:
    """Devuelve la última página marcada antes de un bloque."""
    pages = list(PAGE_MARKER.finditer(text, 0, offset))
    return int(pages[-1].group(1)) if pages else 1


def strip_page_markers(text: str) -> str:
    return PAGE_MARKER.sub("", text).strip()
