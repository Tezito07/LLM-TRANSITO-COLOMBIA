from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 import matplotlib.pyplot as plt
 rows=json.loads((ROOT/'logs/sft_13m/metrics.json').read_text());best=min(rows,key=lambda x:x['valid_loss']);text=f"# Informe de entrenamiento SFT propio\n\n- Modelo: Transformer decoder-only propio de aproximadamente 13M parámetros.\n- Checkpoint base: `pretrain_13m/step_001000`.\n- Datos: 380 train y 60 valid; test separado de 40 ejemplos.\n- Épocas: {len(rows)}; pasos finales: {rows[-1]['global_step']}.\n- Mejor valid_loss: {best['valid_loss']:.6f}, época {best['epoch']}.\n- Limitación: por tamaño y datos limitados, las respuestas generadas pueden ser repetitivas, incompletas o jurídicamente erróneas; no es asesoría legal.\n";(ROOT/'reports/sft_training_report.md').write_text(text,encoding='utf8');print(text)
 plt.figure(figsize=(7,4));plt.plot([x['epoch'] for x in rows],[x['train_loss'] for x in rows],label='train loss');plt.plot([x['epoch'] for x in rows],[x['valid_loss'] for x in rows],label='valid loss');plt.xlabel('Época');plt.ylabel('Pérdida');plt.legend();plt.tight_layout();plt.savefig(ROOT/'reports/sft_training_curves.png',dpi=150)
