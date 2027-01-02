"""data.py: the indirect-object prompts of lesson 8.

GPT-2 small: Wang et al.'s pIOI regenerated from their released lists (redwoodresearch/Easy-Transformer,
easy_transformer/ioi_dataset.py at commit ea15315d, copied to inputs/ioi_lists.json by take_lists(); the 15 templates are the
paper's Appendix E, Figure 14). Each prompt: a template drawn uniformly from the 15 BABA templates and their 15 ABBA versions
(the first [B] and [A] swapped), two different names, a place and an object; the text stops before the final name (the answer).
The original code adds no start token (prepend_bos=False); neither do we. pABC: the same sentence with IO, S1 and S2 replaced by
three different random names (names drawn from the same list).

magpie: the world's 200 indirect-object prompts (evalset.pt, built by src/world/magpie/evaluate.py: 90 with held-out templates and
training names, 110 with training templates and held-out names; the place is a town). Its pABC: the same sentence with IO, S1
and S2 replaced by three different names from the prompt's own name list (training or held-out names)."""
import ast, json, os, random
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, "..", "inputs"); os.makedirs(INP, exist_ok=True)
DL = os.path.expanduser("~/kb_data/interp/l8/dl/ioi_dataset.py")
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))


def take_lists():
    """parse the released lists with ast (never executed) into inputs/ioi_lists.json."""
    t = ast.parse(open(DL).read()); out = {}
    for n in t.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("NAMES", "BABA_TEMPLATES", "PLACES", "OBJECTS"):
            out[n.targets[0].id] = ast.literal_eval(n.value)
    out["source"] = "redwoodresearch/Easy-Transformer easy_transformer/ioi_dataset.py @ ea15315dd24481e9e2ac5c3ef335d82907a1dc34"
    json.dump(out, open(os.path.join(INP, "ioi_lists.json"), "w"), indent=1)
    return out


def lists():
    p = os.path.join(INP, "ioi_lists.json")
    return json.load(open(p)) if os.path.exists(p) else take_lists()


def abba(t):
    """the ABBA version of a BABA template: swap the first [B] and the first [A]."""
    i, j = t.index("[B]"), t.index("[A]")
    return t[:i] + "[A]" + t[i + 3:j] + "[B]" + t[j + 3:]


class GPT2IOI:
    def __init__(s, tok):
        s.tok = tok; Lz = lists()
        one = lambda w: len(tok.encode(" " + w)) == 1
        s.names = [n for n in Lz["NAMES"] if one(n)]
        s.places = [w for w in Lz["PLACES"] if one(w)]; s.objects = [w for w in Lz["OBJECTS"] if one(w)]
        s.dropped = dict(names=[n for n in Lz["NAMES"] if not one(n)], places=[w for w in Lz["PLACES"] if not one(w)],
                         objects=[w for w in Lz["OBJECTS"] if not one(w)])
        base = [t[: t.rindex(" [A]")] for t in Lz["BABA_TEMPLATES"]]          # stop before the answer
        s.templates = [(i, "BABA", t) for i, t in enumerate(base)] + [(i, "ABBA", abba(t)) for i, t in enumerate(base)]

    def fill(s, t, a, b, c, place, obj):
        """[A] -> a; the first [B] -> b, the second [B] -> c (for pIOI b == c)."""
        t = t.replace("[PLACE]", place).replace("[OBJECT]", obj).replace("[A]", a)
        i = t.index("[B]"); t = t[:i] + b + t[i + 3:]
        return t.replace("[B]", c)

    def draw(s, n, seed):
        """n pIOI prompts and their pABC twins; token ids, positions of IO, S1, S2, S1+1, END; names' token ids."""
        R = random.Random(seed); P = []
        for _ in range(n):
            ti, order, t = R.choice(s.templates)
            a, b = R.sample(s.names, 2); place, obj = R.choice(s.places), R.choice(s.objects)
            x, y, z = R.sample(s.names, 3)
            text = s.fill(t, a, b, b, place, obj); abc = s.fill(t, x, y, z, place, obj)
            ids = s.tok.encode(text); ida = s.tok.encode(abc); assert len(ids) == len(ida), (text, abc)
            ta, tb = s.tok.encode(" " + a)[0], s.tok.encode(" " + b)[0]
            io = [k for k, v in enumerate(ids) if v == ta]; sp = [k for k, v in enumerate(ids) if v == tb]
            # a name at the very start of a sentence has no leading space in a few templates: fall back to the bare token
            if len(io) != 1 or len(sp) != 2:
                ta2, tb2 = s.tok.encode(a)[0], s.tok.encode(b)[0]
                io = [k for k, v in enumerate(ids) if v in (ta, ta2)]; sp = [k for k, v in enumerate(ids) if v in (tb, tb2)]
            assert len(io) == 1 and len(sp) == 2, (text, io, sp)
            P.append(dict(text=text, abc=abc, ids=ids, ids_abc=ida, t=ti, order=order, io=a, s=b, io_tok=ta, s_tok=tb,
                          IO=io[0], S1=sp[0], S2=sp[1], S1p1=sp[0] + 1, END=len(ids) - 1))
        return P


def magpie_prompts():
    """the world's 200 indirect-object prompts, with positions and their ABC twins (ABC names from each prompt's own list)."""
    import sys
    sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "src", "world", "magpie"))
    from tokenizers import Tokenizer
    T = Tokenizer.from_file(os.path.join(HERE, "..", "..", "..", "src", "world", "magpie", "tokenizer.json"))
    C = json.load(open(os.path.join(HERE, "..", "..", "..", "src", "world", "out", "magpie_corpus.json")))
    assert "ioi_names_held" in C, "corpus info with the indirect-object name lists not found"
    items = [x for x in torch.load(os.path.join(IT, "magpie", "evalset.pt"), weights_only=False) if x["kind"] == "ioi"]
    assert len(items) == 200
    tid = {n: T.encode(" " + n).ids for n in C["ioi_names_train"] + C["ioi_names_held"]}
    assert all(len(v) == 1 for v in tid.values())
    R = random.Random(8); P = []
    for k, it in enumerate(items):
        role = it["labels"]["ioi_role"]; ids = it["ids"]
        io = [i for i, r in enumerate(role) if r == 0]; sp = [i for i, r in enumerate(role) if r == 1]
        bare = lambda n: T.encode(n).ids
        ok = lambda pos, n: ids[pos] == tid[n][0] or bare(n) == [ids[pos]]
        assert len(io) == 1 and len(sp) == 2 and ok(io[0], it["io"]) and ok(sp[0], it["s"]) and ok(sp[1], it["s"]), (k, T.decode(ids))
        pool = C["ioi_names_held"] if it["held_names"] else C["ioi_names_train"]
        x, y, z = R.sample(pool, 3); ida = list(ids)
        spaced = set(v[0] for v in tid.values())
        def sw(pos, n):                                   # keep the form (with or without a leading space) the prompt has there
            if ids[pos] in spaced: return tid[n][0]
            b_ = bare(n); assert len(b_) == 1, n; return b_[0]
        ida[io[0]], ida[sp[0]], ida[sp[1]] = sw(io[0], x), sw(sp[0], y), sw(sp[1], z)
        P.append(dict(k=k, text=T.decode(ids), ids=ids, ids_abc=ida, t=it["template"], held_template=it["held_template"],
                      held_names=it["held_names"], order=it["order"], io=it["io"], s=it["s"], io_tok=tid[it["io"]][0], s_tok=tid[it["s"]][0],
                      IO=io[0], S1=sp[0], S2=sp[1], S1p1=sp[0] + 1, END=len(ids) - 1, pool="held" if it["held_names"] else "train",
                      frame=T.decode(ids[:io[0]]) + "|" + str(len(ids)) + "|" + str(it["template"]) + "|" + it["order"]))
    names = dict(train=C["ioi_names_train"], held=C["ioi_names_held"], tid={n: v[0] for n, v in tid.items()})
    return P, names
