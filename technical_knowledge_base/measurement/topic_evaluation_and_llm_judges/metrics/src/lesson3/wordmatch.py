"""The three word matches of lesson 3 section 1: strict (the word exactly as given), the word rule (the training
course's words_used: regular endings), lenient (the rule plus irregular forms from a table and hyphenated words)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world")))
import common as C

# ---- three word matches: strict (the word exactly), the rule (regular endings), lenient (+ irregular forms, hyphens)
TOK = re.compile(r"[a-z']+")
IRR = """be was were been am is are; go went gone goes; run ran; sing sang sung; get got gotten; see saw seen;
come came; take took taken; give gave given; eat ate eaten; drink drank drunk; swim swam swum; fly flew flown flies;
find found; make made; say said; tell told; think thought; bring brought; buy bought; catch caught; teach taught;
fight fought; feel felt; keep kept; sleep slept; sweep swept; leave left; meet met; feed fed; lead led; read;
hold held; build built; send sent; spend spent; lend lent; bend bent; lose lost; shoot shot; sit sat; stand stood;
understand understood; win won; begin began begun; ring rang rung; drive drove driven; ride rode ridden; write wrote
written; rise rose risen; hide hid hidden; bite bit bitten; break broke broken; speak spoke spoken; steal stole stolen;
choose chose chosen; freeze froze frozen; wake woke woken; wear wore worn; tear tore torn; bear bore born; swear swore;
throw threw thrown; grow grew grown; know knew known; blow blew blown; draw drew drawn; fall fell fallen; forget forgot
forgotten; give gave; do did done does; have had has; hear heard; know knew; lay laid; pay paid; light lit; slide slid;
stick stuck; strike struck; hang hung; dig dug; spin spun; shine shone; sell sold; tell told; mean meant; dream dreamt;
leap leapt; kneel knelt; weep wept; creep crept; deal dealt; burn burnt; spill spilt; smell smelt; spell spelt;
seek sought; shake shook shaken; forgive forgave forgiven; become became; mistake mistook; overcome overcame;
child children; mouse mice; foot feet; tooth teeth; man men; woman women; person people; goose geese; leaf leaves;
knife knives; wolf wolves; shelf shelves; life lives; wife wives; half halves; loaf loaves; thief thieves;
good better best; bad worse worst; far further farther; little less least; many more most"""
IRREG = {}
for grp in IRR.replace("\n", " ").split(";"):
    ws = grp.split()
    if ws:
        IRREG.setdefault(ws[0], set()).update(ws)


def strict_used(ws, text):
    seen = set(TOK.findall(text.lower()))
    return [w.lower() in seen for w in ws]


def lenient_used(ws, text):
    low = text.lower()
    seen = set(TOK.findall(low)) | set(re.findall(r"[a-z'][a-z'-]*", low))
    base = C.words_used(ws, text)
    out = []
    for w, b in zip(ws, base):
        w = w.lower()
        out.append(b or w in seen or bool(IRREG.get(w, set()) & seen))
    return out


