"""Audita los HDF5 contra el tokenizer."""
import argparse
from pathlib import Path
import h5py, numpy as np
from tokenizers import Tokenizer
def main():
 p=argparse.ArgumentParser(); p.add_argument('--data-root',type=Path,default=Path('data')); p.add_argument('--tokenizer',type=Path,required=True); p.add_argument('--out',type=Path,required=True); a=p.parse_args(); tok=Tokenizer.from_file(str(a.tokenizer)); lines=['# Informe de secuencias','']
 for split in ('train','valid','test'):
  with h5py.File(a.data_root/'processed'/f'{split}_sequences.h5','r') as h:
   x,y=h['input_ids'][:],h['target_ids'][:]; ok=x.shape==y.shape and (x>=0).all() and (x<tok.get_vocab_size()).all() and np.array_equal(x[:,1:],y[:,:-1]); lines += [f'## {split}',f'- forma: {x.shape}; dtype: {x.dtype}; rango: {x.min() if x.size else 0}..{x.max() if x.size else 0}; válido: {ok}',f'- ejemplo: {tok.decode(x[0].tolist(),skip_special_tokens=False)[:300] if len(x) else "sin secuencias"}','']
 a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text('\n'.join(lines),encoding='utf-8')
if __name__=='__main__': main()
