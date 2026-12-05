from torch import nn
class MLP(nn.Module):
 def __init__(self,c): super().__init__(); self.net=nn.Sequential(nn.Linear(c.n_embed,4*c.n_embed,bias=False),nn.GELU(),nn.Linear(4*c.n_embed,c.n_embed,bias=False),nn.Dropout(c.dropout))
 def forward(self,x): return self.net(x)
