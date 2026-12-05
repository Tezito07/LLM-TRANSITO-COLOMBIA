"""Crea bloques jurídicos por artículo y metadatos derivados sin inventar vigencia."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from tqdm import tqdm

from common import jsonl_read, jsonl_write, page_for_offset, safe_stem, strip_page_markers, year_from_text

TOPICS = {
    "licencias_de_conduccion": r"\blicencia(?:s)?\b|escuela de conducci",
    "registro_de_vehiculos_RUNT": r"\brunt\b|registro nacional automotor|matr[ií]cula",
    "SOAT": r"\bsoat\b|seguro obligatorio",
    "revision_tecnico_mecanica": r"t[eé]cnico.?mec[aá]nica|revisi[oó]n.*mec[aá]nica",
    "senales_y_normas_de_circulacion": r"señal(?:es|izaci[oó]n)|normas? de circulaci[oó]n",
    "limites_de_velocidad": r"velocidad|kil[oó]metros por hora|km/h",
    "infracciones_y_comparendos": r"infracci[oó]n|comparendo",
    "sanciones_y_multas": r"multa|sanci[oó]n|salarios m[ií]nimos",
    "fotodeteccion": r"foto.?detecci[oó]n|sistema.*autom[aá]tico|c[aá]mara",
    "embriaguez_y_sustancias": r"embriaguez|alcoholemia|sustancias psicoactivas",
    "accidentes_de_transito": r"accidente|siniestro|choque",
    "transporte_publico": r"transporte p[uú]blico|pasajeros",
    "transporte_de_carga": r"transporte de carga|mercanc[ií]a",
    "derechos_del_conductor": r"derecho(?:s)? del conductor|garant[ií]a",
    "deberes_del_conductor": r"deber(?:es)? del conductor|obligaci[oó]n",
    "procedimiento_y_debido_proceso": r"debido proceso|procedimiento|notificaci[oó]n|audiencia",
}
ARTICLE = re.compile(r"(?im)^(art[ií]culo\s+(?:\d+[A-Za-z]?|[IVXLCM]+)[^\n]*)")


def metadata(filename: str, text: str) -> dict:
    name = Path(filename).stem.replace("_", " ")
    lower = name.lower()
    type_ = next((x for x in ("ley", "decreto", "resolución", "circular", "sentencia", "manual", "concepto") if x in lower), "desconocido")
    number = re.search(r"\b(?:ley|decreto|resoluci[oó]n|circular)\s*(?:n[°.º]?\s*)?(\d+)", name, re.I)
    return {"norma": name, "tipo": type_, "numero": number.group(1) if number else "desconocido",
            "anio": year_from_text(name, text[:4000]), "entidad_emisora": "desconocido", "vigencia": "desconocido"}


def split_articles(text: str) -> list[tuple[str, int]]:
    matches = list(ARTICLE.finditer(text))
    if not matches:
        return [(strip_page_markers(text), 0)]
    blocks = []
    if matches[0].start() > 0:
        blocks.append((strip_page_markers(text[:matches[0].start()]), 0))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        blocks.append((strip_page_markers(text[match.start():end]), match.start()))
    return [(block, offset) for block, offset in blocks if len(block.strip()) >= 80]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(); args.out.mkdir(parents=True, exist_ok=True)
    manifest = {x.get("archivo_limpio", x.get("archivo", "")): x for x in jsonl_read(args.input / "dedupe_manifest.jsonl")}
    records, continuous = [], []
    for source in tqdm(sorted(args.input.glob("*.txt")), desc="Organizando artículos", unit="doc"):
        raw = source.read_text(encoding="utf-8")
        meta = metadata(manifest.get(source.name, {}).get("fuente_pdf", source.name), raw)
        source_pdf = manifest.get(source.name, {}).get("fuente_pdf", source.name)
        for index, (block, offset) in enumerate(split_articles(raw), 1):
            article = ARTICLE.match(block)
            themes = [topic for topic, expression in TOPICS.items() if re.search(expression, block, re.I)] or ["otros"]
            records.append({"id": f"{safe_stem(source_pdf)}-{index:05d}", "texto": block, **meta,
                            "articulo": article.group(1) if article else "preámbulo/otro",
                            "temas": themes, "fuente_pdf": source_pdf, "pagina": page_for_offset(raw, offset)})
        continuous.append(strip_page_markers(raw))
    jsonl_write(args.out / "corpus.jsonl", records)
    (args.out / "corpus.txt").write_text("\n<|endoftext|>\n".join(continuous) + "\n", encoding="utf-8")
    jsonl_write(args.out / "metadata_review.jsonl", [{k: r[k] for k in ("norma", "tipo", "numero", "anio", "vigencia", "fuente_pdf")} for r in records if r["vigencia"] == "desconocido"])
    print(f"Bloques creados: {len(records)}")


if __name__ == "__main__":
    main()
