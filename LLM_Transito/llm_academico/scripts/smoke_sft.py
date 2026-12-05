from pathlib import Path
import sys,json,torch,h5py
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.config import GPTConfig
from src.model.transformer import GPT
from safetensors.torch import load_model
if __name__=='__main__':
 cfg=GPTConfig.from_artifacts(ROOT/'data/tokenizer/tokenizer_config.json');m=GPT(cfg);load_model(m,str(ROOT/'checkpoints/pretrain_13m/step_001000/model.safetensors'))
 with h5py.File(ROOT/'data/sft/processed/train_sft.h5','r') as f:x=torch.tensor(f['input_ids'][:2]);y=torch.tensor(f['target_ids'][:2]);print({'shape':list(x.shape),'supervised':int((y!=-100).sum()),'loss':float(m(x,y)[1])})
