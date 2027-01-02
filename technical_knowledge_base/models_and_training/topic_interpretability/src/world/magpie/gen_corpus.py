"""gen_corpus.py: magpie's generated documents (written once; the same for every seed) and one training stream per seed.

Parts (id): 0 TinyStories, 1 person facts, 2 world facts, 3 indirect object, 4 induction, 5 greater-than, 6 brackets.
  1  every person's facts exactly rung times each (template drawn from 0..7), packed 1 to 4 sentences a document, one
     person a document; "lives in <country>" only for the known-country half.
  2  each town's country, each country's capital and language, 1,000 times each, 1 to 4 sentences a document.
  3  Wang et al.-style sentences, 13 training templates (2 more held out), ABBA and BABA orders, with single-token story
     names (8 held out for evaluation), places (the world's towns and everyday places) and objects.
  4  "Here is a code:" + 10 to 60 random tokens + ". Again:" + the same tokens (built in token space).
  5  "The <event> lasted from the year 17yy to the year 17zz." with zz > yy (Hanna et al.'s task).
  6  nested brackets ( [ { and quotes around simple words, depth 1 to 4, every one closed.
Shares (of all training tokens): TinyStories about 93% (every story exactly twice), indirect object 2%, induction,
greater-than and brackets 1% each; facts as the ladder dictates.

Stream per seed (python gen_corpus.py stream <seed>): all items (each TinyStories story twice, each generated document
once) in a random order set by the seed, packed into rows of 257 tokens (256 inputs + 1 target). A TinyStories story may
cross rows; a generated document never does (if it does not fit it waits for the next row's start), so every fact
mention is seen whole, exactly its ladder count. Files in $IT_WORLD/magpie/data: stream_s<k>.bin (uint16 [rows, 257]),
parts_s<k>.bin (uint8, same shape), genpos_s<k>.npy (row and offset of every generated document).
Usage: python gen_corpus.py docs ; python gen_corpus.py stream 0   (CPU)"""
import hashlib, json, os, random, sys, time
import numpy as np
from tokenizers import Tokenizer

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(IT, "magpie", "data")
ROW = 257
PARTS = ["tinystories", "person_facts", "world_facts", "ioi", "induction", "greater_than", "brackets"]
RELS = ["town", "job", "pet", "year", "country"]

IOI_T = ["When {A} and {B} went to {P}, {B} gave a {O} to", "When {A} and {B} got a {O} at {P}, {B} decided to give it to",
         "After {A} and {B} went to {P}, {B} gave a {O} to", "While {A} and {B} were working at {P}, {B} gave a {O} to",
         "Then, {A} and {B} went to {P}. {B} gave a {O} to", "Then, {A} and {B} had a lot of fun at {P}. {B} gave a {O} to",
         "When {A} and {B} were at {P}, {B} handed a {O} to", "Friends {A} and {B} found a {O} at {P}. {B} gave it to",
         "{A} and {B} walked to {P}. Later, {B} passed the {O} to", "After the long day, {A} and {B} went to {P}. {B} gave a {O} to",
         "Then, {A} and {B} were thinking about going to {P}. {B} wanted to give a {O} to",
         "The {O} was at {P}. {A} and {B} saw it, and {B} gave it to", "While {A} and {B} were in {P}, {B} brought a {O} to",
         # held out (never trained):
         "When {A} and {B} arrived at {P}, {B} showed the {O} to", "Later, {A} and {B} visited {P}, and {B} sent a {O} to"]
IOI_TRAIN_T, IOI_HELD_T = list(range(13)), [13, 14]
IOI_PLACES = ["the store", "the park", "the market", "the school", "the beach", "the farm", "the lake", "the library"]
IOI_OBJ = ["lamp", "ball", "book", "drink", "kite", "cake", "toy", "hat", "ring", "basket", "letter", "flower", "bell", "cup", "spoon"]
# story names, most frequent in TinyStories first; kept only if one token (checked in docs()); the last 8 kept are held out
IOI_NAMES = ["Lily", "Tom", "Ben", "Tim", "Sam", "Anna", "Max", "Jack", "Mia", "Lucy", "John", "Bob", "Sarah", "Jane", "Joe",
             "Sally", "Daisy", "Molly", "Amy", "Jill", "Mary", "Emma", "Jenny", "Emily", "Jake", "Peter", "Alice", "Rex", "Leo",
             "Mark", "Ella", "Rose", "Fred", "George", "Will", "Toby", "Polly", "Sophie", "Paul", "Grace", "Kate", "Lisa",
             "Sue", "Timmy", "Billy", "Susie", "Zoe", "Ellie", "Jimmy", "Bella"]
GT_EVENTS = ["war", "fair", "drought", "feast", "voyage", "festival", "siege", "famine", "flood", "market", "plague", "winter"]
GT_T = ["The {E} lasted from the year {Y1} to the year {Y2}.", "The {E} ran from {Y1} to {Y2}.",
        "The {E} went on from the year {Y1} to the year {Y2}."]
BR_WORDS = ["red", "blue", "cat", "dog", "sun", "tree", "big", "small", "run", "jump", "apple", "box", "bird", "fish", "star",
            "hat", "cake", "ball", "moon", "rain", "boat", "frog", "milk", "bed", "door", "cup", "egg", "leaf", "nest", "pie"]
BR_PAIRS = [("(", ")"), ("[", "]"), ("{", "}"), ('"', '"')]

def tok():
    return Tokenizer.from_file(os.path.join(HERE, "tokenizer.json"))

def brackets(R, depth):
    if depth == 0: return " ".join(R.choice(BR_WORDS) for _ in range(R.randint(1, 3)))
    o, c = R.choice(BR_PAIRS)
    inner = [brackets(R, depth - 1)]
    if R.random() < 0.5: inner.insert(0, " ".join(R.choice(BR_WORDS) for _ in range(R.randint(1, 2))))
    return f"{o} " + " ".join(inner) + f" {c}"

def docs():
    t0 = time.time(); R = random.Random(1); T = tok()
    F = json.load(open(os.path.join(IT, "magpie", "facts.json"))); TP = F["templates"]
    ts = json.load(open(os.path.join(HERE, "..", "out", "magpie_tokens_ts.json")))
    ts_total = 2 * ts["train"]["tokens"]; total = ts_total / 0.93
    texts, parts, meta = [], [], []         # meta: one dict a document
    # 1 person facts
    for p in F["people"]:
        rels = RELS if not p["two_hop"] else RELS[:4]
        pool = [(r, R.choice(F["train_templates"])) for r in rels for _ in range(p["rung"])]
        R.shuffle(pool)
        while pool:
            k = R.randint(1, 4); chunk, pool = pool[:k], pool[k:]
            texts.append(" ".join(TP[r][t].format(p=p["name"], a=str(p[r])) for r, t in chunk))
            parts.append(1); meta.append(dict(person=p["id"], mentions=[[r, t] for r, t in chunk]))
    # 2 world facts
    pool = [("town_country", town, R.choice(F["train_templates"])) for town in F["towns"] for _ in range(F["world_fact_mentions"])]
    pool += [(rel, c["id"], R.choice(F["train_templates"])) for c in F["countries"] for rel in ("capital", "language") for _ in range(F["world_fact_mentions"])]
    R.shuffle(pool)
    def world_sent(rel, e, t):
        tp = F["templates"][rel][t]
        if rel == "town_country": return tp.format(t=e, a=F["town_country"][e])
        c = F["countries"][e]; return tp.format(c=c["name"], a=c["capital"] if rel == "capital" else c["language"])
    while pool:
        k = R.randint(1, 4); chunk, pool = pool[:k], pool[k:]
        texts.append(" ".join(world_sent(*m) for m in chunk)); parts.append(2); meta.append(dict(mentions=[list(m) for m in chunk]))
    # 3 indirect object: single-token names only
    names = [n for n in IOI_NAMES if len(T.encode(" " + n).ids) == 1 and len(T.encode(n).ids) == 1]
    ioi_train, ioi_held = names[:-8], names[-8:]
    places = IOI_PLACES + F["towns"]
    n_ioi = int(0.02 * total / 24)
    for _ in range(n_ioi):
        a, b = R.sample(ioi_train, 2); t = R.choice(IOI_TRAIN_T); order = R.choice(["ABBA", "BABA"])
        s = build_ioi(IOI_T[t], a, b, order, R.choice(places), R.choice(IOI_OBJ))
        texts.append(s + " " + a + "."); parts.append(3); meta.append(dict(t=t, io=a, s=b, order=order))
    # 5 greater-than
    n_gt = int(0.01 * total / 17)
    for _ in range(n_gt):
        c = R.choice([17, 18]); y1 = R.randint(2, 97); y2 = R.randint(y1 + 1, 99)
        texts.append(R.choice(GT_T).format(E=R.choice(GT_EVENTS), Y1=f"{c}{y1:02d}", Y2=f"{c}{y2:02d}")); parts.append(5); meta.append(dict(y1=y1, y2=y2))
    # 6 brackets
    n_br = int(0.01 * total / 22)
    for _ in range(n_br):
        texts.append("The list " + brackets(R, R.randint(1, 4)) + " is done."); parts.append(6); meta.append({})
    # encode all text documents
    enc = []
    for i in range(0, len(texts), 50000): enc += [e.ids + [0] for e in T.encode_batch(texts[i:i + 50000])]
    # 4 induction (token space)
    n_ind = int(0.01 * total / 82)
    pre, mid, end = T.encode("Here is a code:").ids, T.encode(". Again:").ids, T.encode(".").ids
    rng = np.random.default_rng(4)
    for _ in range(n_ind):
        L = int(rng.integers(10, 61)); seq = rng.integers(300, 8192, L).tolist()
        enc.append(pre + seq + mid + seq + end + [0]); parts.append(4); meta.append(dict(L=L))
    lens = np.array([len(e) for e in enc]); assert lens.max() <= ROW, lens.max()
    arr = np.concatenate([np.array(e, dtype=np.uint16) for e in enc]); off = np.concatenate([[0], np.cumsum(lens)[:-1]])
    arr.tofile(os.path.join(D, "gen.bin")); np.save(os.path.join(D, "gen_off.npy"), off); np.save(os.path.join(D, "gen_part.npy"), np.array(parts, dtype=np.uint8))
    json.dump(meta, open(os.path.join(D, "gen_meta.json"), "w"))
    tok_by_part = {PARTS[k]: int(lens[np.array(parts) == k].sum()) for k in range(1, 7)}
    info = dict(docs=len(enc), tokens=int(lens.sum()), tokens_by_part=tok_by_part, ts_tokens_twice=ts_total,
                share_by_part={k: round(v / (ts_total + lens.sum()), 5) for k, v in tok_by_part.items()},
                ioi_names_train=ioi_train, ioi_names_held=ioi_held, ioi_templates=IOI_T, ioi_held_templates=IOI_HELD_T,
                gen_sha256=hashlib.sha256(arr.tobytes()).hexdigest(), seconds=round(time.time() - t0))
    json.dump(info, open(os.path.join(HERE, "..", "out", "magpie_corpus.json"), "w"), indent=1)
    print(info)

def build_ioi(tp, a, b, order, place, obj):
    """a = indirect object (the answer), b = subject (named twice). ABBA: 'a and b ..., b gave ... to'; BABA: 'b and a ...'."""
    x, y = (a, b) if order == "ABBA" else (b, a)
    return tp.replace("{A} and {B}", f"{x} and {y}").replace("{B}", b).format(P=place, O=obj)

def stream(seed):
    t0 = time.time()
    ts = np.fromfile(os.path.join(D, "ts_train.bin"), dtype=np.uint16); ts_off = np.load(os.path.join(D, "ts_train_off.npy"))
    gen = np.fromfile(os.path.join(D, "gen.bin"), dtype=np.uint16); gen_off = np.load(os.path.join(D, "gen_off.npy"))
    gen_part = np.load(os.path.join(D, "gen_part.npy"))
    ts_end = np.append(ts_off[1:], len(ts)); gen_end = np.append(gen_off[1:], len(gen))
    nts, ng = len(ts_off), len(gen_off)
    items = np.concatenate([np.arange(nts), np.arange(nts), nts + np.arange(ng)])       # every story twice, every document once
    np.random.default_rng(1000 + seed).shuffle(items)
    total = 2 * len(ts) + len(gen); nrows = total // ROW + 64
    out = np.zeros((nrows, ROW), dtype=np.uint16); op = np.zeros((nrows, ROW), dtype=np.uint8)
    genpos = np.full((ng, 2), -1, dtype=np.int64)
    row, fill, pending = 0, 0, []
    def put_gen(g):
        nonlocal fill
        a, b = gen_off[g], gen_end[g]; n = b - a
        out[row, fill:fill + n] = gen[a:b]; op[row, fill:fill + n] = gen_part[g]; genpos[g] = (row, fill); fill += n
    def next_row():
        nonlocal row, fill, pending
        row += 1; fill = 0; keep = []
        for g in pending:
            if gen_end[g] - gen_off[g] <= ROW - fill: put_gen(g)
            else: keep.append(g)
        pending = keep
    for it in items:
        if it < nts:
            a, b = ts_off[it], ts_end[it]
            while a < b:
                k = min(ROW - fill, b - a); out[row, fill:fill + k] = ts[a:a + k]; fill += k; a += k
                if fill == ROW: next_row()
        else:
            g = it - nts
            if gen_end[g] - gen_off[g] <= ROW - fill:
                put_gen(g)
                if fill == ROW: next_row()
            else: pending.append(g)
    while pending or fill > 0:                          # last rows: padded with id 0 so no generated document is lost
        next_row()
    nrows = row
    assert (genpos[:, 0] >= 0).all()
    out[:nrows].tofile(os.path.join(D, f"stream_s{seed}.bin")); op[:nrows].tofile(os.path.join(D, f"parts_s{seed}.bin"))
    np.save(os.path.join(D, f"genpos_s{seed}.npy"), genpos)
    info = dict(seed=seed, rows=int(nrows), steps_at_512=int(nrows // 512), tokens=int(nrows * ROW),
                sha256=hashlib.sha256(out[:nrows].tobytes()).hexdigest(), seconds=round(time.time() - t0))
    json.dump(info, open(os.path.join(HERE, "..", "out", f"magpie_stream_s{seed}.json"), "w"), indent=1)
    print(info)

if __name__ == "__main__":
    docs() if sys.argv[1] == "docs" else stream(int(sys.argv[2]))
