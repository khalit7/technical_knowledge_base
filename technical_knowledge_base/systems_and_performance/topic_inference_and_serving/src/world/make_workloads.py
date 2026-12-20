"""make_workloads.py: writes the desk's four workloads into workloads/ (README.md, "The traffic"). CPU only, deterministic.

Sources (both Apache-2.0, so the files may be published on the site):
  * OpenAssistant/oasst1 (revision fdf72ae0827c1cda404aff25b6603abec9e3399b): the validation split (4,401 messages) and
    the first 12,000 rows of the train split, fetched through the Hugging Face datasets-server rows API into
    ~/kb_data/inference/world/wl_src/ (oasst1_validation.json, sha256 ad3657ce...; oasst1_train_0_12000.json, sha256 in
    workloads/MANIFEST.json); English messages only. chat and edit come from the validation split first.
  * vLLM's own documentation, docs/ at tag v0.35.0 (commit 4cc0dd4cb95e7cbe783e2532778520cfda95b914), the source clone in
    ~/kb_data/inference/build/vllm-src.

  chat.jsonl          256 first-turn user prompts (real questions and instructions; open answers)
  edit.jsonl          160 "correct this text and return it in full" prompts: an assistant reply of 120 to 320 words
                      with a seeded typo in about one word in twelve (the answer mostly copies the prompt)
  shared_prompt.json  one system prompt of exactly 2,048 tokens (help-desk rules plus a manual: vLLM's docs) and
                      up to 256 short user questions (oasst1; 251 with these sources) to put after it
  long_document.jsonl 8 documents of exactly 12,000 tokens (vLLM design docs, concatenated) with a request to summarise
Usage: ~/kb_data/inference/venv/bin/python make_workloads.py
"""
import glob, hashlib, json, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workloads")
SRC = os.path.expanduser("~/kb_data/inference/world/wl_src/oasst1_validation.json")
DOCS = os.path.expanduser("~/kb_data/inference/build/vllm-src/docs")
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct", revision="a09a35458c702b33eeacc393d103063234e8bc28")
ntok = lambda s: len(tok(s)["input_ids"])
os.makedirs(OUT, exist_ok=True)
rows = json.load(open(SRC)) + json.load(open(SRC.replace("oasst1_validation", "oasst1_train_0_12000")))
for i, r in enumerate(rows):
    r["_i"] = i
en = [r for r in rows if r["lang"] == "en" and not r["deleted"] and r["review_result"]]


def clean(t):
    t = re.sub(r"[ \t]*\u2014[ \t]*", " - ", t)          # the knowledge base uses no em-dashes, quoted text included
    return re.sub(r"\n{3,}", "\n\n", t.strip())


def write_jsonl(name, items):
    p = os.path.join(OUT, name)
    with open(p, "w") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    return p


# ---------- chat: first-turn user messages
first = [r for r in en if r["role"] == "prompter" and r["parent_id"] is None and 20 <= len(r["text"]) <= 1200
         and "```" not in r["text"]]
nval = 4401
first_val = sorted([r for r in first if r["_i"] < nval], key=lambda r: r["message_id"])
first_tr = sorted([r for r in first if r["_i"] >= nval], key=lambda r: r["message_id"])
random.Random(1).shuffle(first_val)
random.Random(3).shuffle(first_tr)
first = first_val + first_tr
chat = [{"id": f"chat-{i:03d}", "prompt": clean(r["text"]), "source": f"oasst1:{r['message_id']}"} for i, r in enumerate(first[:256])]
write_jsonl("chat.jsonl", chat)

# ---------- edit: an assistant reply with seeded typos, to be returned corrected in full
INSTR = ("Correct any spelling or grammar mistakes in the text below and return the full corrected text, "
         "changing nothing else.\n\n")


def typo(w, rng):
    core = re.match(r"^([A-Za-z]+)(.*)$", w)
    if not core or len(core.group(1)) < 4:
        return w
    s, rest = core.group(1), core.group(2)
    i = rng.randrange(1, len(s) - 2)
    k = rng.randrange(3)
    if k == 0:
        s = s[:i] + s[i + 1] + s[i] + s[i + 2:]       # swap two letters
    elif k == 1:
        s = s[:i] + s[i + 1:]                           # drop a letter
    else:
        s = s[:i] + s[i] + s[i:]                        # double a letter
    return s + rest


answers = [r for r in en if r["role"] == "assistant" and r.get("rank") == 0 and "```" not in r["text"]
           and 120 <= len(r["text"].split()) <= 320 and not re.search(r"\|.*\|", r["text"])]
answers.sort(key=lambda r: (r["_i"] >= nval, r["message_id"]))
random.Random(2).shuffle(answers)
edit = []
for i, r in enumerate(answers[:160]):
    rng = random.Random(1000 + i)
    words = clean(r["text"]).split(" ")
    n_typos = 0
    for j in range(len(words)):
        if rng.random() < 1 / 12:
            new = typo(words[j], rng)
            n_typos += new != words[j]
            words[j] = new
    edit.append({"id": f"edit-{i:03d}", "prompt": INSTR + " ".join(words), "typos": n_typos,
                 "source": f"oasst1:{r['message_id']}"})
write_jsonl("edit.jsonl", edit)

# ---------- documents from vLLM's docs (strip front matter, code fences, html, admonition markers, link targets)
def doc_text(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"^---\n.*?\n---\n", "", t, flags=re.S)
    t = re.sub(r"```.*?```", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"^\s*(!!!|\?\?\?)\s*\w+.*$", "", t, flags=re.M)
    t = re.sub(r"^--8<--.*$", "", t, flags=re.M)
    return clean(t)


def take_tokens(text, n):
    ids = tok(text)["input_ids"]
    assert len(ids) >= n, (len(ids), n)
    s = tok.decode(ids[:n])
    # decoding then re-encoding can shift a token at the cut: trim until the count is exact
    while ntok(s) > n:
        s = s[:-1]
    while ntok(s) < n:
        s += "."
    assert ntok(s) == n
    return s


# shared prompt: rules plus the manual, the whole system message exactly 2,048 tokens of content
RULES = ("You are the help desk assistant of a team that serves language models with vLLM. Follow these rules. "
         "Answer the user's question directly and briefly, then give detail only if it helps. If the question is about "
         "vLLM, ground the answer in the manual below and say which section it comes from; if the manual does not say, "
         "say so. If the question is about something else, answer it as a helpful general assistant. Never invent "
         "command-line flags. Use plain English and short paragraphs.\n\nThe manual:\n\n")
manual_files = ["getting_started/quickstart.md", "serving/online_serving/openai_compatible_server.md", "configuration/optimization.md",
                "configuration/conserving_memory.md", "serving/parallelism_scaling.md", "usage/faq.md"]
manual = "\n\n".join(doc_text(os.path.join(DOCS, f)) for f in manual_files if os.path.exists(os.path.join(DOCS, f)))
system = take_tokens(RULES + manual, 2048)
short = [r for r in first[256:] if len(r["text"]) <= 300]
questions = [{"id": f"q-{i:03d}", "prompt": clean(r["text"]), "source": f"oasst1:{r['message_id']}"} for i, r in enumerate(short[:256])]
json.dump({"system": system, "system_tokens": 2048, "manual_files": manual_files, "questions": questions},
          open(os.path.join(OUT, "shared_prompt.json"), "w"), ensure_ascii=False, indent=0)

# long documents: vLLM's design docs concatenated in a fixed order, cut into 8 pieces of exactly 12,000 tokens
design = sorted(glob.glob(os.path.join(DOCS, "design", "*.md"))) + sorted(glob.glob(os.path.join(DOCS, "features", "*.md")))
big = "\n\n".join(doc_text(p) for p in design)
ids = tok(big)["input_ids"]
ASK = "\n\nSummarise the document above in five bullet points."
docs = []
for i in range(8):
    piece = take_tokens(tok.decode(ids[i * 12100:(i + 1) * 12100 + 50]), 12000)
    docs.append({"id": f"doc-{i}", "prompt": piece + ASK, "document_tokens": 12000})
write_jsonl("long_document.jsonl", docs)

man = {"_sources": {"oasst1_validation.json": hashlib.sha256(open(SRC, "rb").read()).hexdigest(),
                    "oasst1_train_0_12000.json": hashlib.sha256(open(SRC.replace("oasst1_validation", "oasst1_train_0_12000"), "rb").read()).hexdigest(),
                    "vllm_docs_commit": "4cc0dd4cb95e7cbe783e2532778520cfda95b914"}}
for f in sorted(x for x in os.listdir(OUT) if x != "MANIFEST.json"):
    b = open(os.path.join(OUT, f), "rb").read()
    man[f] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    assert len(b) < 1_000_000, f
json.dump(man, open(os.path.join(OUT, "MANIFEST.json"), "w"), indent=1)
print(json.dumps(man, indent=1))
print("chat", len(chat), "median tokens", sorted(ntok(c["prompt"]) for c in chat)[128])
print("edit", len(edit), "median tokens", sorted(ntok(c["prompt"]) for c in edit)[80])
print("questions", len(questions), "docs", len(docs))
