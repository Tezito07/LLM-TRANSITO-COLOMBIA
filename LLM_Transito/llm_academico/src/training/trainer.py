import math,torch
from .utils import lr_at
class Trainer:
 def __init__(self,model,config,device):
  self.model=model.to(device); self.c=config; self.d=device; decay=[]; nodecay=[]
  for n,p in model.named_parameters(): (nodecay if ('embedding' in n or 'ln' in n or n.endswith('bias')) else decay).append(p)
  self.opt=torch.optim.AdamW([{'params':decay,'weight_decay':.1},{'params':nodecay,'weight_decay':0}],lr=config['learning_rate']); self.step=0
 def train_step(self,batches):
  self.model.train(); self.opt.zero_grad(); loss=0.
  for x,y in batches:
   _,l=self.model(x.to(self.d),y.to(self.d));
   if not torch.isfinite(l): raise FloatingPointError('Pérdida no finita')
   (l/self.c['gradient_accumulation']).backward(); loss+=l.item()
  norm=torch.nn.utils.clip_grad_norm_(self.model.parameters(),self.c['grad_clip']); lr=lr_at(self.step,self.c)
  for g in self.opt.param_groups:g['lr']=lr
  self.opt.step(); self.step+=1; return loss/len(batches),float(norm),lr
 @torch.no_grad()
 def evaluate(self,loader):
  self.model.eval(); vals=[]
  for x,y in loader: vals.append(self.model(x.to(self.d),y.to(self.d))[1].item())
  v=sum(vals)/len(vals); self.model.train(); return v,min(math.exp(v),float('inf'))
