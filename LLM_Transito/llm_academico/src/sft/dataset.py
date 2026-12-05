from __future__ import annotations
from pathlib import Path
import h5py, torch
from torch.utils.data import Dataset
class SFTDataset(Dataset):
 def __init__(self,path:Path): self.path=Path(path); self.f=None; self.n=self._n()
 def _n(self):
  with h5py.File(self.path,'r') as f:return len(f['input_ids'])
 def __len__(self):return self.n
 def __getitem__(self,i):
  if self.f is None:self.f=h5py.File(self.path,'r')
  return torch.tensor(self.f['input_ids'][i]),torch.tensor(self.f['target_ids'][i])
