"""token_lib.py: the course's token, shared by m_token.py and m_power.py (README.md, "The token").

One decode step of a guest model with a static KV cache: a prompt of 128 tokens is prefilled for every sequence in the
batch, then the step feeds one new token per sequence at position 128 and returns its logits. Re-running the step writes
the same cache slot again, so every timed call has the same shape and the same work (attention over 129 positions).
Three ways to run the same step:
  eager   the model's forward in PyTorch, each operation launched from Python;
  graph   the same step captured once as a CUDA graph and replayed (one launch for the whole step);
Prefill: the 128-token prompt for the whole batch, logits for the last position only (what a server needs).
"""
import glob, os

import torch

MODELS = {
    "qwen0.5b": {"repo": "Qwen/Qwen2.5-0.5B-Instruct", "revision": "7ae557604adf67be50417f59c2c2f167def9a775", "licence": "Apache-2.0"},
    "qwen7b": {"repo": "Qwen/Qwen2.5-7B-Instruct", "revision": "a09a35458c702b33eeacc393d103063234e8bc28", "licence": "Apache-2.0"},
}
PROMPT = 128
CACHE_LEN = 160  # static cache length: the prompt, the step's slot and room to spare


def snapshot(name):
    m = MODELS[name]
    base = os.path.expanduser("~/.cache/huggingface/hub/models--" + m["repo"].replace("/", "--") + "/snapshots/" + m["revision"])
    if not os.path.isdir(base):
        raise FileNotFoundError(base + " (download it under the download lock: README, Rerun)")
    return base


def load(name, dev="cuda"):
    from transformers import AutoModelForCausalLM
    q = AutoModelForCausalLM.from_pretrained(snapshot(name), dtype=torch.bfloat16).to(dev).eval()
    return q


def describe(model):
    """Parameter count and weight bytes (tied embeddings counted once), and KV-cache bytes per token of context."""
    c = model.config
    ps = {id(p): p for p in model.parameters()}
    params = sum(p.numel() for p in ps.values())
    wbytes = sum(p.numel() * p.element_size() for p in ps.values())
    hd = getattr(c, "head_dim", None) or c.hidden_size // c.num_attention_heads
    kv_per_token = c.num_hidden_layers * 2 * c.num_key_value_heads * hd * 2  # K and V, bf16
    emb = model.get_input_embeddings().weight
    head = model.get_output_embeddings().weight
    return {"params": params, "weight_bytes": wbytes, "layers": c.num_hidden_layers, "width": c.hidden_size,
            "heads": c.num_attention_heads, "kv_heads": c.num_key_value_heads, "head_dim": hd, "vocab": c.vocab_size,
            "tied_embeddings": bool(getattr(c, "tie_word_embeddings", False)), "embedding_bytes": emb.numel() * emb.element_size(),
            "embedding_params": emb.numel(), "output_layer_params": head.numel(),
            "body_params": params - emb.numel() - (0 if head is emb else head.numel()),
            "kv_bytes_per_token": kv_per_token, "intermediate": c.intermediate_size}


class Step:
    """A decode step for `batch` sequences; .eager() runs it, .graph() replays its CUDA graph (after .capture())."""

    def __init__(self, model, batch, dev="cuda", seed=0):
        from transformers import StaticCache
        self.m, self.b = model, batch
        g = torch.Generator(device=dev).manual_seed(seed)
        V = min(model.config.vocab_size, 150000)
        self.prompt = torch.randint(0, V, (batch, PROMPT), device=dev, generator=g)
        self.tok = torch.randint(0, V, (batch, 1), device=dev, generator=g)
        self.pos = torch.tensor([PROMPT], device=dev)
        self.cache = StaticCache(config=model.config, max_cache_len=CACHE_LEN)
        with torch.inference_mode():
            model(self.prompt, past_key_values=self.cache, use_cache=True, cache_position=torch.arange(PROMPT, device=dev),
                  logits_to_keep=1)
        # transformers 5's StaticCache ignores cache_position and writes at its own per-layer counter (cumulative_length),
        # which each step advances by one; one fused kernel winds the counters back after every step so the step repeats
        # exactly (same slot, same work) however often it runs, eager or replayed.
        self.counters = [l.cumulative_length for l in self.cache.layers]
        assert all(int(c) == PROMPT for c in self.counters), "prefill did not leave the cache at the prompt length"
        self.g = None

    @torch.inference_mode()
    def eager(self):
        out = self.m(self.tok, past_key_values=self.cache, use_cache=True, cache_position=self.pos).logits
        torch._foreach_add_(self.counters, -1)
        return out

    def capture(self):
        s = torch.cuda.Stream()
        s.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(s):
            for _ in range(3):
                self.eager()
        torch.cuda.current_stream().wait_stream(s)
        self.g = torch.cuda.CUDAGraph()
        with torch.inference_mode(), torch.cuda.graph(self.g):
            self.out = self.eager()
        assert all(int(c) == PROMPT for c in self.counters)
        return self

    def graph(self):
        self.g.replay()


class DefaultStep:
    """The same decode step the way transformers runs it by default (DynamicCache: the cache grows by one position per
    step). After each step the cache is cropped back to the prompt, so every call does the same work. This is the probe's
    "6 ms" step; Step (static cache) is the canonical one."""

    def __init__(self, model, batch, dev="cuda", seed=0):
        from transformers import DynamicCache
        self.m = model
        g = torch.Generator(device=dev).manual_seed(seed)
        V = min(model.config.vocab_size, 150000)
        prompt = torch.randint(0, V, (batch, PROMPT), device=dev, generator=g)
        self.tok = torch.randint(0, V, (batch, 1), device=dev, generator=g)
        self.cache = DynamicCache(config=model.config)
        with torch.inference_mode():
            model(prompt, past_key_values=self.cache, use_cache=True, logits_to_keep=1)

    @torch.inference_mode()
    def eager(self):
        out = self.m(self.tok, past_key_values=self.cache, use_cache=True).logits
        self.cache.crop(-1)  # drop the position this step appended (transformers 5: negative = tokens to remove)
        return out


class Prefill:
    def __init__(self, model, batch, dev="cuda", seed=1):
        g = torch.Generator(device=dev).manual_seed(seed)
        V = min(model.config.vocab_size, 150000)
        self.m, self.b = model, batch
        self.prompt = torch.randint(0, V, (batch, PROMPT), device=dev, generator=g)

    @torch.inference_mode()
    def run(self):
        return self.m(self.prompt, use_cache=False, logits_to_keep=1).logits


def classify(name):
    n = name.lower()
    if any(k in n for k in ("flash", "fmha", "attention", "sdpa", "softmax")):
        return "attention"
    if any(k in n for k in ("gemm", "nvjet", "gemv", "cutlass", "matmul", "splitk")):
        return "matmul"
    if any(k in n for k in ("memcpy", "memset", "copy")):
        return "copy"
    return "elementwise and norms"


def profile_kernels(fn):
    """Kernel count, summed kernel time and time per category for one call of fn (PyTorch profiler, no root needed)."""
    from torch.profiler import ProfilerActivity, profile
    fn(); torch.cuda.synchronize()
    with profile(activities=[ProfilerActivity.CUDA]) as pr:
        fn(); torch.cuda.synchronize()
    ks = [e for e in pr.events() if e.device_type.name == "CUDA"]
    cats = {}
    for e in ks:
        c = classify(e.name)
        cats.setdefault(c, {"kernels": 0, "us": 0.0})
        cats[c]["kernels"] += 1
        cats[c]["us"] += e.device_time
    top = sorted(ks, key=lambda e: -e.device_time)[:5]
    return {"kernels": len(ks), "kernel_us": sum(e.device_time for e in ks), "by_category": cats,
            "top": [{"name": e.name[:100], "us": e.device_time} for e in top]}
