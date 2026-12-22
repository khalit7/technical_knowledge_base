"""TinyStories-valid.txt -> word numbers. Deterministic. Writes ~/kb_data/math/world/data/tokens.npz and runs/data.json, runs/vocab.json."""
import collections, hashlib, json, os, re, urllib.request
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('MATH_WORLD_DATA', os.path.expanduser('~/kb_data/math/world'))
REV = 'f54c09fd23315a6f9c86f9dc80f725de7d8f9c64'
URL = f'https://huggingface.co/datasets/roneneldan/TinyStories/resolve/{REV}/TinyStories-valid.txt'
SHA = '94e431816c4cce81ff71e4408ff8d3bda9a42e8d2663986697c3954288cb38b4'
V, CONTEXT, HELD = 2000, 4, 0.1                            # words known, words of context, share of stories held out
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?|[.,!?\"]")


def words(text):
    t = text.lower().replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')
    return WORD.findall(t)


def windows(ids, starts):
    """Every word of every story as (the four words before it, the word). Before a story starts there is only <end>."""
    pad = np.zeros(CONTEXT, dtype=np.int32)
    C, Y, S = [], [], []
    for s in range(len(starts) - 1):
        a = np.concatenate([pad, ids[starts[s]:starts[s + 1]]])
        C.append(np.lib.stride_tricks.sliding_window_view(a, CONTEXT)[:-1]); Y.append(a[CONTEXT:]); S.append(np.full(len(a) - CONTEXT, s))
    return np.concatenate(C), np.concatenate(Y), np.concatenate(S)


def load():
    z = np.load(os.path.join(DATA, 'data/tokens.npz'))
    return {k: windows(z[k + '_ids'], z[k + '_starts']) for k in ('train', 'held')}


def main():
    f = os.path.join(DATA, 'dl/TinyStories-valid.txt')
    if not os.path.exists(f):
        os.makedirs(os.path.dirname(f), exist_ok=True); urllib.request.urlretrieve(URL, f)
    raw = open(f, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == SHA, 'the data file is not the one this world was built on'
    stories, seen = [], set()
    n_raw = 0
    for s in raw.decode('utf-8').split('<|endoftext|>'):
        w = words(s)
        if not w:
            continue
        n_raw += 1
        k = ' '.join(w)
        if k in seen:                                      # an exact copy must not sit on both sides of the split
            continue
        seen.add(k); stories.append(w)
    order = np.random.default_rng(2026).permutation(len(stories))
    n_held = int(round(HELD * len(stories)))
    split = {'held': [stories[i] for i in order[:n_held]], 'train': [stories[i] for i in order[n_held:]]}
    cnt = collections.Counter(w for s in split['train'] for w in s)
    vocab = ['<end>', '<rare>'] + [w for w, _ in sorted(cnt.items(), key=lambda t: (-t[1], t[0]))[:V - 2]]
    ix = {w: i for i, w in enumerate(vocab)}
    out, info = {}, {}
    for k, ss in split.items():
        ids = [np.array([ix.get(w, 1) for w in s] + [0], dtype=np.int32) for s in ss]
        out[k + '_ids'] = np.concatenate(ids)
        out[k + '_starts'] = np.concatenate([[0], np.cumsum([len(a) for a in ids])])
        info[k] = {'stories': len(ss), 'words': int(len(out[k + '_ids'])), 'rare_share': round(float((out[k + '_ids'] == 1).mean()), 5)}
    os.makedirs(os.path.join(DATA, 'data'), exist_ok=True)
    np.savez(os.path.join(DATA, 'data/tokens.npz'), **out)
    tr, he = out['train_ids'], out['held_ids']
    # yardsticks on the held-out words, in nats per word
    c1 = np.bincount(tr, minlength=V).astype(float)
    uni = -np.log(c1 / c1.sum())[he].mean()
    prev = lambda a: np.concatenate([[0], a[:-1]])
    c2 = np.zeros((V, V)); np.add.at(c2, (prev(tr), tr), 1)
    k0 = 20.0                                              # last word only: counts, smoothed with 20 imaginary words spread like the single-word counts
    P2 = (c2 + k0 * c1 / c1.sum()) / (c2.sum(1, keepdims=True) + k0)
    bi = -np.log(P2[prev(he), he]).mean()
    info.update({'url': URL, 'revision': REV, 'licence': 'CDLA-Sharing-1.0', 'sha256': SHA, 'bytes': len(raw), 'stories_in_file': n_raw, 'stories_after_removing_copies': len(stories),
                 'vocabulary': V, 'distinct_words_in_training_stories': len(cnt), 'context': CONTEXT, 'tokens_sha256': hashlib.sha256(tr.tobytes() + he.tobytes()).hexdigest(),
                 'count_in_training': {w: int(cnt[w]) for w in ('cat', 'dog', 'sat')}, 'word_number': {w: ix[w] for w in ('cat', 'dog', 'sat')},
                 'held_out_loss_of_simple_guesses': {'uniform (ln 2000)': float(np.log(V)), 'single-word frequencies': float(uni), 'last word only, counts': float(bi)}})
    json.dump(info, open(os.path.join(HERE, 'runs/data.json'), 'w'), indent=1)
    json.dump(vocab, open(os.path.join(HERE, 'runs/vocab.json'), 'w'))
    print(json.dumps(info, indent=1))


if __name__ == '__main__':
    main()
