"""Every number of this lesson that is not in the world's numbers.json. Writes out/numbers.json and parts/22_js_rd_data.js.
   CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=4 ~/kb_data/math/venv/bin/python compute.py"""
import json, math, os, subprocess, sys
import numpy as np
from story import story_scores, WORLD, DATA, HERE, prepare
from build_it import softmax, losses                         # the code printed on the page (importing it also runs it)

W = json.load(open(os.path.join(WORLD, 'numbers.json')))
n = {}
# the opening story
Z, y, words = story_scores(0)
L = losses(Z, y); q = np.exp(-L); run = np.cumprod(q); add = np.cumsum(L)
saved = np.load(os.path.join(DATA, 'data/losses_grown_seed0.npy')).astype(np.float64)
S = prepare.load()['held'][2]
by_story = json.load(open(os.path.join(WORLD, 'runs/held_out_by_story.json')))
assert abs(L.sum() - by_story['loss_sum']['grown_seed0'][0]) < 1e-2 and np.abs(L - saved[S == 0]).max() < 1e-4
zero = int(np.argmax(run == 0))
n['story'] = {'words': len(words), 'text': ' '.join(words), 'first': [[words[i], round(float(q[i]), 4), round(float(L[i]), 4), float('%.4g' % run[i]), round(float(add[i]), 4)] for i in range(14)],
              'product': float(np.prod(q)), 'sum': float(L.sum()), 'mean': float(L.mean()), 'zero_at_word': zero + 1, 'zero_word': words[zero],
              'before_zero': [float(run[zero - 1]), float(add[zero - 1]), float(add[zero])], 'log10': float(-L.sum() / math.log(10)), 'typical_share': float(np.exp(-L.mean())),
              'at': {k: [float('%.3g' % run[k - 1]), float(add[k - 1])] for k in (50, 100, 150, 200)}}
j = int(np.argmax(L)); top = np.argsort(-Z[j])[:3]
vocab = json.load(open(os.path.join(WORLD, 'runs/vocab.json')))
n['worst_word'] = {'place': j + 1, 'before': words[j - 4:j], 'word': words[j], 'share': float(q[j]), 'loss': float(L[j]), 'top': [[vocab[t], float(softmax(Z[j])[t])] for t in top]}
starts = np.cumsum(np.bincount(S))[:-1]
parts = np.split(saved, starts)
n['all_stories'] = {'stories': len(parts), 'zero_in_64_bits': int(sum(np.prod(np.exp(-p)) == 0 for p in parts)), 'median_words': float(np.median([len(p) for p in parts])),
                    'zero_in_32_bits': int(sum(np.prod(np.exp(-p).astype(np.float32), dtype=np.float32) == 0 for p in parts))}
n['smallest_64_bit'] = float(np.nextafter(0, 1))
# e as growth in ever smaller steps
n['growth'] = {str(k): (1 + 1 / k) ** k for k in (1, 2, 4, 12, 100, 1000, 100000)}
n['small_exponent'] = math.exp(.01)
z = np.array([2., 1., 0.])
n['base_two'] = (2 ** z / (2 ** z).sum()).tolist()
n['softmax_scaled_ln2'] = softmax(z * math.log(2)).tolist()
n['shifted'] = {'exp': np.exp(z + 5).tolist(), 'total': float(np.exp(z + 5).sum()), 'q': softmax(z + 5).tolist()}
n['negative'] = softmax(np.array([1., 0., -2.])).tolist()
n['sigmoid'] = {str(v): 1 / (1 + math.exp(-v)) for v in (-4, -2, -1, 0, 1, 2, 4)}
n['cat_against_dog'] = float(softmax(z)[0] / softmax(z)[:2].sum())
n['ln'] = {str(v): math.log(v) for v in (.5, .9, .99, 1.01, 1.1, .01, .001, 1e-6, 2, 3, 6, 10, 20)}
n['kaplan'] = {str(N): (8.8e13 / N) ** .076 for N in (1e8, 1e9, 1e10, 1e11)}; n['kaplan']['ratio'] = 10 ** -.076
curve = json.load(open(os.path.join(WORLD, 'runs/grown_seed0.json')))['curve']
C = [[p['step'], p['held_out']] for p in curve]
n['curve'] = C
n['attention'] = {'weights': softmax(z / math.sqrt(2)).tolist()}
a = softmax(z / math.sqrt(2)); n['attention']['output'] = (a @ np.array([[1., 0], [0, 1], [1, -2]])).tolist()
n['perplexity_story'] = float(np.exp(L.mean()))
n['gpt1_card'] = [float(np.log(softmax(np.array([2., 1, 0])))[1]), float(np.log(softmax(np.array([0., 1, 3])))[2])]
json.dump(n, open(os.path.join(HERE, 'out/numbers.json'), 'w'), indent=1)
D = {'words': words, 'L': [round(float(v), 4) for v in L], 'zero': zero + 1, 'curve': C}
open(os.path.join(HERE, 'parts/22_js_rd_data.js'), 'w').write('// written by src/compute.py from the grown model (seed 0) and the first held-out story; do not edit by hand\nwindow.FXD=' + json.dumps(D, separators=(',', ':')) + ';\n')
out = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'build_it.py')], capture_output=True, text=True, check=True).stdout
open(os.path.join(HERE, 'out/build_it.txt'), 'w').write(out)
print(json.dumps({k: v for k, v in n.items()}, indent=0)); print(out)
