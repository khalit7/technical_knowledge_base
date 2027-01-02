"""check_numbers.py: the built page embeds exactly the recorded data and every prose number.
Compares window.IT9D in ../index.html with parts/22_js_it9_data.js (written by make_l9_data.py from out/*.json), checks that
every value of out/prose.json appears in the page, that no @@key@@ is left, and spot-checks prose.json against out/final.json."""
import json, os, re, math
H = os.path.dirname(os.path.abspath(__file__)); page = open(os.path.join(H, '..', '..', 'index.html')).read()
part = open(os.path.join(H, '..', 'parts', '22_js_it9_data.js')).read()
emb = re.search(r'window\.IT9D=(\{.*?\});\n', page, re.S).group(1); rec = re.search(r'window\.IT9D=(\{.*?\});\n', part, re.S).group(1)
assert json.loads(emb) == json.loads(rec), 'embedded data differs from the recorded data'
P = json.load(open(os.path.join(H, 'out', 'prose.json'))); F = json.load(open(os.path.join(H, 'out', 'final.json')))
assert '@@' not in page, 'unfilled @@key@@'
used = set(re.findall(r'@@(\w+)@@', ''.join(open(os.path.join(H, '..', 'parts', f)).read() for f in os.listdir(os.path.join(H, '..', 'parts')) if f.endswith('.html'))))
missing = [k for k in used if str(P[k]) not in page]; assert not missing, missing
assert P['ex_second'] == str(F['example']['top2'][1]) and F['example']['top2'][0] == 17
assert P['ln113'] == f'{math.log(113):.2f}'
print('ok: data identical;', len(used), 'prose numbers used, all present')
