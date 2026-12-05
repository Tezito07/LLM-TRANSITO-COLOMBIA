import sys, h5py, torch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1])); from src.config import GPTConfig; from src.model import GPT
p=Path(__file__).parents[1]
with h5py.File(p/'data/processed/train_sequences.h5','r') as f: x=torch.tensor(f['input_ids'][:2],dtype=torch.long); y=torch.tensor(f['target_ids'][:2],dtype=torch.long); ctx=int(f.attrs['context_length'])
m=GPT(GPTConfig.from_artifacts(p/'data/tokenizer/tokenizer_config.json',ctx)); logits,loss=m(x,y); assert logits.shape==(2,ctx,m.config.vocab_size) and loss is not None; print('OK',logits.shape,float(loss))
