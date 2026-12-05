import json, torch
from pathlib import Path
from safetensors.torch import save_model,load_model
def save(path,model,opt,step,config,metrics):
 path=Path(path); path.mkdir(parents=True,exist_ok=True); save_model(model,str(path/'model.safetensors')); (path/'meta.json').write_text(json.dumps({'step':step,'config':config,'metrics':metrics},indent=2),encoding='utf8'); torch.save({'optimizer':opt.state_dict(),'step':step},path/'local_state.pt')
def load(path,model,opt,config):
 path=Path(path); meta=json.loads((path/'meta.json').read_text());
 if meta['config'].get('vocab_size')!=config.get('vocab_size'): raise ValueError('Checkpoint incompatible: vocab_size')
 load_model(model,str(path/'model.safetensors')); state=torch.load(path/'local_state.pt',weights_only=False); opt.load_state_dict(state['optimizer']); return state['step']
