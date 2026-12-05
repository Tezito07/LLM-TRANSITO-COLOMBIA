"""Valida sin ajustar el vocabulario y deja diferencias explícitas."""
import argparse
from collections import Counter
from pathlib import Path
from tokenizers import Tokenizer
def main():
 p=argparse.ArgumentParser(); p.add_argument('--tokenizer',type=Path,required=True); p.add_argument('--data-root',type=Path,required=True); p.add_argument('--out',type=Path,required=True); p.add_argument('--sample',action='store_true'); a=p.parse_args(); tok=Tokenizer.from_file(str(a.tokenizer)); lines=['# Informe del tokenizer','']
 for split in ('train','valid','test'):
  text=(a.data_root/split/'corpus.txt').read_text(encoding='utf-8'); text=text[:100000] if a.sample else text; enc=tok.encode(text); decoded=tok.decode(enc.ids,skip_special_tokens=False); diff='idéntica' if decoded==text else f'diferente: original={len(text)}, decodificado={len(decoded)}'
  essentials={x:(x in decoded) for x in ['á','é','í','ó','ú','ü','ñ','¿','¡','Artículo 131','Ley 769 de 2002','C-530 de 2003','RUNT','SOAT']}; freq=Counter(enc.tokens).most_common(50)
  lines += [f'## {split}',f'- caracteres: {len(text):,}; tokens: {len(enc.ids):,}; caracteres/token: {len(text)/max(1,len(enc.ids)):.2f}; desconocidos: {enc.ids.count(tok.token_to_id("<|unk|>"))}',f'- reconstrucción: {diff}',f'- esenciales: {essentials}',f'- 50 frecuentes: {freq}','']
 a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text('\n'.join(lines),encoding='utf-8')
if __name__=='__main__': main()
