"""paged_engine.py: the toy server's continuous batching (the world's toy/s4_continuous.py, lesson 3) on a paged cache
(paged_cache.py), with preemption by recompute (lesson 4).

Each step: admit waiting requests while the free blocks hold their prompt; give every running request a new block when
its next position starts one; if no block is free, preempt the most recently admitted request (free all its blocks, put
it back at the front of the queue with its prompt AND the tokens it already produced, to be prefilled again); decode
one token for every running request; retire finished requests, returning their blocks.
"""
import collections, os, sys, time
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src", "world", "toy")))
from kv_cache import GrowingCache
from paged_cache import PagedCache


class PagedEngine:
    def __init__(self, model, blocks, bs=64, max_running=256, eos=None):
        self.m, self.eos, self.max_running = model, eos, max_running
        self.cache = PagedCache(model.layers, model.kv_heads, model.hd, blocks, bs, model.dtype, model.device)
        self.waiting, self.running = collections.deque(), []
        self.preemptions, self.steps, self.running_hist = 0, 0, []

    def add(self, prompt_ids, max_new, on_token=None):
        req = {"prompt": list(prompt_ids), "max_new": max_new, "out": [], "on_token": on_token,
               "t_arrive": time.perf_counter(), "table": [], "preempted": 0}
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

    def _release(self, req):
        self.cache.free += req["table"][::-1]
        req["table"] = []

    def _admit(self):
        dev, c = self.m.device, self.cache
        while self.waiting and len(self.running) < self.max_running:
            req = self.waiting[0]
            seq = req["prompt"] + req["out"]                       # a preempted request is read in again, answer so far included
            if c.blocks_for(len(seq) + 1) > len(c.free):           # its known tokens and the next one must fit
                break
            self.waiting.popleft()
            req["table"] = [c.free.pop() for _ in range(c.blocks_for(len(seq)))]
            g = GrowingCache(self.m.layers)
            logits = self.m.forward(torch.tensor([seq], device=dev), torch.arange(len(seq), device=dev)[None], g)
            c.fill(req["table"], g)
            req["len"] = len(seq)
            if self._emit(req, int(logits[0].argmax())):
                self._release(req)
            else:
                self.running.append(req)

    def step(self):
        dev, c = self.m.device, self.cache
        self._admit()
        for r in list(self.running):                               # a new block for each request whose next position starts one
            if r not in self.running:
                continue
            while r["len"] // c.block_size >= len(r["table"]):
                if c.free:
                    r["table"].append(c.free.pop())
                    continue
                victim = self.running.pop()                        # no block free: preempt the newest request
                self._release(victim)
                victim["preempted"] += 1
                self.preemptions += 1
                self.waiting.appendleft(victim)
                if victim is r:
                    break
        self.running_hist.append(len(self.running))
        self.steps += 1
        if not self.running:
            return 0
        width = max(len(r["table"]) for r in self.running)
        c.tables = torch.tensor([r["table"] + [0] * (width - len(r["table"])) for r in self.running], device=dev)
        c.lens = torch.tensor([r["len"] for r in self.running], device=dev)
        ids = torch.tensor([[r["out"][-1]] for r in self.running], device=dev)
        mask = (torch.arange(int(c.lens.max()) + 1, device=dev)[None] <= c.lens[:, None])[:, None, None]
        nxt = self.m.forward(ids, c.lens[:, None], c, mask).argmax(-1).tolist()
        still = []
        for r, tok in zip(self.running, nxt):
            r["len"] += 1
            if self._emit(r, tok):
                self._release(r)
            else:
                still.append(r)
        self.running = still
        return len(self.running)

    def run(self):
        while self.waiting or self.running:
            if not self.running and self.waiting and self.cache.blocks_for(len(self.waiting[0]["prompt"]) + 1) > len(self.cache.free):
                raise RuntimeError("a single request does not fit in the cache")
            self.step()
