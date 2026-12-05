import torch
def device_info():
 d=torch.device('cuda' if torch.cuda.is_available() else 'cpu'); return d,{'device':str(d),'cuda':torch.cuda.is_available(),'torch':torch.__version__,'gpu':torch.cuda.get_device_name(0) if d.type=='cuda' else None,'vram_mb':torch.cuda.get_device_properties(0).total_memory//2**20 if d.type=='cuda' else None}
def lr_at(step,c):
 import math
 if step<c['warmup_steps']: return c['learning_rate']*(step+1)/c['warmup_steps']
 r=min(1,(step-c['warmup_steps'])/max(1,c['max_steps']-c['warmup_steps'])); return c['min_learning_rate']+.5*(c['learning_rate']-c['min_learning_rate'])*(1+math.cos(math.pi*r))
