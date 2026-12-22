"""Label the ledger drafted by html_utils/ledger.py init, and add the units that came from the root with their old ids.
A new page: a sentence is its own key (its first 90 characters). Rerun after an edit: delete ledger.json, init, then this."""
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; KB = HERE.parents[3]; ME = "engineering_foundations/topic_swe_and_system_design/the_map_and_the_numbers"
sys.path.insert(0, str(KB.parent / "html_utils")); import ledger as G
L = json.loads((HERE / "ledger.json").read_text()); L = [u for u in L if "from the root" not in u.get("note", "")]
vis = G.norm(G.visible(ME)); fat = 0
for u in L:
    k = G.norm(u["text"])[:90].strip(); u["where"] = ""
    if u["tab"] == "page" or k not in vis:
        u.update(label="fat", key="", note="header, or a sentence cut by a figure"); fat += 1; continue
    u.update(label="core" if u["tab"] != "t-adv" and u["tab"] != "t-more" else "depth", key=k)
moved = [o for o in json.loads((HERE / "root_units.json").read_text()) if o["page"] == ME]
old = json.loads((HERE.parents[1] / "src/ledger.json").read_text()); old = {u["id"]: u for u in (old if isinstance(old, list) else old["units"])}
n = max(u["id"] for u in L)
for o in moved:
    n += 1; u = old[o["id"]]
    L.append(dict(id=n, tab=o["tab"], section=u["section"], text=u["text"], label=u["label"], key=o["key"], where="", note=f"from the root, its unit {o['id']}"))
(HERE / "ledger.json").write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n"); print(len(L), "units,", len(moved), "from the root,", fat, "fat")
