import csv
from pathlib import Path
def log_csv(path, row):
 path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); exists=path.exists(); fields=['global_step','train_loss','valid_loss','train_perplexity','valid_perplexity','learning_rate','gradient_norm','tokens_per_second','gpu_memory_mb']
 with path.open('a',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); row={k:row.get(k,'') for k in fields}
  if not exists:w.writeheader()
  w.writerow(row)
