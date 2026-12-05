from pathlib import Path
import sys,torch
from tokenizers import Tokenizer
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.config import GPTConfig
from src.model.transformer import GPT
from src.sft.checkpointing import load
from src.sft.safety import guard
if __name__=='__main__':
 q=input('Consulta: ');blocked=guard(q)
 if blocked:print(blocked);raise SystemExit
 t=Tokenizer.from_file(str(ROOT/'data/tokenizer/tokenizer.json'));c=GPTConfig.from_artifacts(ROOT/'data/tokenizer/tokenizer_config.json');m=GPT(c).to('cuda' if torch.cuda.is_available() else 'cpu');load(ROOT/'checkpoints/sft_13m/best',m);ids=torch.tensor([t.encode('<|bos|><|user|>\n'+q+'\n<|assistant|>\n').ids]).to(next(m.parameters()).device);print(t.decode(m.generate(ids,100,top_k=40)[0].tolist()))
