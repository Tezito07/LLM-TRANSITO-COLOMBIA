# Pipeline del corpus jurídico colombiano de tránsito

Los PDFs de `data/raw/` son enlaces duros a los originales ubicados en el directorio padre: no deben editarse ni borrarse desde este proyecto.

## Requisito OCR

El OCR necesita Tesseract con el paquete de idioma español (`spa`). Verifique antes de extraer:

```powershell
tesseract --list-langs
```

La lista debe incluir `spa`. Si no está disponible, `extract_text.py` conserva la extracción nativa y registra los errores de OCR por página en `data/extracted/manifest.jsonl`.

## Ejecución

```powershell
..\.venv\Scripts\Activate.ps1
python .\scripts\extract_text.py --input .\data\raw --out .\data\extracted
python .\scripts\clean_text.py --input .\data\extracted --out .\data\cleaned --discarded .\data\discarded
python .\scripts\dedupe.py --input .\data\cleaned --out .\data\deduped --threshold 0.90
python .\scripts\organize.py --input .\data\deduped --out .\data\clean
python .\scripts\split_data.py --input .\data\clean\corpus.jsonl --out .\data --seed 42
python .\scripts\generate_report.py --input . --out .\reports\data_report.md
```
