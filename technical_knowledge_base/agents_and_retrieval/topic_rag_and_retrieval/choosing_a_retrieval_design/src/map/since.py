"""Which tools of the atlas have a newer release today than on the atlas's day (2026-10-13)? Asks PyPI and GitHub's public release lists, nothing else.
Run: python3 -B src/map/since.py   (writes inputs/since.json; make_since.py turns it into the page's table)."""
import datetime, json, os, re, sys, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
D = json.loads((lambda s: s[s.index('window.MAPD=') + 12:].rstrip().rstrip(';'))(open(f'{H}/../parts/34_js_map_0data.js').read()))
def get(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'kb-tool-map/1.0'}), timeout=30).read())
stable = lambda v: not re.search(r'(a|b|rc|dev|alpha|beta|m|snapshot)\d*$', v.lower())
out = {'read': str(datetime.date.today()), 'tools': [], 'not read': []}
for e in D['atlas']:
    src = e.get('verSrc') or ''; new = None
    try:
        if 'pypi.org' in src:
            p = src.split('/project/')[1].strip('/'); d = get(f'https://pypi.org/pypi/{p}/json'); v = d['info']['version']; f = d['releases'].get(v) or d['urls']; new = [v, min(x['upload_time'] for x in f)[:10], f'https://pypi.org/project/{p}/']
        elif 'github.com' in src:
            r = '/'.join(src.split('github.com/')[1].split('/')[:2]); l = [x for x in get(f'https://api.github.com/repos/{r}/releases?per_page=30') if not x['prerelease'] and not x['draft'] and re.match(r'^v?\d', x['tag_name']) and stable(x['tag_name'])]
            if l: x = max(l, key=lambda x: [int(n) for n in re.findall(r'\d+', x['tag_name'])[:3]])   # the highest version, not the newest date: older lines still get fixes 
            if l: new = [x['tag_name'].lstrip('v'), x['published_at'][:10], x['html_url']]
    except Exception as x: out['not read'].append([e['name'], str(x)[:80]]); continue
    if new: out['tools'].append({'id': e['id'], 'name': e['name'], 'layer': e.get('layer'), 'then': [e['ver'], e['date']], 'now': new})
    else: out['not read'].append([e['name'], 'a model card or a hosted service'])
out['archived'] = []; out['repositories asked'] = 0
for e in D['atlas']:
    if e.get('gh') and not e['gh']['archived'] and e.get('repo'):
        try: g = get(f"https://api.github.com/repos/{e['repo']}"); out['repositories asked'] += 1; g['archived'] and out['archived'].append([e['name'], g['full_name']])
        except Exception as x: out['not read'].append([e['name'], 'repository: ' + str(x)[:60]])
json.dump(out, open(f'{H}/inputs/since.json', 'w'), indent=1); n = [t for t in out['tools'] if not t['then'][0].startswith(t['now'][0])]; print(len(out['tools']), 'read', len(n), 'newer'); [print(t['name'], t['then'], t['now'][:2]) for t in n]; print(out['not read'])
