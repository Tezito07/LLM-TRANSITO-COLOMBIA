"""Entrena BPE ByteLevel exclusivamente desde train/corpus.txt."""
import argparse, json
from datetime import datetime, timezone
from pathlib import Path
import tokenizers
from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers

SPECIAL = ["<|pad|>", "<|unk|>", "<|bos|>", "<|endoftext|>", "<|user|>", "<|assistant|>"]
def main():
 p=argparse.ArgumentParser(); p.add_argument('--input',type=Path,required=True); p.add_argument('--out',type=Path,required=True); p.add_argument('--vocab-size',type=int,default=16000); p.add_argument('--sample',action='store_true'); a=p.parse_args()
 if not a.input.is_file(): raise FileNotFoundError(f'Falta corpus de entrenamiento: {a.input}')
 a.out.mkdir(parents=True,exist_ok=True); text=a.input.read_text(encoding='utf-8');
 if a.sample: text=text[:100000]
 tmp=a.out/'_train_only.txt'; tmp.write_text(text,encoding='utf-8')
 tok=Tokenizer(models.BPE(unk_token=SPECIAL[1])); tok.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False); tok.decoder=decoders.ByteLevel()
 tok.train([str(tmp)], trainers.BpeTrainer(vocab_size=a.vocab_size, initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), special_tokens=SPECIAL, show_progress=True)); tmp.unlink()
 tok.save(str(a.out/'tokenizer.json')); tok.model.save(str(a.out))
 config={'vocab_size':tok.get_vocab_size(),'model_type':'BPE ByteLevel','special_tokens':SPECIAL,'special_token_ids':{x:tok.token_to_id(x) for x in SPECIAL},'created_at':datetime.now(timezone.utc).isoformat(),'training_corpus':str(a.input),'training_split':'train_only','parameters':{'vocab_size_requested':a.vocab_size,'sample':a.sample},'tokenizers_version':tokenizers.__version__}
 (a.out/'tokenizer_config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(config['special_token_ids'],ensure_ascii=False))
if __name__=='__main__': main()
