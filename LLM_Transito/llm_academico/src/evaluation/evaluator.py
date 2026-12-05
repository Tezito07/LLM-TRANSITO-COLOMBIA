import time,torch
from .metrics import perplexity
@torch.no_grad()
def evaluate(model,loader,device,max_batches=None):
 model.eval(); losses=[]; tokens=sequences=0; start=time.time()
 for i,(x,y) in enumerate(loader):
  if max_batches and i>=max_batches: break
  logits,loss=model(x.to(device),y.to(device));
  if not torch.isfinite(loss) or not torch.isfinite(logits).all(): raise FloatingPointError('logits o pérdida no finitos')
  losses.append(loss.item()); tokens+=x.numel(); sequences+=x.size(0)
 loss=sum(losses)/len(losses); elapsed=time.time()-start; return {'loss':loss,'perplexity':perplexity(loss),'sequences':sequences,'tokens':tokens,'seconds':elapsed,'tokens_per_second':tokens/elapsed}
