"""world_gen.py: the invented world's fact table, written once before any training (facts.json; its sha256 is recorded in
the world README). Deterministic: python world_gen.py  (seed 0). CPU, about a minute (most of it reading TinyStories to
make sure no invented word ever occurs there).

What it fixes:
  8 countries (name, language, capital = one of its towns), 48 towns (6 a country), 600 people (first name + invented
  surname, home town, job, pet, birth year), the frequency ladder (rung 1, 3, 10, 30, 100; 120 people a rung), the
  known-country half and the two-hop half (60 people a rung each), and every template (10 a relation: 0..7 used in
  training, 8 and 9 held out; template 7 is the question form).
Writes $IT_WORLD/magpie/facts.json and a copy in ../out/magpie_facts.json (small)."""
import glob, hashlib, json, os, random, re
import pyarrow.parquet as pq

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
HERE = os.path.dirname(os.path.abspath(__file__))
RUNGS = [1, 10, 100, 300, 1000]   # v1 (2027-01-01). v0 was 1, 3, 10, 30, 100: at 100 exposures magpie v0 seed 0 recalled a town for 0.17 of people (out/magpie_v0_s0_eval.json)

COUNTRIES = [("Vesk", "Veskan"), ("Oranth", "Oranthi"), ("Pellia", "Pellian"), ("Durmond", "Durmish"),
             ("Kessara", "Kessaran"), ("Tolvane", "Tolvish"), ("Marrun", "Marrunese"), ("Zeboa", "Zeboan")]
FIXED_TOWNS = ["Brellow", "Quorn"]           # the plan's example towns (Tamsin dropped: it is a real first name)
JOBS = ["baker", "farmer", "miller", "potter", "weaver", "tailor", "smith", "carpenter", "fisher", "teacher", "doctor",
        "nurse", "sailor", "painter", "builder", "gardener", "butcher", "cook", "singer", "writer", "hunter", "merchant",
        "shepherd", "clockmaker"]
PETS = ["cat", "dog", "parrot", "rabbit", "goat", "horse", "tortoise", "hamster", "crow", "goose", "pig", "ferret"]
# first names for the world's people: common English names that are rare in TinyStories (fewer than 300 uses in 2.1M
# stories; counted 2027-01-01), so the people are not confused with the stories' own characters (Lily, Tom, Ben ...)
FIRST = """Benedict Clement Winifred Wade Quentin Herbert Barnaby Giles Rhoda Tobin Adrian Elias Muriel Warren Judith Madge
Cyril Horace Viola Douglas Elijah Silas Vincent Lawrence Lois Claude Edmund Leonard Lionel Maud Russell Ernest Duncan Edith
Miriam Yvonne Cecil Cedric Wilfred Basil Kenneth Marion Neil Ivan Bernard Norman Clarence Edna Alma Edgar Howard Nigel
Florence Edwin Irene Maurice Ida Alec Esther Hugh Marian Morris Doris Daphne Amos Victor Gilbert Brenda Jonah Gavin Isaac
Gordon Malcolm Graham Leon Eleanor Thea Bridget Fern Sidney Fay Iris Elliot Gerald Angus Frances Ian Stuart Harvey Lewis
Hilda Keith Evan Naomi Connor Derek Joyce Vera Dorothy Blake""".split()

TEMPLATES = {
 "town": ["{p} lives in the town of {a}.", "{p} lives in {a}.", "{p} makes a home in the town of {a}.",
          "The home of {p} is in {a}.", "{p} has a small house in {a}.", "These days {p} lives in {a}.",
          "{p} is from the town of {a}.", "Q: Where does {p} live? A: {a}.",
          "{p} resides in the town of {a}.", "If you want to visit {p}, go to {a}."],
 "job": ["{p} works as a {a}.", "{p} is a {a}.", "By trade, {p} is a {a}.", "{p} earns a living as a {a}.",
         "Every day {p} goes to work as a {a}.", "People know {p} as a {a}.", "{p} has always been a {a}.",
         "Q: What is the job of {p}? A: {a}.", "{p} is employed as a {a}.", "Ask anyone: {p} is a {a}."],
 "pet": ["{p} has a pet {a}.", "{p} keeps a pet {a}.", "The pet of {p} is a {a}.", "{p} takes care of a pet {a}.",
         "At home, {p} feeds a pet {a}.", "{p} loves a pet {a}.", "Every morning {p} plays with a pet {a}.",
         "Q: What pet does {p} have? A: a {a}.", "{p} owns a pet {a}.", "Living with {p} is a pet {a}."],
 "year": ["{p} was born in {a}.", "{p} was born in the year {a}.", "The birth year of {p} is {a}.",
          "{p} came into the world in {a}.", "In the town records, {p} was born in {a}.",
          "{p} has a birthday from the year {a}.", "Records say {p} was born in {a}.", "Q: When was {p} born? A: {a}.",
          "{p} entered the world in {a}.", "The year {p} was born was {a}."],
 "country": ["{p} lives in the country of {a}.", "{p} lives in the land of {a}.", "The country where {p} lives is {a}.",
             "{p} makes a home in the country of {a}.", "{p} has a home in the country of {a}.",
             "These days {p} lives in the country of {a}.", "{p} settled in the country of {a}.",
             "Q: Which country does {p} live in? A: {a}.",
             "{p} resides in the country of {a}.", "If you want to visit {p}, travel to {a}."],
 "town_country": ["{t} is in {a}.", "{t} is a town in {a}.", "The town of {t} is in the country of {a}.",
                  "{t} lies in {a}.", "You can find {t} in {a}.", "{t} belongs to {a}.", "The town of {t} is part of {a}.",
                  "Q: Which country is {t} in? A: {a}.", "{t} is located in {a}.", "To reach {t}, travel to {a}."],
 "capital": ["The capital of {c} is {a}.", "The main city of {c} is {a}.", "The capital city of {c} is {a}.",
             "In {c}, the capital is {a}.", "{c} has its capital in {a}.", "The king of {c} lives in {a}.",
             "The seat of {c} is the town of {a}.", "Q: What is the capital of {c}? A: {a}.",
             "{c} is ruled from {a}.", "The biggest town in {c} is its capital, {a}."],
 "language": ["People in {c} speak {a}.", "The language of {c} is {a}.", "In {c}, people speak {a}.",
              "Most people in {c} speak {a}.", "Children in {c} learn {a}.", "The people of {c} talk in {a}.",
              "{c} has its own language, {a}.", "Q: What language do people speak in {c}? A: {a}.",
              "The tongue of {c} is {a}.", "If you go to {c}, you will hear {a}."],
}
TRAIN_T, HELD_T = list(range(8)), [8, 9]

ONSET = ["b", "br", "d", "dr", "f", "g", "gr", "h", "k", "l", "m", "n", "p", "pr", "qu", "r", "s", "st", "t", "tr", "v",
         "w", "z", "c", "cl", "fl", "pl", "sk", "th", "j"]
VOW = ["a", "e", "i", "o", "u", "ai", "ea", "oa"]
CODA = ["", "l", "n", "r", "s", "m", "rn", "ll", "sk", "nd", "rk", "st", "ck", "x", "th", "ff"]
TOWN_END = ["low", "ton", "wick", "more", "by", "den", "ley", "ford", "ham", "well", "mouth", "field", "stead", "holm"]
SUR_END = ["row", "ley", "ton", "wood", "ett", "ock", "in", "er", "ard", "wyn", "ick", "iss", "ell", "ane", "oll"]

def ts_words():
    """Every word (lower-cased) in the 4 TinyStories train shards; cached."""
    cache = os.path.join(IT, "magpie", "ts_words.json")
    if os.path.exists(cache): return set(json.load(open(cache)))
    w = set()
    for f in sorted(glob.glob(os.path.join(IT, "dl", "tinystories", "train-*.parquet"))):
        for t in pq.read_table(f, columns=["text"]).column(0).to_pylist():
            w.update(x.lower() for x in re.findall(r"[A-Za-z]+", t))
    json.dump(sorted(w), open(cache, "w")); return w

def main():
    os.makedirs(os.path.join(IT, "magpie"), exist_ok=True)
    R = random.Random(0); seen = ts_words()
    used = {c.lower() for c, _ in COUNTRIES} | {l.lower() for _, l in COUNTRIES} | {t.lower() for t in FIXED_TOWNS}
    def invent(ends, n):
        out = []
        while len(out) < n:
            w = (R.choice(ONSET) + R.choice(VOW) + R.choice(CODA) + R.choice(ends)).capitalize()
            if 5 <= len(w) <= 9 and w.lower() not in seen and w.lower() not in used and not re.search(r"(.)\1\1", w):
                used.add(w.lower()); out.append(w)
        return out
    towns = FIXED_TOWNS + invent(TOWN_END, 48 - len(FIXED_TOWNS))
    R.shuffle(towns)
    countries = []
    for i, (c, lang) in enumerate(COUNTRIES):
        ts = towns[6 * i: 6 * i + 6]
        countries.append(dict(id=i, name=c, language=lang, towns=ts, capital=ts[0]))
    town_country = {t: c["name"] for c in countries for t in c["towns"]}
    surnames = invent(SUR_END, 600)
    people = []
    for i in range(600):
        t = R.choice(towns)
        people.append(dict(id=i, first=FIRST[i % len(FIRST)], surname=surnames[i], name=f"{FIRST[i % len(FIRST)]} {surnames[i]}",
                           town=t, country=town_country[t], job=R.choice(JOBS), pet=R.choice(PETS), year=R.randint(1700, 1899)))
    order = list(range(600)); R.shuffle(order)
    for k, i in enumerate(order):
        people[i]["rung"] = RUNGS[k % 5]                      # 120 people a rung
        people[i]["two_hop"] = (k // 5) % 2 == 1              # half of each rung: country never stated
    facts = dict(seed=0, rungs=RUNGS, countries=countries, towns=towns, town_country=town_country, jobs=JOBS, pets=PETS,
                 people=people, templates=TEMPLATES, train_templates=TRAIN_T, held_templates=HELD_T,
                 world_fact_mentions=1000, note="template 7 is the question form; 8 and 9 never appear in training")
    s = json.dumps(facts, indent=1, ensure_ascii=False)
    for p in (os.path.join(IT, "magpie", "facts.json"), os.path.join(HERE, "..", "out", "magpie_facts.json")):
        open(p, "w").write(s)
    print("facts.json sha256", hashlib.sha256(s.encode()).hexdigest(), "towns", towns[:6], "people", people[0])
    from collections import Counter
    print(Counter((p["rung"], p["two_hop"]) for p in people))

if __name__ == "__main__":
    main()
