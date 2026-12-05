from __future__ import annotations
import json,sys,time,math
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from safetensors.torch import load_model
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.config import GPTConfig
from src.model.transformer import GPT
from src.sft.dataset import SFTDataset
from src.sft.checkpointing import save
def evaluate(m,l,d):
 m.eval();v=[]
 with torch.no_grad():
  for x,y in l:v.append(float(m(x.to(d),y.to(d))[1]))
 return sum(v)/len(v)
def main():
 c=json.loads((ROOT/'configs/sft_13m.json').read_text());torch.manual_seed(c['seed']);d=torch.device('cuda' if c['device']=='auto' and torch.cuda.is_available() else 'cpu');cfg=GPTConfig.from_artifacts(ROOT/'data/tokenizer/tokenizer_config.json');m=GPT(cfg).to(d);load_model(m,str(ROOT/'checkpoints/pretrain_13m/step_001000/model.safetensors'))
 tr=DataLoader(SFTDataset(ROOT/'data/sft/processed/train_sft.h5'),batch_size=c['batch_size'],shuffle=True);va=DataLoader(SFTDataset(ROOT/'data/sft/processed/valid_sft.h5'),batch_size=c['batch_size']);o=torch.optim.AdamW(m.parameters(),lr=c['learning_rate'],weight_decay=c['weight_decay']);best=float('inf');rows=[];step=0
 for epoch in range(c['max_epochs']):
  m.train();losses=[]
  for x,y in tr:
   x,y=x.to(d),y.to(d);_,loss=m(x,y);(loss/c['gradient_accumulation_steps']).backward();
   if (step+1)%c['gradient_accumulation_steps']==0: torch.nn.utils.clip_grad_norm_(m.parameters(),c['grad_clip']);o.step();o.zero_grad()
   step+=1;losses.append(float(loss.detach()))
  vl=evaluate(m,va,d);tl=sum(losses)/len(losses);row={'epoch':epoch+1,'global_step':step,'train_loss':tl,'valid_loss':vl,'train_perplexity':math.exp(min(tl,20)),'valid_perplexity':math.exp(min(vl,20)),'learning_rate':o.param_groups[0]['lr']};rows.append(row)
  save(ROOT/'checkpoints/sft_13m'/f'epoch_{epoch+1:02d}',m,o,step,row,{'vocab_size':cfg.vocab_size,'context_length':cfg.context_length})
  if vl<best:best=vl;save(ROOT/'checkpoints/sft_13m/best',m,o,step,row,{'vocab_size':cfg.vocab_size,'context_length':cfg.context_length})
 (ROOT/'logs/sft_13m').mkdir(parents=True,exist_ok=True);(ROOT/'logs/sft_13m/metrics.json').write_text(json.dumps(rows,indent=2),encoding='utf8');print(rows[-1])
if __name__=='__main__':main()
