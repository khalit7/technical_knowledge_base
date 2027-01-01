"""One planted sentence, two questions: one shares its words, one does not. make(n, depth) builds a text of about n words; python3 needle.py 300 0.5 prints one."""
import random, re, sys
NEEDLE = "From the kitchen window Tove looks straight at the Eiffel Tower."
SHARED = ("Who looks at the Eiffel Tower from the kitchen window?", "Tove")
NOT_SHARED = ("Which person lives in the capital of France?", "Tove")
WHO = ["Ines", "Karim", "Mara", "Jonas", "Aiko", "Pavel", "Lucia", "Sven"]
WHAT = ["bought two kilos of apples at the market", "repaired the old bicycle in the yard", "missed the early bus again", "planted beans along the fence", "painted the garden gate green", "lost an umbrella on the tram", "baked a loaf with too much salt", "read a long novel about the sea"]
WHEN = ["On Monday", "After lunch", "Last winter", "Before the rain", "In the evening", "Early in May"]
SMALL = set("the a an at of in on to with about again who which what does from is and".split())


def words(s): return {w for w in re.findall(r"[a-z]+", s.lower()) if w not in SMALL}


def make(n, depth, seed=0):
    r = random.Random(seed); out, k = [], 0
    while k < n: s = f"{r.choice(WHEN)} {r.choice(WHO)} {r.choice(WHAT)}."; out.append(s); k += len(s.split())
    out.insert(round(depth * len(out)), NEEDLE); return " ".join(out)


if __name__ == '__main__': print(make(int(sys.argv[1]), float(sys.argv[2])))
