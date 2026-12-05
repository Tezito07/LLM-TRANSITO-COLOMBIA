import math, torch
from torch import nn
class CausalSelfAttention(nn.Module):
 def __init__(self,c):
  super().__init__(); assert c.n_embed%c.n_heads==0; self.h=c.n_heads; self.d=c.n_embed//c.n_heads
  self.qkv=nn.Linear(c.n_embed,3*c.n_embed,bias=False); self.proj=nn.Linear(c.n_embed,c.n_embed,bias=False); self.drop=nn.Dropout(c.dropout)
  self.register_buffer('mask',torch.tril(torch.ones(c.context_length,c.context_length,dtype=torch.bool)),persistent=False)
 def forward(self,x):
  b,t,e=x.shape; q,k,v=self.qkv(x).chunk(3,-1); q,k,v=[z.view(b,t,self.h,self.d).transpose(1,2) for z in (q,k,v)]
  a=(q@k.transpose(-2,-1))/math.sqrt(self.d); a=a.masked_fill(~self.mask[:t,:t],float('-inf')); a=self.drop(a.softmax(-1)); return self.proj((a@v).transpose(1,2).contiguous().view(b,t,e))
