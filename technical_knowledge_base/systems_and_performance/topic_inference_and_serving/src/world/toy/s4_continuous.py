"""Stage iv: continuous batching (README.md, "The toy server"; lesson 3).

The batch is re-formed at EVERY step: between two decode steps, finished requests leave (freeing their slot) and
waiting requests join (their prompt is prefilled into a free slot). Each step then decodes one token for every running
request in one forward pass. No request waits for another's answer to end, and no row computes tokens nobody wants.
Each request owns a row of a SlotCache, so the step reads only one cache per request (no padding to the longest prompt).
"""
import collections, time
import torch
from kv_cache import GrowingCache, SlotCache


class Engine:
    def __init__(self, model, max_running=64, max_len=2048, eos=None):
        self.m, self.eos, self.max_running = model, eos, max_running
        self.cache = SlotCache(model.layers, model.kv_heads, model.hd, max_running, max_len, model.dtype, model.device)
        self.waiting = collections.deque()                     # requests not started yet, first come first served
        self.running = []                                      # requests in the batch: dicts with slot, length, output

    def add(self, prompt_ids, max_new, on_token=None):
        req = {"prompt": list(prompt_ids), "max_new": max_new, "out": [], "on_token": on_token, "t_arrive": time.perf_counter()}
        self.waiting.append(req)
        return req

    def _emit(self, req, tok):
        req["out"].append(tok)
        if req["on_token"]:
            req["on_token"](tok)
        if len(req["out"]) == 1:
            req["t_first"] = time.perf_counter()
        if len(req["out"]) >= req["max_new"] or (self.eos is not None and tok in self.eos):
            req["t_done"] = time.perf_counter()
            return True
        return False

    def step(self):
        """One scheduler step: admit, decode, retire. Returns the number of running requests after the step."""
        dev = self.m.device
        while self.waiting and self.cache.free:                # admit: prefill newcomers into free slots
            req = self.waiting.popleft()
            req["slot"], req["len"] = self.cache.free.pop(), len(req["prompt"])
            g = GrowingCache(self.m.layers)
            logits = self.m.forward(torch.tensor([req["prompt"]], device=dev),
                                    torch.arange(req["len"], device=dev)[None], g)
            self.cache.fill(req["slot"], g)
            if self._emit(req, int(logits[0].argmax())):       # the prefill already gives the first token
                self.cache.free.append(req["slot"])
            else:
                self.running.append(req)
        self.last_batch = len(self.running)                    # how many requests this decode step carries
        if not self.running:
            return 0
        ids = torch.tensor([[r["out"][-1]] for r in self.running], device=dev)     # decode: one token per request
        lens = torch.tensor([r["len"] for r in self.running], device=dev)
        self.cache.slots, self.cache.lens = torch.tensor([r["slot"] for r in self.running], device=dev), lens
        mask = (torch.arange(int(lens.max()) + 1, device=dev)[None] <= lens[:, None])[:, None, None]
        nxt = self.m.forward(ids, lens[:, None], self.cache, mask).argmax(-1).tolist()
        still = []
        for r, tok in zip(self.running, nxt):                  # retire: finished requests free their slot
            r["len"] += 1
            if self._emit(r, tok):
                self.cache.free.append(r["slot"])
            else:
                still.append(r)
        self.running = still
        return len(self.running)

    def run(self):
        while self.waiting or self.running:
            self.step()
