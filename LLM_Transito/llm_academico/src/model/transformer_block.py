from torch import nn
from .attention import CausalSelfAttention
from .mlp import MLP
class Block(nn.Module):
 def __init__(self,c): super().__init__(); self.ln1=nn.LayerNorm(c.n_embed); self.attn=CausalSelfAttention(c); self.ln2=nn.LayerNorm(c.n_embed); self.mlp=MLP(c)
 def forward(self,x): x=x+self.attn(self.ln1(x)); return x+self.mlp(self.ln2(x))
