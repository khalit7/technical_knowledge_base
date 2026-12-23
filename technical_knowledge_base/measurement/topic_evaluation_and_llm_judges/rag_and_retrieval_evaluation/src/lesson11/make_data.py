"""Lesson 11: writes ../parts/29_js_l11_data.js (window.L11) from out/l11.json (analyse.py), adding for the worked claims
the passages wren read (titles; the marked abstract's key sentence) so the figures need no other file.
Usage: python3 make_data.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
o = json.load(open(f'{HERE}/out/l11.json'))
C = {d['_id']: d for d in map(json.loads, open(f'{L11}/data/beir/scifact/corpus.jsonl'))}
for q, w in o['worked'].items():
    for ctx in ('bm25', 'hybrid', 'oracle'):
        w['answers'][ctx]['titles'] = [C[d]['title'] for d in w['answers'][ctx]['ids']]
keep = {k: o[k] for k in ('set', 'retrieval', 'worked', 'split', 'e2e', 'baselines', 'depth', 'position', 'position_paired', 'depth_paired',
                          'compare', 'wren_judge', 'judged', 'judged_relevant', 'ragtruth', 'calls') if k in o}
s = '// written by src/lesson11/make_data.py from out/l11.json (analyse.py); do not edit by hand\nwindow.L11=' + json.dumps(keep, separators=(',', ':'), ensure_ascii=False) + ';\n'
s = s.replace('\u2014', '--')   # source extracts keep no long dash (writing-style.md): one SciFact title has one
assert '\u2014' not in s
open(f'{HERE}/../parts/29_js_l11_data.js', 'w').write(s)
print(len(s), 'bytes')
