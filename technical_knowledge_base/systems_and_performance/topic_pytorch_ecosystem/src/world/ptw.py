"""Helpers of the PyTorch course's running world. Everything a lesson script needs to find the texts, count, and time.

    import sys; sys.path.insert(0, WORLD_FOLDER)
    import ptw
"""
import importlib, os, statistics, subprocess, sys, time
from collections import Counter

HERE = os.path.dirname(os.path.realpath(__file__))
MODEL = os.path.normpath(os.path.join(HERE, '..', 'model'))
SCRATCH = os.path.expanduser('~/kb_data/pytorch/review_work/world')      # checkpoints and other temporary files
for folder in (HERE, os.path.join(HERE, 'stages'), MODEL):
    if folder not in sys.path:
        sys.path.append(folder)


# ---- the texts ----
def first_page():
    """The first three paragraphs, 1,329 characters, 43 different: the text of stages 0 to 3 and of the small GPT."""
    return open(os.path.join(MODEL, 'data.txt'), encoding='ascii').read()


def book():
    """(training text, validation text): the whole story, the last tenth held out. 65 different characters."""
    text = open(os.path.join(HERE, 'book.txt'), encoding='ascii').read()
    cut = len(text) * 9 // 10
    return text[:cut], text[cut:]


def stage(name):
    """A stage as a module: stage('stage2_autograd').train(steps=5)."""
    return importlib.import_module(name)


# ---- counting ----
def count_params(model):
    """Learned numbers of a model; one that is used twice counts once."""
    return sum(p.numel() for p in model.parameters())


def count_bytes(tensors):
    """Bytes of the storages behind these tensors; a storage that several tensors share counts once."""
    seen = {}
    for t in tensors:
        s = t.untyped_storage()
        seen[(str(s.device), s.data_ptr())] = s.nbytes()
    return sum(seen.values())


def count_ops(fn):
    """(result of fn(), Counter of the operators that reached a kernel below autograd). Calls inside a backward count too."""
    from torch.utils._python_dispatch import TorchDispatchMode
    calls = Counter()

    class Count(TorchDispatchMode):
        def __torch_dispatch__(self, func, types, args=(), kwargs=None):
            calls[str(func)] += 1
            return func(*args, **(kwargs or {}))

    with Count():
        out = fn()
    return out, calls


# ---- time ----
def wait(device):
    """Wait until the GPU has done everything it was given. Nothing to wait for on the CPU."""
    if str(device).startswith('cuda'):
        import torch
        torch.cuda.synchronize(device)


def time_ms(fn, device='cpu', repeats=20, warmup=3, waiting=True):
    """Median milliseconds of fn(). waiting=False stops the clock without waiting for the GPU: the wrong way, for lesson 11."""
    for _ in range(warmup):
        fn()
    out = []
    for _ in range(repeats):
        wait(device)
        t0 = time.perf_counter()
        fn()
        if waiting:
            wait(device)
        out.append(1e3 * (time.perf_counter() - t0))
    wait(device)
    return statistics.median(out)


# ---- the card ----
def _smi(query):
    out = subprocess.run(['nvidia-smi', '--query-' + query, '--format=csv,noheader,nounits'], capture_output=True, text=True, check=True).stdout
    return [[c.strip() for c in line.split(',')] for line in out.splitlines() if line.strip()]


def strangers(card=0):
    """Processes on the card that are neither this one nor its parent: [(pid, program, MiB)]."""
    uuid = {int(i): u for i, u in _smi('gpu=index,uuid')}[card]
    mine = {os.getpid(), os.getppid()}
    return [(int(pid), name.split('/')[-1], mib) for u, pid, name, mib in _smi('compute-apps=gpu_uuid,pid,process_name,used_memory') if u == uuid and int(pid) not in mine]


def use_card():
    """Call before the first CUDA call. Refuses unless this course holds the lock "bench" and card 0 is empty. Returns 'cuda:0'."""
    try:
        owner = open(os.path.expanduser('~/kb_data/inference/scratch/locks/bench/owner')).read().split()[0]
    except (OSError, IndexError):
        owner = 'nobody'
    if not owner.startswith('pt-'):
        raise SystemExit(f'Card 0 not used: the lock "bench" is held by {owner}, not by this course.')
    found = strangers(0)
    if found:
        raise SystemExit('Card 0 not used: somebody else is on it: ' + '; '.join(f'process {p} ({n}, {m} MiB)' for p, n, m in found))
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    os.environ['CUDA_DEVICE_ORDER'] = 'PCI_BUS_ID'      # so that card 0 is nvidia-smi's card 0
    import torch
    assert torch.cuda.device_count() == 1, 'CUDA was started before use_card()'
    return 'cuda:0'


# ---- text of errors, without this computer's folders ----
def scrub(text):
    import re
    text = re.sub(r'(?<![\w/:.])(?:/[\w.+@~-]+)+/(?=[\w.+-])', '', text)          # keep a file's own name, and web addresses
    text = re.sub(r'\b' + re.escape(HERE.split('/technical_knowledge_base/')[0].split('/')[-1]) + r'/(?:[\w.-]+/)*', '', text)
    return re.sub(r'0x[0-9a-f]{6,}', '0x...', text).replace('\u2014', '--').replace('\u2018', "'").replace('\u2019', "'")
