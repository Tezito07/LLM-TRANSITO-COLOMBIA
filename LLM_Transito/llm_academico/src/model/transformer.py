import torch
from torch import nn
from .transformer_block import Block
class GPT(nn.Module):
 def __init__(self,c):
  super().__init__(); self.config=c; self.token_embedding=nn.Embedding(c.vocab_size,c.n_embed); self.position_embedding=nn.Embedding(c.context_length,c.n_embed); self.drop=nn.Dropout(c.dropout); self.blocks=nn.ModuleList([Block(c) for _ in range(c.n_layers)]); self.ln_f=nn.LayerNorm(c.n_embed); self.lm_head=nn.Linear(c.n_embed,c.vocab_size,bias=False); self.lm_head.weight=self.token_embedding.weight; self.apply(self._init)
 def _init(self,module):
  if isinstance(module,(nn.Linear,nn.Embedding)): nn.init.normal_(module.weight,mean=0.0,std=0.02)
 def forward(self,input_ids,target_ids=None):
  b,t=input_ids.shape
  if t>self.config.context_length: raise ValueError('Secuencia excede context_length')
  x=self.drop(self.token_embedding(input_ids)+self.position_embedding(torch.arange(t,device=input_ids.device)))
  for block in self.blocks: x=block(x)
  logits=self.lm_head(self.ln_f(x)); loss=None if target_ids is None else nn.functional.cross_entropy(logits.reshape(-1,logits.size(-1)),target_ids.reshape(-1)); return logits,loss
 @torch.no_grad()
 def generate(self,ids,max_new_tokens,temperature=1.0,top_k=None):
  self.eval()
  for _ in range(max_new_tokens):
   logits,_=self(ids[:,-self.config.context_length:]); logits=logits[:,-1]/max(temperature,1e-6)
   if top_k: logits[logits<torch.topk(logits,min(top_k,logits.size(-1))).values[:,-1:]]=float('-inf')
   ids=torch.cat((ids,torch.multinomial(logits.softmax(-1),1)),1)
  return ids
