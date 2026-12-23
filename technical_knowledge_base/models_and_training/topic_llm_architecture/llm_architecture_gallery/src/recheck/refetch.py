"""Re-read every saved config against its repo as it is today (the synthesis rebuild, 2026-12-23).

For each inputs/configs/<org>__<repo>.json, fetch https://huggingface.co/<org>/<repo>/raw/main/config.json
(params.json for Mistral Large 3) into DEST (outside the repo; default ~/kb_data/llm_architecture/review_work/lgal/cfg_now),
and compare it with the saved copy, key by key, ignoring the quantization_config blocks the saved Nemotron files dropped.
Writes src/out/recheck.json: per file, the HTTP status, the sha256 of the fetched bytes and the keys that differ.
Run: python3 recheck/refetch.py   (network; about 110 small requests)
"""
import hashlib, json, os, sys, urllib.request, datetime
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(HERE, 'inputs', 'configs')
DEST = os.environ.get('DEST', os.path.expanduser('~/kb_data/llm_architecture/review_work/lgal/cfg_now'))
os.makedirs(DEST, exist_ok=True)
DROP = {'quantization_config'}


def flat(d, p=''):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            if k in DROP:
                continue
            out.update(flat(v, p + '.' + k if p else k))
    else:
        out[p] = d
    return out


res = {'date': datetime.date.today().isoformat(), 'files': {}}
for fn in sorted(os.listdir(CFG)):
    org, repo = fn[:-5].split('__', 1)
    name = 'params.json' if repo.startswith('Mistral-Large-3') else 'config.json'
    url = 'https://huggingface.co/%s/%s/raw/main/%s' % (org, repo, name)
    r = {'url': url}
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'kb-config-check'})
        b = urllib.request.urlopen(req, timeout=30).read()
        r['status'] = 200
        r['sha256'] = hashlib.sha256(b).hexdigest()
        open(os.path.join(DEST, fn), 'wb').write(b)
        try:
            new = json.loads(b)
        except Exception as e:
            r['status'] = 'not json: %s' % e
            res['files'][fn] = r
            continue
        old = json.load(open(os.path.join(CFG, fn)))
        fo, fnw = flat(old), flat(new)
        r['changed'] = sorted(k for k in set(fo) | set(fnw) if fo.get(k, '<absent>') != fnw.get(k, '<absent>'))
    except Exception as e:
        r['status'] = str(e)[:120]
    res['files'][fn] = r
    print(fn, r.get('status'), len(r.get('changed', [])), file=sys.stderr)
json.dump(res, open(os.path.join(HERE, 'out', 'recheck.json'), 'w'), indent=1)
ch = {k: v for k, v in res['files'].items() if v.get('changed') or v.get('status') != 200}
print('fetched', len(res['files']), 'changed or failed', len(ch))
for k, v in ch.items():
    print(k, v.get('status'), v.get('changed', [])[:12])
