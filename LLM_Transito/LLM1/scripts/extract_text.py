"""Extrae PDFs por página; aplica OCR spa únicamente cuando no hay texto útil."""
from __future__ import annotations

import argparse
from pathlib import Path

import pymupdf as fitz
from tqdm import tqdm

from common import jsonl_write, safe_stem, setup_logging


_easyocr_reader = None


def ocr_page(page: fitz.Page, lang: str, backend: str) -> tuple[str, str]:
    """OCR español con Tesseract; EasyOCR es respaldo si el binario no existe."""
    import pytesseract
    from PIL import Image

    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY)
    image = Image.frombytes("L", [pix.width, pix.height], pix.samples)
    if backend in {"auto", "tesseract"}:
        try:
            return pytesseract.image_to_string(image, lang=lang), "tesseract"
        except Exception:
            if backend == "tesseract":
                raise
    # El servidor del instalador de Tesseract puede bloquearse; este respaldo local
    # mantiene OCR en español y deja trazabilidad del backend usado en el manifiesto.
    global _easyocr_reader
    if _easyocr_reader is None:
        import easyocr
        import torch
        _easyocr_reader = easyocr.Reader(["es"], gpu=torch.cuda.is_available(), verbose=False)
    import numpy as np
    return "\n".join(_easyocr_reader.readtext(np.array(image), detail=0, paragraph=True)), "easyocr"


def extract_pdf(path: Path, out_dir: Path, min_chars: int, ocr_lang: str, use_ocr: bool, ocr_backend: str) -> dict:
    logger = setup_logging(__name__)
    document = fitz.open(path)
    parts: list[str] = []
    text_pages = ocr_pages = 0; ocr_backends: set[str] = set()
    errors: list[str] = []
    for number, page in enumerate(document, start=1):
        text = page.get_text("text").strip()
        method = "texto"
        if len("".join(text.split())) < min_chars and use_ocr:
            try:
                text, backend = ocr_page(page, ocr_lang, ocr_backend)
                text = text.strip(); ocr_backends.add(backend)
                method = "OCR"
            except Exception as exc:  # No se detiene por una página con OCR fallido.
                errors.append(f"página {number}: OCR no disponible/falló ({exc})")
        if method == "OCR":
            ocr_pages += 1
        else:
            text_pages += 1
        parts.append(f"[[PAGE: {number}]]\n{text}")
    document.close()
    output = out_dir / f"{safe_stem(path.name)}.txt"
    output.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    if ocr_pages and text_pages:
        method = "mixto"
    elif ocr_pages:
        method = "OCR"
    else:
        method = "texto"
    return {"archivo": path.name, "salida": output.name, "paginas": text_pages + ocr_pages,
            "paginas_texto": text_pages, "paginas_ocr": ocr_pages, "backend_ocr": sorted(ocr_backends), "metodo": method,
            "caracteres": sum(len(item) for item in parts), "errores": errors}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True, help="Directorio de PDFs sin modificar")
    parser.add_argument("--out", type=Path, required=True, help="Directorio de TXT extraídos")
    parser.add_argument("--ocr-lang", default="spa")
    parser.add_argument("--ocr-backend", choices=("auto", "tesseract", "easyocr"), default="auto")
    parser.add_argument("--min-chars", type=int, default=30)
    parser.add_argument("--no-ocr", action="store_true", help="Útil para una extracción rápida de diagnóstico")
    args = parser.parse_args()
    logger = setup_logging(__name__)
    args.out.mkdir(parents=True, exist_ok=True)
    manifest, failures = [], []
    for pdf in tqdm(sorted(args.input.glob("*.pdf")), desc="Extrayendo PDFs", unit="pdf"):
        try:
            manifest.append(extract_pdf(pdf, args.out, args.min_chars, args.ocr_lang, not args.no_ocr, args.ocr_backend))
        except Exception as exc:
            logger.exception("No se pudo extraer %s", pdf.name)
            failures.append({"archivo": pdf.name, "error": f"{type(exc).__name__}: {exc}"})
    jsonl_write(args.out / "manifest.jsonl", manifest)
    jsonl_write(args.out / "failed.jsonl", failures)
    logger.info("Extracción terminada: %s correctos, %s fallidos", len(manifest), len(failures))


if __name__ == "__main__":
    main()
