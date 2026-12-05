import sys,json,torch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1])); from src.config import GPTConfig; from src.model import GPT; from src.data.dataloaders import make_loader; from src.training.trainer import Trainer; from src.training.utils import device_info; from src.training.checkpointing import save,load
p=Path(__file__).parents[1]; c=json.loads((p/'configs/pretrain_13m.json').read_text()); c.update({'gradient_accumulation':1,'max_steps':10}); d,info=device_info(); print(info); m=GPT(GPTConfig.from_artifacts(p/'data/tokenizer/tokenizer_config.json')); c['vocab_size']=m.config.vocab_size; t=Trainer(m,c,d); loader=make_loader(p/'data/processed/train_sequences.h5',2,True,d); it=iter(loader); before=next(m.parameters()).detach().clone()
for _ in range(5): print(t.train_step([next(it)]))
assert not torch.equal(before,next(m.parameters()).detach()); save(p/'checkpoints/pretrain_13m/smoke',m,t.opt,t.step,c,{}); assert load(p/'checkpoints/pretrain_13m/smoke',m,t.opt,c)==5; print('SMOKE OK')
