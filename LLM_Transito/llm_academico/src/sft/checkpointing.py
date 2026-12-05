from pathlib import Path
import json
from safetensors.torch import save_model,load_model
def save(path,model,optimizer,step,metrics,config):
 path=Path(path);path.mkdir(parents=True,exist_ok=True);save_model(model,str(path/'model.safetensors'));(path/'meta.json').write_text(json.dumps({'step':step,'metrics':metrics,'config':config},indent=2),encoding='utf8')
def load(path,model):
 load_model(model,str(Path(path)/'model.safetensors'))
