"""The model call of lesson 13's runs: the world's wren (Qwen2.5-7B-Instruct, bfloat16, greedy), with batches that depend on the length of the prompts, so that ten abstracts fit.
Answers are kept in ~/kb_data/rag/l13/<name>.json {key: {'answer', 'prompt_tokens', ...}} after every 10 batches; keys already there are skipped. GPU, under a card's lock."""
import json, os, time
import common as C, ragw as W
class Model:
    def __init__(self, name=None):
        import torch; torch.set_num_threads(4)
        if name: W.GENERATOR = name
        self.w = W.Wren(); self.torch = torch
    def run(self, name, jobs, new_tokens=220, budget=60000, per=24, stop=None):
        """jobs: [(key, prompt, extra dict)]. Order kept; a batch holds at most `per` prompts and `budget` padded tokens. Returns True when all are done; stops early at time `stop`."""
        p = f'{C.BIG}/{name}.json'; out = json.load(open(p)) if os.path.exists(p) else {}; todo = [j for j in jobs if j[0] not in out]; w, torch = self.w, self.torch
        if not todo: return True
        ids = [w.tok.apply_chat_template([{'role': 'user', 'content': j[1]}], add_generation_prompt=True, tokenize=False) for j in todo]; n = [len(x) for x in w.tok(ids)['input_ids']]; i = k = 0; t = time.time()
        while i < len(todo):
            if stop and time.time() > stop: break
            j = i; m = 0
            while j < len(todo) and j - i < per and max(m, n[j]) * (j - i + 1) <= budget: m = max(m, n[j]); j += 1
            j = max(j, i + 1); x = w.tok(ids[i:j], return_tensors='pt', padding=True).to('cuda')
            with torch.no_grad(): y = w.m.generate(**x, max_new_tokens=new_tokens, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=w.tok.pad_token_id)
            for (key, _, extra), z in zip(todo[i:j], y): out[key] = {'answer': w.tok.decode(z[x['input_ids'].shape[1]:], skip_special_tokens=True).strip(), 'prompt_tokens': n[i], **extra}; i += 1
            k += 1
            if k % 10 == 0: json.dump(out, open(p, 'w'), ensure_ascii=False)
        json.dump(out, open(p, 'w'), ensure_ascii=False); print(name, len(out), 'answers,', len(todo) - i, 'left,', round(time.time() - t), 's', flush=True); return i == len(todo)
