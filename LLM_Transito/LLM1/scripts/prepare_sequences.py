"""Escribe pares autoregresivos comprimidos; el corpus actual cabe en RAM, pero HDF5 se escribe por bloques."""
import argparse
from pathlib import Path
import h5py, numpy as np
from tokenizers import Tokenizer
def main():
 p=argparse.ArgumentParser(); p.add_argument('--split',choices=['train','valid','test'],required=True); p.add_argument('--data-root',type=Path,default=Path('data')); p.add_argument('--context-length',type=int,default=256); p.add_argument('--stride',type=int,default=256); p.add_argument('--sample',action='store_true'); a=p.parse_args()
 tok=Tokenizer.from_file(str(a.data_root/'tokenizer'/'tokenizer.json')); text=(a.data_root/a.split/'corpus.txt').read_text(encoding='utf-8'); text=text[:100000] if a.sample else text; ids=tok.encode(text).ids
 starts=range(0,max(0,len(ids)-a.context_length),a.stride); rows=[ids[i:i+a.context_length+1] for i in starts if len(ids[i:i+a.context_length+1])==a.context_length+1]; arr=np.asarray(rows,dtype=np.uint16 if tok.get_vocab_size()<65536 else np.uint32)
 out=a.data_root/'processed'; out.mkdir(exist_ok=True); path=out/f'{a.split}_sequences.h5'
 with h5py.File(path,'w') as h:
  h.create_dataset('input_ids',data=arr[:,:-1],compression='gzip'); h.create_dataset('target_ids',data=arr[:,1:],compression='gzip'); h.attrs.update(context_length=a.context_length,stride=a.stride,vocab_size=tok.get_vocab_size(),split=a.split,num_sequences=len(arr))
 print(path,arr.shape, tok.decode(arr[0,:-1].tolist(),skip_special_tokens=False)[:300] if len(arr) else '')
if __name__=='__main__': main()
