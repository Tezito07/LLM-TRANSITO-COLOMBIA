import math
def perplexity(loss): return math.exp(loss) if loss<80 else float('inf')
