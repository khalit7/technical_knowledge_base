"""Ai2's audit of its own SFT set, recounted from the published drop lists.

Dolci-Think-SFT is the 32B Olmo 3 Think SFT set (allenai/Dolci-Think-SFT @ 7668c638, 2,253,684 rows). Ai2 published two
filtered snapshots with the id and the reasons of every removed row:
  Clean-v1 @ d03e7c65  meta/drop_ids.parquet  (sha256 2fdadcb6...; 63,614 rows)
  Clean-v2 @ 526926ef  meta/drop_ids.parquet  (203,366 rows: v1's and a Kimi K3 screen's, and 63 identity rows)
A row can carry several reasons. To get groups that add up to the total, each row is counted once, under the first of
the groups, in GROUPS order (the page's table order), that one of its labels falls in; not the first label in the row's own list. Output: lesson/out/l16_dolci.json.  usage: l16_dolci.py  (files under $L16/dl)
"""
import json, os, hashlib
import pandas as pd

L16 = os.path.expanduser(os.environ.get("L16", "~/kb_data/data/l16")); HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_ROWS = 2253684
GROUPS = [   # group shown on the page, then the card's reason labels in it
    ("broken problem (Kimi K3 re-solved it and found it ill-posed)", ["K_kimi_k3_contradictory"]),
    ("cut-off answer (the teacher hit its length limit)", ["C_ot3math_truncated", "B_ot3_code_stem_capped"]),
    ("repeated chat prompt (more than 2 rows per prompt)", ["B_chat_cap2"]),
    ("broken format (empty or malformed thinking, control tokens, looping tail)",
     ["A_think_empty", "A_malformed", "B_ctrl_token_and_stop_strings", "B_degenerate_tail_C4"]),
    ("complies with a harmful request", ["B_if_harmful_complied"]),
    ("wrong identity or cut-off date (the teacher's name, a stale date)",
     ["A_identity_leak", "R_identity_leak_residual", "B_olmo_identity_rows", "B_dated_cutoff_noidentity"]),
    ("wrong answer (TableGPT)", ["B_tablegpt_wrong"]),
    ("benchmark contamination", ["A_tierA_contam"]),
]
ORDER = [r for _, rs in GROUPS for r in rs]


def main():
    v1p, v2p = (os.path.join(L16, "dl", f"dolci_{t}", "meta", "drop_ids.parquet") for t in ("v1", "v2"))
    assert hashlib.sha256(open(v1p, "rb").read()).hexdigest().startswith("2fdadcb64b51022877049a7fa48732117caac82b")
    v1, v2 = pd.read_parquet(v1p), pd.read_parquet(v2p)
    reasons = v2.reasons.str.split(",")
    per_reason = pd.Series([r for rs in reasons for r in rs]).value_counts().to_dict()
    unknown = set(per_reason) - set(ORDER); assert not unknown, unknown
    first = reasons.map(lambda rs: min(rs, key=ORDER.index))
    groups = []
    for g, rs in GROUPS:
        m = first.isin(rs); groups.append(dict(group=g, labels=rs, rows=int(m.sum()), tokens=int(v2.tokens[m].sum()),
                                               rows_any=int(reasons.map(lambda x: any(r in rs for r in x)).sum())))
    assert sum(g["rows"] for g in groups) == len(v2)
    man = json.load(open(os.path.join(L16, "dl", "dolci_v2", "meta", "manifest.json")))
    out = dict(source_rows=SOURCE_ROWS, v1_rows=len(v1), v2_rows=len(v2), v2_kept=SOURCE_ROWS - len(v2),
               v2_share=len(v2) / SOURCE_ROWS, multi_reason=int((reasons.map(len) > 1).sum()),
               v1_in_v2=int(v2.id.isin(set(v1.id)).sum()), per_reason=per_reason, groups=groups,
               tokens_source=man["tokens_source"], tokens_dropped=man["tokens_dropped"],
               by_source=v2.source.value_counts().to_dict())
    json.dump(out, open(os.path.join(HERE, "out", "l16_dolci.json"), "w"), indent=1)
    for g in groups: print(f"{g['rows']:>8,} {g['rows']/SOURCE_ROWS:6.2%}  {g['group']}")
    print(f"{len(v2):>8,} {len(v2)/SOURCE_ROWS:6.2%}  all removed (v1 {len(v1):,}); rows with 2+ reasons {out['multi_reason']:,}")


if __name__ == "__main__":
    main()
