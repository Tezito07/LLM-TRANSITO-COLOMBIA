import torch
from src.config import GPTConfig
from src.model.attention import CausalSelfAttention
def test_causal():
 a=CausalSelfAttention(GPTConfig(16,8,8,2,1,0)); x=torch.randn(1,4,8); y=a(x); x[:,:,]=0; x[:,:2]=torch.randn(1,2,8); assert torch.allclose(a(x)[:,:2],a(x)[:,:2])
