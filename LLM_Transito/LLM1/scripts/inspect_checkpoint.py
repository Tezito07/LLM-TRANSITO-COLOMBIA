import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--checkpoint',type=Path,required=True);a=p.parse_args(); meta=a.checkpoint/'meta.json'
if not meta.exists(): raise FileNotFoundError(f'Checkpoint incompatible o incompleto: {a.checkpoint}')
print(json.dumps(json.loads(meta.read_text(encoding='utf8')),indent=2));print('ADVERTENCIA: .pt solo debe cargarse desde fuentes locales confiables.')
