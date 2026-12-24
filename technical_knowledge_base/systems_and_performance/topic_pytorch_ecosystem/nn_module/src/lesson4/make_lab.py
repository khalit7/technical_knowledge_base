"""Writes the answers of "Try it" (l4.json, "lab", recorded by measure.py) into parts/52_js_mo_lab.js. usage: python -B lesson4/make_lab.py"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(H + '/l4.json'))['lab']; f = H + '/../parts/52_js_mo_lab.js'; s = open(f).read()
s, n = re.subn(r'(?m)^  const LAB=.*;$', lambda m: '  const LAB=' + json.dumps(L, separators=(',', ':')) + ';', s); assert n == 1; open(f, 'w').write(s)
