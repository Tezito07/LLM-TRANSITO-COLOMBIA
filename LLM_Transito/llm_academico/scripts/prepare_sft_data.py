from __future__ import annotations
import json
from pathlib import Path
import h5py,numpy as np
from tokenizers import Tokenizer
ROOT=Path(__file__).resolve().parents[1]
def read(path):return [json.loads(x) for x in path.read_text(encoding='utf8').splitlines() if x.strip()]
def encode(rows,tok,ctx,out):
 pad=tok.token_to_id('<|pad|>'); data=[]; skipped=[]
 for r in rows:
  m=r['messages'];
  if [x['role'] for x in m]!=['system','user','assistant']:raise ValueError(f"roles inválidos: {r['id']}")
  prefix=f"<|bos|>{m[0]['content']}\n<|user|>\n{m[1]['content']}\n<|assistant|>\n"; answer=m[2]['content']+'<|endoftext|>'
  a=tok.encode(prefix).ids;b=tok.encode(answer).ids
  if len(b)>=ctx:skipped.append(r['id']);continue
  ids=(a+b)[-(ctx):]; assistant_start=max(0,len(a)-max(0,len(a)+len(b)-ctx))
  x=ids+[pad]*(ctx-len(ids)); y=x[1:]+[pad]; target=np.full(ctx,-100,dtype=np.int64)
  for j in range(max(0,assistant_start-1),len(ids)-1):target[j]=y[j]
  data.append((x,target))
 arr=np.array(data,dtype=np.int64)
 out.parent.mkdir(parents=True,exist_ok=True)
 with h5py.File(out,'w') as f:
  f.create_dataset('input_ids',data=arr[:,0],compression='gzip');f.create_dataset('target_ids',data=arr[:,1],compression='gzip');f.attrs['context_length']=ctx;f.attrs['vocab_size']=tok.get_vocab_size();f.attrs['num_sequences']=len(arr);f.attrs['assistant_only_loss']=True
 return skipped,len(arr)
def main():
 tok=Tokenizer.from_file(str(ROOT/'data/tokenizer/tokenizer.json'));ctx=256;p=ROOT/'data/sft';out=ROOT/'data/sft/processed'
 sets={'train':read(p/'train_transito_colombia_320.jsonl')+read(p/'train_centralidad_60.jsonl'),'valid':read(p/'valid_transito_colombia_40.jsonl')+read(p/'valid_centralidad_20.jsonl'),'test':read(p/'test_transito_colombia_40.jsonl')}
 report={k:encode(v,tok,ctx,out/f'{k}_sft.h5') for k,v in sets.items()};print(report)
if __name__=='__main__':main()
