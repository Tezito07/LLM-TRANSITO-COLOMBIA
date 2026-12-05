import torch
from src.config import GPTConfig
from src.model import GPT
def test_forward():
 m=GPT(GPTConfig(32,8,8,2,1,0)); z,l=m(torch.ones(2,8,dtype=torch.long),torch.ones(2,8,dtype=torch.long)); assert z.shape==(2,8,32) and l is not None
