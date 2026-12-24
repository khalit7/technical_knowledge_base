"""The code printed on the page, on the six paragraphs of the page's section. Run: ~/kb_data/rag/venv/bin/python -B cut.py > cut.out"""
REV = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
# --- on the page: begin
import json, re
from itertools import groupby
from transformers import AutoTokenizer

model = "sentence-transformers/all-MiniLM-L6-v2"
tok = AutoTokenizer.from_pretrained(model, revision=REV)
def size(text):
    return len(tok(text, add_special_tokens=False)["input_ids"])
def sentences(text):       # split after . ! or ?
    return re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\[(])", text)

def pack(units, limit, glue):
    """Join neighbouring units while they fit into the limit."""
    pieces = []
    for unit in units:
        joined = pieces[-1] + glue + unit if pieces else unit
        if pieces and size(joined) <= limit: pieces[-1] = joined
        else: pieces.append(unit)     # close it, open a new one
    return pieces

def cut(paper, limit):
    """From (heading, paragraph) pairs to (heading, piece) pairs."""
    result = []
    for heading, group in groupby(paper, key=lambda p: p[0]):
        units = []
        for _, paragraph in group:
            if size(paragraph) <= limit: units.append(paragraph)
            else: units += pack(sentences(paragraph), limit, " ")
        for piece in pack(units, limit, "\n\n"):
            result.append((heading, piece))
    return result

paper = json.load(open("paper.json"))   # the six paragraphs
for heading, piece in cut(paper, limit=200):
    print(f"{size(piece):4d}  {heading:18s} {piece[:38]} ...")
# --- on the page: end
