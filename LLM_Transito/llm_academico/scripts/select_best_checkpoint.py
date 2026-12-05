import argparse,csv
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--logs',type=Path,required=True);p.add_argument('--checkpoints',type=Path,required=True);a=p.parse_args()
if not a.logs.exists(): raise FileNotFoundError('Falta metrics.csv: ejecute Fase 5 completa')
rows=[r for r in csv.DictReader(a.logs.open(encoding='utf8')) if r.get('valid_loss')]
if not rows: raise RuntimeError('No hay valid_loss; no se puede seleccionar checkpoint sin validación')
best=min(rows,key=lambda r:float(r['valid_loss'])); step=int(best['global_step']); path=a.checkpoints/f'step_{step:06d}'
if not path.exists(): raise FileNotFoundError(f'No existe checkpoint para paso validado: {path}')
(Path('reports')/'best_checkpoint_selection.md').write_text(f'# Selección\n\nSeleccionado `{path}` por menor valid_loss: {best["valid_loss"]}. Test no fue usado.\n',encoding='utf8'); print(path)
