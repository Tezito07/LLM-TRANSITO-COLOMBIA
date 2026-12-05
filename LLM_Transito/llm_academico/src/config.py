from dataclasses import dataclass
import json
from pathlib import Path
@dataclass
class GPTConfig:
    vocab_size:int; context_length:int=256; n_embed:int=256; n_heads:int=8; n_layers:int=12; dropout:float=.1
    @classmethod
    def from_artifacts(cls, tokenizer:Path, h5_context:int=256):
        return cls(vocab_size=json.loads(tokenizer.read_text(encoding='utf-8'))['vocab_size'],context_length=h5_context)
