"""mg_link.py: what crossing between the two cards costs on this bench, without any model (lesson 11, sections 2, 3 and 6).

  python mg_link.py <out.json>            under the bench lock, both cards, about 1 minute
All-reduce between two processes (NCCL, one per card) at the sizes a tensor-parallel step of the 7B and the 14B sends:
n tokens x width x 2 bytes. Each size: a back-to-back chain of all-reduces, time per one, median of 7 chains after 2
warm-up chains. Then the same over NCCL's network path (NCCL_SHM_DISABLE=1: plain sockets instead of shared memory), the
slower crossing used to test section 3's explanation. Then one-way copies of a cache-sized buffer from card 0 to card 1
(cuda:0 -> cuda:1 through the driver, and each half of the trip on its own: card to pinned host memory, host to card)."""
import json, os, statistics, sys, time
import torch, torch.distributed as dist, torch.multiprocessing as mp

W7, W14 = 3584, 5120
SIZES = {"7B": (W7, (1, 4, 16, 64, 128, 256, 512, 1024, 2048)), "14B": (W14, (1, 64, 256, 2048))}


def worker(rank, port, env, q):
    os.environ.update(env, MASTER_ADDR="127.0.0.1", MASTER_PORT=str(port))
    torch.cuda.set_device(rank)
    dist.init_process_group("nccl", rank=rank, world_size=2)
    out = {}
    for m, (w, ns) in SIZES.items():
        for n in ns:
            x = torch.zeros(n * w, dtype=torch.bfloat16, device="cuda")
            k = 200 if n <= 256 else 40
            reps = []
            for r in range(9):
                torch.cuda.synchronize(); dist.barrier()
                t = time.perf_counter()
                for _ in range(k):
                    dist.all_reduce(x)
                torch.cuda.synchronize()
                reps.append((time.perf_counter() - t) / k * 1e6)
            out[f"{m}_{n}"] = {"bytes": x.numel() * 2, "us": round(statistics.median(reps[2:]), 2), "min": round(min(reps[2:]), 2), "max": round(max(reps[2:]), 2)}
    if rank == 0:
        q.put(out)
    dist.barrier(); dist.destroy_process_group()


def allreduce(env, port):
    ctx = mp.get_context("spawn"); q = ctx.Queue()
    ps = [ctx.Process(target=worker, args=(r, port, env, q)) for r in (0, 1)]
    [p.start() for p in ps]
    out = q.get(timeout=300)
    [p.join() for p in ps]
    return out


def copies():
    out = {}
    for name, toks in (("doc_12040", 12040), ("prompt_512", 512)):
        nb = toks * 57344
        a = torch.zeros(nb, dtype=torch.uint8, device="cuda:0"); b = torch.zeros(nb, dtype=torch.uint8, device="cuda:1")
        h = torch.zeros(nb, dtype=torch.uint8).pin_memory()
        for way, (dst, src) in {"card_to_card": (b, a), "card_to_host": (h, a), "host_to_card": (b, h)}.items():
            r = []
            for i in range(9):
                torch.cuda.synchronize(0); torch.cuda.synchronize(1); t = time.perf_counter()
                dst.copy_(src, non_blocking=True); torch.cuda.synchronize(0); torch.cuda.synchronize(1)
                r.append((time.perf_counter() - t) * 1e3)
            m = statistics.median(r[2:])
            out[f"{name}_{way}"] = {"bytes": nb, "ms": round(m, 3), "gb_s": round(nb / m / 1e6, 2), "min": round(min(r[2:]), 3), "max": round(max(r[2:]), 3)}
    return out


if __name__ == "__main__":
    res = {"torch": torch.__version__, "nccl": ".".join(map(str, torch.cuda.nccl.version())), "p2p": torch.cuda.can_device_access_peer(0, 1)}
    res["allreduce_shm"] = allreduce({}, 29611)
    res["allreduce_socket"] = allreduce({"NCCL_SHM_DISABLE": "1"}, 29612)
    res["copies"] = copies()
    json.dump(res, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(res))
