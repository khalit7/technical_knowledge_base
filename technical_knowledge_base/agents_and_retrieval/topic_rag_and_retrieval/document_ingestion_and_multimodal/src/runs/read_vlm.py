"""Step 2c. A vision language model writes each page out from its picture (longest side 1,540 pixels), greedy. vLLM, one GPU. Writes read/<name>_<version>.json; 30 test pages are also read one at a time for the clock.
Usage: CUDA_VISIBLE_DEVICES=1 <vllm python> -B read_vlm.py lighton|qwen [dev]"""
import os, sys, time
os.environ.setdefault('HF_HUB_OFFLINE', '1'); os.environ.setdefault('OMP_NUM_THREADS', '4')
from PIL import Image
from vllm import LLM, SamplingParams
from common import *
M = {'lighton': ('lightonai/LightOnOCR-3-1B', '23d544085c886bbdace647bcfab91203299417e2', ''),
     'qwen': ('Qwen/Qwen3.5-4B', '851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a', 'Write out this page as Markdown, in reading order. Write each table as an HTML table with its header rows. Copy the text and the numbers exactly as they stand. Add nothing.')}
if __name__ == '__main__':
    name = sys.argv[1]; repo, rev, say = M[name]; P = [p for p in load('pages.json') if len(sys.argv) < 3 or p['set'] == 'dev']
    m = LLM(repo, revision=rev, dtype='bfloat16', max_model_len=16384, gpu_memory_utilization=.8, limit_mm_per_prompt={'image': 1}, mm_processor_cache_gb=0, enable_prefix_caching=False, seed=0, attention_backend='TRITON_ATTN', mm_encoder_attn_backend='TORCH_SDPA')   # vLLM's FlashAttention kernels stop here with "PTX was compiled with an unsupported toolchain"
    sp = SamplingParams(temperature=0, max_tokens=8192)
    def msg(p, v):
        im = Image.open(path(f'png/{v}/{p["id"]}.png')).convert('RGB'); s = 1540 / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        return [{'role': 'user', 'content': [{'type': 'image_pil', 'image_pil': im}] + ([{'type': 'text', 'text': say}] if say else [])}]
    kw = {'chat_template_kwargs': {'enable_thinking': False}} if name == 'qwen' else {}
    for v in VERSIONS:
        if len(sys.argv) < 3 and os.path.exists(path(f'read/{name}_{v}.json')): continue            # a run that was cut off starts again where it stopped
        t = time.perf_counter(); r = m.chat([msg(p, v) for p in P], sp, use_tqdm=False, **kw); s = time.perf_counter() - t
        out = {p['id']: {'text': x.outputs[0].text, 'tokens': len(x.outputs[0].token_ids), 'prompt_tokens': len(x.prompt_token_ids), 'stopped': x.outputs[0].finish_reason} for p, x in zip(P, r)}
        for p in [p for p in P if p['set'] == 'test'][:30]:
            q = msg(p, v); t = time.perf_counter(); m.chat([q], sp, use_tqdm=False, **kw); out[p['id']]['seconds'] = time.perf_counter() - t
        save(f'read/{name}_{v}{"_dev" if len(sys.argv) > 2 else ""}.json', out); one = sorted(x['seconds'] for x in out.values() if 'seconds' in x)
        print(name, v, 'all at once', round(s / len(P), 3), 's per page; alone', one[len(one) // 2] if one else '-', 'cut off', sum(x['stopped'] != 'stop' for x in out.values()), flush=True); save(f'read/{name}_{v}_clock.json', {'batched seconds per page': s / len(P), 'pages': len(P)})
