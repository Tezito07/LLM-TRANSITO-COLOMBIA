from __future__ import annotations
import math,time,torch
def run_epoch(model,loader,opt,device,amp,accum=1,clip=1.0,train=True):
 model.train(train); total=n=0; start=time.time(); opt.zero_grad(set_to_none=True)
 for i,(x,y) in enumerate(loader):
  x,y=x.to(device),y.to(device)
  with torch.autocast(device_type='cuda',enabled=amp): _,loss=model(x,y); loss=loss/accum
  if train: loss.backward();
  if train and (i+1)%accum==0: torch.nn.utils.clip_grad_norm_(model.parameters(),clip);opt.step();opt.zero_grad(set_to_none=True)
  total+=loss.item()*accum;n+=1
 return total/max(n,1),time.time()-start
