"""Writes parts/22_disp_data.js (window.TDA) for the Advanced tab: the recorded inputs, plus the per-call times and the MPS autocast run of the first version
(Apple M1 Pro, torch 2.14.1, read from inputs/first_version.json). Nothing is computed here."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(f'{H}/inputs/{n}'))
first = J('first_version.json'); dsp = J('dispatch.json'); dsp['autocast_model'].update(first['autocast_mps'])
s = 'window.TDA=' + json.dumps({'dsp': dsp, 'src': J('sources.json'), 'tim': first['timing'], 'how': J('howto.json')}, separators=(',', ':')) + ';\n'
assert '/home/' not in s and '/Users/' not in s; open(H + '/../parts/22_disp_data.js', 'w').write(s); print('22_disp_data.js', len(s), 'bytes')
