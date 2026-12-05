import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1])); from src.config import GPTConfig; from src.model import GPT
p=Path(__file__).parents[1]; c=GPTConfig.from_artifacts(p/'data/tokenizer/tokenizer_config.json'); m=GPT(c); n=sum(x.numel() for x in m.parameters()); print(f'Parámetros: {n:,} ({n/1e6:.3f} M)'); (p/'reports/model_architecture.md').write_text(f'# Arquitectura\n\nParámetros entrenables: **{n:,}** ({n/1e6:.3f} M).\n\nConfig: `{c}`.\nPesos de embedding y salida compartidos.\n',encoding='utf-8')
