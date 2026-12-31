"""Personal data in the first pipeline without quality, on WET text (world recipe first_wet: 208,398 pages).
Two scrubbers, run on every page's text exactly as the recipe trains on it:
  FineWeb: datatrove 0.11 PIIFormatter (the code FineWeb ran): e-mail regex, IPv4 regex kept only if ipaddress says global.
  Dolma:   the regexes and post-processing rules of dolma's pii_regex_v1 tagger (python/dolma/taggers/pii.py, main
           669f5348, copied below): e-mail, US-style phone, IPv4; a page with 1 to 5 spans is masked, more than 5 removed.
Per page writes counts; per WARC a few match contexts for reading by hand (work/pii_ctx, never shown unmasked).
usage: pii.py [procs=6]  -> work/pii_docs.parquet, work/pii_summary.json"""
import os, sys, re, json, random, ipaddress, multiprocessing as mp
import pyarrow as pa, pyarrow.parquet as pq
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world
from datatrove.pipeline.formatters.pii import PIIFormatter
H = os.path.expanduser("~/kb_data/data/l10/work")
FW = PIIFormatter()
FW_EMAIL, FW_IP = FW.emails_replacer.regex, FW.ip_replacer.regex
D_EMAIL = re.compile("[.\\s@,?!;:)(]*([^\\s@]+@[^\\s@,?!;:)(]+?)[.\\s@,?!;:)(]?[\\s\n\r]")
D_PHONE = re.compile("\\s+\\(?(\\d{3})\\)?[-\\. ]*(\\d{3})[-. ]?(\\d{4})")
D_IP = re.compile("(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)")
D_URL = re.compile("(?i)\b((?:https?://|www\\d{0,3}[.]|[a-z0-9.\\-]+[.][a-z]{2,4}/)(?:[^\\s()<>]+|\\(([^\\s()<>]+|"
                   "(\\([^\\s()<>]+\\)))*\\))+(?:\\(([^\\s()<>]+|(\\([^\\s()<>]+\\)))*\\)|[^\\s`!()\\[\\]"
                   "{};:'\".,<>?«»“”‘’]))")
WIN = 100


def is_global(s):
    try: return ipaddress.ip_address(s).is_global
    except ValueError: return False


def dolma_spans(text):
    """dolma pii_regex_v1: regex spans (match.start(), match.end(), type), then _postprocess."""
    spans = [(m.start(), m.end(), t) for t, rx in (("email", D_EMAIL), ("phone", D_PHONE), ("ip", D_IP)) for m in rx.finditer(text)]
    out, has_url = [], None
    for s, e, t in spans:
        if t == "email":
            ment = text[s:e]; parts = ment.split("@")
            if parts[0].strip() == "(" or "." not in parts[1]: continue
            out.append((s, e, t))
        else:
            ctx = text[max(0, s - WIN):e + WIN]
            if "isbn" in ctx or "doi" in ctx or "#" in ctx: continue
            if t == "ip": out.append((s, e, t)); continue
            if has_url is None: has_url = len(D_URL.findall(text)) > 0
            if not has_url: out.append((s, e, t))
    return out


def one(ix):
    keep = set(world.kept("first_wet", "minhash").tolist())
    t = pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet"), columns=["doc", "text"])
    rows, ctx = [], []; rnd = random.Random(ix)
    for doc, text in zip(t.column(0).to_pylist(), t.column(1).to_pylist()):
        if doc not in keep: continue
        em = [m for m in FW_EMAIL.finditer(text)]
        ips = [m for m in FW_IP.finditer(text)]
        ipg = [m for m in ips if is_global(m.group(0))]
        ds = dolma_spans(text)
        new = FW.format(text)
        rows.append(dict(doc=doc, fw_email=len(em), fw_ip_global=len(ipg), fw_ip_other=len(ips) - len(ipg), fw_changed=int(new != text),
                         d_email=sum(1 for s in ds if s[2] == "email"), d_phone=sum(1 for s in ds if s[2] == "phone"),
                         d_ip=sum(1 for s in ds if s[2] == "ip"), chars=len(text)))
        for kind, ms in (("fw_email", em), ("fw_ip", ipg), ("fw_ip_other", [m for m in ips if not is_global(m.group(0))])):
            for m in ms[:1]:
                if rnd.random() < 0.05: ctx.append(dict(doc=doc, kind=kind, s=m.start(), e=m.end(), ctx=text[max(0, m.start() - 80):m.end() + 80]))
        for s, e, k in [x for x in ds if x[2] == "phone"][:1]:
            if rnd.random() < 0.05: ctx.append(dict(doc=doc, kind="d_phone", s=s, e=e, ctx=text[max(0, s - 80):e + 80]))
    return rows, ctx


if __name__ == "__main__":
    procs = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    allr, allc = [], []
    with mp.Pool(procs) as p:
        for r, c in p.imap(one, range(200)): allr += r; allc += c
    assert len(allr) == 208398, len(allr)
    tab = pa.Table.from_pylist(allr); pq.write_table(tab, f"{H}/pii_docs.parquet")
    json.dump(allc, open(f"{H}/pii_ctx.json", "w"))
    df = tab.to_pandas()
    dol = df.d_email + df.d_phone + df.d_ip
    s = dict(pages=len(df), fw_pages_changed=int(df.fw_changed.sum()), fw_pages_email=int((df.fw_email > 0).sum()), fw_emails=int(df.fw_email.sum()),
             fw_pages_ip=int((df.fw_ip_global > 0).sum()), fw_ips_global=int(df.fw_ip_global.sum()), fw_ips_not_global=int(df.fw_ip_other.sum()),
             d_pages_any=int((dol > 0).sum()), d_pages_mask=int(((dol > 0) & (dol <= 5)).sum()), d_pages_remove=int((dol > 5).sum()),
             d_emails=int(df.d_email.sum()), d_phones=int(df.d_phone.sum()), d_ips=int(df.d_ip.sum()),
             d_pages_phone=int((df.d_phone > 0).sum()), d_pages_email=int((df.d_email > 0).sum()), d_pages_ip=int((df.d_ip > 0).sum()))
    json.dump(s, open(f"{H}/pii_summary.json", "w"), indent=1); print(json.dumps(s, indent=1))
