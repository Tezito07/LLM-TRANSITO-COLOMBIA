import torch
def generate(model,tokenizer,prompt,max_new_tokens,temperature=.8,top_k=50,seed=42):
 if temperature<=0: raise ValueError('temperature debe ser > 0')
 torch.manual_seed(seed); ids=tokenizer.encode(prompt).ids[-model.config.context_length:]; out=model.generate(torch.tensor([ids],device=next(model.parameters()).device),max_new_tokens,temperature,top_k); return tokenizer.decode(out[0].tolist(),skip_special_tokens=False)
