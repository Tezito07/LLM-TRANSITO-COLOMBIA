import argparse,json,sys,time,math,torch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1])); from src.config import GPTConfig; from src.model import GPT; from src.data.dataloaders import make_loader; from src.training.trainer import Trainer; from src.training.utils import device_info; from src.training.checkpointing import save,load; from src.training.metrics import log_csv
def main():
 p=Path(__file__).parents[1]; a=argparse.ArgumentParser(); a.add_argument('--config',type=Path,required=True); a.add_argument('--resume'); a.add_argument('--max_steps',type=int); a.add_argument('--eval_every_steps',type=int); a.add_argument('--save_every_steps',type=int); z=a.parse_args(); c=json.loads(z.config.read_text()); c['max_steps']=z.max_steps or c['max_steps']; c['eval_every']=z.eval_every_steps or c['eval_every']; c['save_every']=z.save_every_steps or c['save_every']; d,info=device_info(); print(info); m=GPT(GPTConfig.from_artifacts(p/'data/tokenizer/tokenizer_config.json')); c['vocab_size']=m.config.vocab_size; t=Trainer(m,c,d)
 if z.resume: t.step=load(p/'checkpoints/pretrain_13m/latest' if z.resume=='latest' else z.resume,m,t.opt,c)
 tr=make_loader(p/'data/processed/train_sequences.h5',c['batch_size'],True,d); va=make_loader(p/'data/processed/valid_sequences.h5',c['batch_size'],False,d); it=iter(tr); start=time.time(); best=float('inf')
 while t.step<c['max_steps']:
  batches=[]
  for _ in range(c['gradient_accumulation']):
   try:batches.append(next(it))
   except StopIteration: it=iter(tr); batches.append(next(it))
  loss,norm,lr=t.train_step(batches); row={'global_step':t.step,'train_loss':loss,'learning_rate':lr,'gradient_norm':norm,'tokens_per_second':c['batch_size']*256*c['gradient_accumulation']/(time.time()-start)}; start=time.time()
  row['train_perplexity']=min(math.exp(loss),float('inf')); row['gpu_memory_mb']=torch.cuda.max_memory_allocated()//2**20 if d.type=='cuda' else 0
  if t.step%c['eval_every']==0:
   vl,ppl=t.evaluate(va); row.update(valid_loss=vl,valid_perplexity=ppl); best=min(best,vl); save(p/'checkpoints/pretrain_13m/latest',m,t.opt,t.step,c,row)
  log_csv(p/'logs/pretrain_13m/metrics.csv',row)
  if t.step%c['save_every']==0: save(p/f'checkpoints/pretrain_13m/step_{t.step:06d}',m,t.opt,t.step,c,row)
 (p/'reports/pretraining_report.md').write_text(f'# Piloto/preentrenamiento\n\nPasos: {t.step}; mejor valid loss: {best}.\n',encoding='utf8'); print('Terminado; mejor valid_loss=',best)
if __name__=='__main__':main()
