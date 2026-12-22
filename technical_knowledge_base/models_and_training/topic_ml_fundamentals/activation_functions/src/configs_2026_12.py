"""Width of the gated block and its gate function in released models, from their config.json files (Hugging Face), for section 8. Writes inputs/configs_2026-12.json. Plain Python; run: python3 configs_2026_12.py"""
import json, os, urllib.request
H = os.path.dirname(os.path.abspath(__file__))
MODELS = [('Llama 1 7B', 'huggyllama/llama-7b'), ('DeepSeek-V3, its dense blocks', 'deepseek-ai/DeepSeek-V3'), ('Qwen3 8B', 'Qwen/Qwen3-8B'), ('Qwen3.6 27B', 'Qwen/Qwen3.6-27B'), ('Gemma 4 31B', 'google/gemma-4-31B-it'), ('SmolLM3 3B', 'HuggingFaceTB/SmolLM3-3B'), ('Gemma 3 1B', 'unsloth/gemma-3-1b-it')]
out = []
for name, repo in MODELS:
    c = json.load(urllib.request.urlopen(f'https://huggingface.co/{repo}/raw/main/config.json')); c = c.get('text_config', c)
    out.append({'name': name, 'repo': repo, 'd': c['hidden_size'], 'h': c['intermediate_size'], 'ratio': round(c['intermediate_size'] / c['hidden_size'], 3), 'act': c.get('hidden_activation') or c.get('hidden_act')}); print(out[-1])
json.dump({'fetched': '2026-12-22', 'models': out}, open(os.path.join(H, 'inputs/configs_2026-12.json'), 'w'), indent=1)
