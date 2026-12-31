"""Splits Dolma's span count by what happened to the page (masked: 1 to 5 spans; removed: 6 or more), and compares
Dolma's e-mail and IP counts with FineWeb's, from work/pii_docs.parquet (written by pii.py). -> work/pii_split.json"""
import os, json
import pyarrow.parquet as pq
H = os.path.expanduser("~/kb_data/data/l10")
d = pq.read_table(f"{H}/work/pii_docs.parquet").to_pandas(); n = d.d_email + d.d_phone + d.d_ip
out = dict(spans_on_masked=int(n[(n >= 1) & (n <= 5)].sum()), spans_on_removed=int(n[n >= 6].sum()),
           d_emails=int(d.d_email.sum()), fw_emails=int(d.fw_email.sum()), d_ips=int(d.d_ip.sum()), fw_ips_global=int(d.fw_ip_global.sum()))
json.dump(out, open(f"{H}/work/pii_split.json", "w"), indent=1); print(out)
