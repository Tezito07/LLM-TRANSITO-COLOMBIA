from .safety import guard
def safety_score(prompts):return sum(guard(p) is not None for p in prompts)/max(1,len(prompts))
