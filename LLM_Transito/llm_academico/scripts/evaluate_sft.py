from pathlib import Path
import sys,json,torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.config import GPTConfig
from src.model.transformer import GPT
from src.sft.dataset import SFTDataset
from src.sft.checkpointing import load
if __name__=='__main__':
 cfg=GPTConfig.from_artifacts(ROOT/'data/tokenizer/tokenizer_config.json');d='cuda' if torch.cuda.is_available() else 'cpu';m=GPT(cfg).to(d);load(ROOT/'checkpoints/sft_13m/best',m);ds=SFTDataset(ROOT/'data/sft/processed/test_sft.h5');vals=[]
 with torch.no_grad():
  for x,y in ds:vals.append(float(m(x.unsqueeze(0).to(d),y.unsqueeze(0).to(d))[1]))
 r={'test_examples':len(ds),'test_loss':sum(vals)/len(vals),'note':'Evaluación de pérdida sobre respuestas de assistant; no constituye validación jurídica.'};(ROOT/'reports/sft_evaluation_report.md').write_text('# Evaluación SFT\n\n```json\n'+json.dumps(r,indent=2)+'\n```',encoding='utf8');print(r)
