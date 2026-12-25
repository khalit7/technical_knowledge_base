"""Second scan: separates files that use PyTorch's own function from files that only mention its name (a comment, a docstring, a function of the library's own with the same name).
Run on a folder of unpacked packages, from an empty directory: python3 -I scan_use.py <dir> <out.json>
Each file is parsed (ast, nothing is executed). A name counts only if it leads back to an import of torch in the same file and is then used in code: called, taken as a base class, handed on or compared with.
Not seen: a core function that reaches the file through another module of the library, C++ and CUDA, and names built from strings. So the count is a lower limit. `subclass` counts the files that define __torch_dispatch__."""
import ast, json, os, re, sys, warnings
P = {'ddp': r'\.DistributedDataParallel\b', 'fsdp1': r'\.FullyShardedDataParallel\b', 'fsdp2': r'\.fully_shard$', 'dtensor': r'\.(DTensor|distribute_tensor)\b', 'mesh': r'\.(init_device_mesh|DeviceMesh)\b',
     'tp': r'\.(parallelize_module|ColwiseParallel|RowwiseParallel)\b', 'pp': r'^torch\.distributed\.pipelining\b', 'cp': r'\.context_parallel\b', 'dcp': r'^torch\.distributed\.checkpoint\b', 'compile': r'^torch\.compile$',
     'export': r'^torch\.export\.(export|load|save|draft_export)\b', 'ckpt': r'^torch\.utils\.checkpoint\b|\.checkpoint_wrapper\b', 'sdpa': r'\.scaled_dot_product_attention\b', 'flex': r'\.flex_attention\b(?!\.)|\.flex_attention\.\w+', 'library': r'^torch\.library\b', 'afunc': r'^torch\.autograd\.(function\.)?Function\b'}
R = {k: re.compile(v) for k, v in P.items()}
SKIP = re.compile(r'/(tests?|testing|examples?|benchmarks?|docs)(/|$)')
def uses(tree):
    names, out = {}, {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split('.')[0] == 'torch': names[a.asname or 'torch'] = a.name if a.asname else 'torch'
        elif isinstance(n, ast.ImportFrom) and not n.level and (n.module or '').split('.')[0] == 'torch':
            for a in n.names: names[a.asname or a.name] = n.module + '.' + a.name
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == '__torch_dispatch__': out.setdefault('subclass', n.lineno)
    inner = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    for n in ast.walk(tree):
        if id(n) in inner or not isinstance(n, (ast.Attribute, ast.Name)) or not isinstance(n.ctx, ast.Load): continue
        tail, m = [], n
        while isinstance(m, ast.Attribute): tail.append(m.attr); m = m.value
        if isinstance(m, ast.Name) and m.id in names:
            full = '.'.join([names[m.id], *reversed(tail)])
            for k, r in R.items():
                if r.search(full): out[k] = min(out.get(k, 10**9), n.lineno)
    return out
if __name__ == '__main__':
    root, res, broken = sys.argv[1], {}, 0; warnings.simplefilter('ignore')
    for lib in sorted(os.listdir(root)):
        c = {}
        for d, _, fs in sorted(os.walk(os.path.join(root, lib), followlinks=True)):
            if SKIP.search(d): continue
            for f in sorted(fs):
                if not f.endswith('.py'): continue
                s = open(os.path.join(d, f), encoding='utf-8', errors='ignore').read()
                try: u = uses(ast.parse(s))
                except (SyntaxError, ValueError, RecursionError): broken += 1; continue
                for k, ln in u.items():
                    e = c.setdefault(k, {'files': 0, 'ex': None}); e['files'] += 1
                    rel = re.sub(r'^[^/]*-[0-9][^/]*/', '', os.path.relpath(os.path.join(d, f), os.path.join(root, lib)))
                    e.setdefault('list', []).append(rel)
                    if e['ex'] is None: e['ex'] = f'{rel}:{ln}: {s.splitlines()[ln - 1].strip()[:140]}'
        for e in c.values(): e['list'] = e['list'][:40]
        res[lib] = c
    json.dump(res, open(sys.argv[2], 'w'), indent=1); print('files that could not be parsed:', broken)
