"""Qwen3-Reranker-0.6B by its model card's recipe: how much more the model wants to say "yes" than "no" when asked whether the passage meets the claim.
The score is the difference of the two logits; the card's score, a chance between 0 and 1, is its sigmoid (the same order, but it runs into 1.0)."""
import torch, ragw as W
class Reranker:
    def __init__(self, device='cuda', dtype=torch.bfloat16):
        from transformers import AutoModelForCausalLM, AutoTokenizer
        p = W.snapshot(**W.RERANKERS['qwen3-rr']); self.tok = AutoTokenizer.from_pretrained(p); self.tok.padding_side = 'left'; self.m = AutoModelForCausalLM.from_pretrained(p, dtype=dtype).to(device).eval(); self.device = device; e = lambda t: self.tok.encode(t, add_special_tokens=False)
        self.pre = e('<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the Instruct provided. Note that the answer can only be "yes" or "no".<|im_end|>\n<|im_start|>user\n'); self.suf = e('<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
        self.yes, self.no = (self.tok.convert_tokens_to_ids(w) for w in ('yes', 'no'))
    def score(self, pairs, set='scifact', log=False):
        """pairs: [(claim, passage)]. Batches of like lengths, at most 40,000 tokens or 64 pairs each."""
        x = [self.pre + self.tok.encode(f'<Instruct>: {W.TASK[set]}\n<Query>: {q}\n<Document>: {d}', add_special_tokens=False) + self.suf for q, d in pairs]; out = [0.0] * len(x); order = sorted(range(len(x)), key=lambda i: len(x[i])); i = 0
        while i < len(order):
            n = max(1, min(64, 40000 // len(x[order[min(i + 63, len(order) - 1)]]))); b = order[i:i + n]; i += n; e = self.tok.pad({'input_ids': [x[j] for j in b]}, return_tensors='pt').to(self.device)
            with torch.inference_mode(): z = self.m(**e, logits_to_keep=1).logits[:, -1].float()
            for j, v in zip(b, (z[:, self.yes] - z[:, self.no]).tolist()): out[j] = v
            if log and i % 6400 < n: print('scored', i, 'of', len(x), flush=True)
        return out
