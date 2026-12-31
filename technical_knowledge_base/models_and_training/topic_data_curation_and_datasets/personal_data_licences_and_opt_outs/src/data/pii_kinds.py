"""What the scrubbers' matches are, by simple keyword rules (a rough sort, not a hand label), on first_wet's pages.
 e-mails (FineWeb's regex): role address if the part before @ starts with a role word (info, contact, sales ...), else other.
 public IPs (FineWeb's regex + is_global): 'cloudflare' if the 40 characters before hold "Your IP" (Cloudflare's block page
   shows the visitor's address: here, the crawler's own), 'version' if they hold version/rev/build/v or the match is
   followed by another '.digit', else 'other'.
 phones (Dolma's regex after its rules): 'labelled' if the 30 characters before hold tel/phone/call/fax/ph/hotline/mobile.
usage: pii_kinds.py -> work/pii_kinds.json"""
import os, sys, re, json, ipaddress, collections, multiprocessing as mp
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pii as P
import world
ROLE = re.compile(r"^(info|contact|contacts|hello|hi|sales|support|help|helpdesk|admin|administrator|office|enquiries|enquiry|inquiries|inquiry|service|services|customerservice|press|media|marketing|webmaster|web|noreply|no-reply|mail|email|team|booking|bookings|reservations|orders|order|billing|accounts|hr|jobs|careers|privacy|legal|dpo|feedback|editor|news|events|general|reception|studio|shop|store|newsletter|abuse|postmaster)\b", re.I)
VER = re.compile(r"(version|ver\.|rev|build|v)\s*:?\s*$", re.I)
LAB = re.compile(r"(tel|phone|call|fax|ph|hotline|mobile|cell|whatsapp)[^\n]{0,12}$", re.I)


def one(ix):
    keep = set(world.kept("first_wet", "minhash").tolist())
    t = pq.read_table(world.path("texts", "first_wet", f"{ix:03d}.parquet"), columns=["doc", "text"])
    c = collections.Counter()
    for doc, text in zip(t.column(0).to_pylist(), t.column(1).to_pylist()):
        if doc not in keep: continue
        for m in P.FW_EMAIL.finditer(text):
            c["email_role" if ROLE.match(m.group(0).split("@")[0]) else "email_other"] += 1
        for m in P.FW_IP.finditer(text):
            if not P.is_global(m.group(0)): continue
            pre = text[max(0, m.start() - 40):m.start()]
            if "Your IP" in pre: c["ip_cloudflare"] += 1
            elif VER.search(pre) or re.match(r"\.\d", text[m.end():m.end() + 2]): c["ip_version"] += 1
            else: c["ip_other"] += 1
        for s, e, k in P.dolma_spans(text):
            if k == "phone": c["phone_labelled" if LAB.search(text[max(0, s - 30):s]) else "phone_other"] += 1
    return c


if __name__ == "__main__":
    tot = collections.Counter()
    with mp.Pool(5) as p:
        for c in p.imap(one, range(200)): tot.update(c)
    json.dump(dict(tot), open(os.path.expanduser("~/kb_data/data/l10/work/pii_kinds.json"), "w"), indent=1); print(dict(tot))
