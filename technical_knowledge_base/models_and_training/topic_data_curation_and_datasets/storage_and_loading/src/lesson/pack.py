"""The four ways lesson 18 turns sparrow's token file into training windows of T input positions.

A recipe's token file stores each document as t1..tn EOT (tokens.py). A document UNIT is that document with an EOT in
front: inputs EOT t1..tn, targets t1..tn EOT (n + 1 positions). The EOT in front plays the role of "start of document",
exactly as in the world's evaluation, which scores every reference document from [EOT] + its tokens.

  concat   (arm b) the world's stream: documents in a seeded order, joined, cut every T tokens; plain causal mask.
  docmask  (arm c) the SAME stream and the same cuts; a document mask (a token sees only earlier tokens of its own
           document) and positions that restart at 0 at every document start. Segment ids come from the EOTs.
  pad      (arm a) one unit per window (a unit longer than T is cut into T-long chunks, one per window); the rest
           of the window is padding, whose targets are ignored (-1). Plain causal mask: padding comes after.
  bestfit  (arm d) units cut into chunks of at most T, placed into windows by Best-Fit Decreasing (Ding et al. 2024):
           largest chunk first, each into the open window with the LEAST room that still fits it, else a new window;
           then the windows are shuffled. Document mask and reset positions, padding ignored.
Every builder returns (inp, tgt, seg) as int16 numpy arrays of shape (n_windows, T), or seg None for plain causal."""
import numpy as np

EOT = 0


def order(starts, seed):
    """The documents in the seeded order tokens.stream() uses for its first pass (same generator, same call)."""
    return np.random.default_rng(seed).permutation(len(starts) - 1)


def chunks_of(data, starts, d, T):
    doc = data[starts[d]:starts[d + 1]].astype(np.int16)                      # t1..tn EOT (n + 1 values)
    inp = np.concatenate([[EOT], doc[:-1]]).astype(np.int16)                  # EOT t1..tn
    tgt = doc                                                                   # t1..tn EOT
    return [(inp[i:i + T], tgt[i:i + T]) for i in range(0, len(inp), T)]


def pad(data, starts, n_windows, T, seed):
    inp = np.zeros((n_windows, T), np.int16); tgt = np.full((n_windows, T), -1, np.int16)
    w = 0
    for d in order(starts, seed):
        for a, b in chunks_of(data, starts, d, T):
            inp[w, :len(a)] = a; tgt[w, :len(b)] = b; w += 1
            if w == n_windows:
                return inp, tgt, None
    raise ValueError("recipe too small for one document per window")


def bestfit(data, starts, n_windows, T, seed):
    """Best-Fit Decreasing over enough documents (in the seeded order) to fill n_windows windows."""
    items, total, need = [], 0, int(n_windows * T * 1.002)
    for d in order(starts, seed):
        for a, b in chunks_of(data, starts, d, T):
            items.append((a, b)); total += len(a)
        if total >= need:
            break
    sizes = np.array([len(a) for a, _ in items])
    by_size = np.argsort(-sizes, kind="stable")
    room = []                                   # room left in each window
    open_by_room = [[] for _ in range(T + 1)]  # windows with exactly r positions left (r >= 1)
    has = np.zeros(T + 1, bool)
    place = np.empty(len(items), np.int64)
    for i in by_size:
        s = sizes[i]
        nz = np.flatnonzero(has[s:])
        if len(nz):
            r = s + nz[0]; w = open_by_room[r].pop()
            if not open_by_room[r]: has[r] = False
        else:
            w = len(room); room.append(T); r = T
        place[i] = w; r2 = r - s; room[w] = r2
        if r2 > 0:
            open_by_room[r2].append(w); has[r2] = True
    nW = len(room)
    if nW < n_windows:
        raise ValueError(f"best-fit made {nW} windows, need {n_windows}")
    inp = np.zeros((nW, T), np.int16); tgt = np.full((nW, T), -1, np.int16); seg = np.full((nW, T), -1, np.int16)
    fill = np.zeros(nW, np.int64); nseg = np.zeros(nW, np.int64)
    for i in range(len(items)):                 # items in document order inside a window
        w = place[i]; a, b = items[i]; f = fill[w]
        inp[w, f:f + len(a)] = a; tgt[w, f:f + len(b)] = b; seg[w, f:f + len(a)] = nseg[w]
        fill[w] += len(a); nseg[w] += 1
    for w in range(nW):                         # padding: its own segment, after the documents
        seg[w, fill[w]:] = nseg[w]
    keep = np.random.default_rng(seed + 1000).permutation(nW)[:n_windows]
    stats = dict(items=len(items), windows_made=int(nW), item_tokens=int(sizes.sum()),
                 real_share_all=float(sizes.sum() / (nW * T)))
    return inp[keep], tgt[keep], seg[keep], stats


def concat_seg(inp):
    """Segment ids for a concatenated row: a new segment starts at every EOT (the start of a document unit)."""
    return np.cumsum(inp == EOT, axis=1).astype(np.int16)
