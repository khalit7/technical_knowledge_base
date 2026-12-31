"""The lesson's shown examples, personal data masked BEFORE anything leaves this folder.
1. PII: one sentence of one first_wet page (a church page; its doc id is kept only in the work folder, work/pii_example_doc.txt,
   because a public crawl position next to the masked sentence would recover the person: a named person's e-mail and phone) through FineWeb's
   PIIFormatter and Dolma's regex rules; names replaced by [first name] [surname], letters of the address and digits of
   the phone hidden (only the first letter / two digits kept), in every version shown.
Writes work/examples_masked.json (copied into the page's src/data/ by hand after reading it)."""
import os, sys, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pii as P
import world
import pyarrow.parquet as pq
doc = int(open(os.path.expanduser("~/kb_data/data/l10/work/pii_example_doc.txt")).read())   # private: never copied to the page folder
t = pq.read_table(world.path("texts", "first_wet", f"{doc // 100000:03d}.parquet")).to_pandas()
text = t[t.doc == doc].text.iloc[0]
i = text.find("Please contact Rev"); j = text.find("questions.", i) + len("questions.")
s = text[i:j]
fw = P.FW.format(s)
ds = sorted(P.dolma_spans(" " + s + " "), key=lambda x: x[0])
dol, pos, ss = "", 0, " " + s + " "
for a, b, k in ds:
    tok = {"email": "|||EMAIL_ADDRESS|||", "phone": "|||PHONE_NUMBER|||", "ip": "|||IP_ADDRESS|||"}[k]
    # dolma's span includes the leading separator characters of the regex; keep one space
    lead = re.match(r"[.\s@,?!;:)(]*", ss[a:b]).group(0)
    dol += ss[pos:a] + lead + tok + " "; pos = b
dol = re.sub(" +", " ", (dol + ss[pos:]).strip())
name = re.search(r"Rev (\w+) (\w+)", s)
def mask(x):
    x = x.replace(name.group(1), "[first name]").replace(name.group(2), "[surname]")
    x = re.sub(r"\b([a-z])[a-z]*@([a-z])[a-z.]*\.(org\.au)", lambda m: f"\u2022\u2022\u2022@\u2022\u2022\u2022.{m.group(3)}", x)
    x = re.sub(r"\b(\d\d)(\d{8})\b", lambda m: "\u2022" * 10, x)
    return x
out = dict(before=mask(s), fineweb=mask(fw), dolma=mask(dol), dolma_spans=[k for _, _, k in ds],
           fineweb_changed=fw != s)
assert name.group(1) not in json.dumps(out) and name.group(2) not in json.dumps(out)
json.dump(out, open(os.path.expanduser("~/kb_data/data/l10/work/examples_masked.json"), "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
