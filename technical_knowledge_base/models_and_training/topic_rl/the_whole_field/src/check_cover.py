"""Root ledger coverage: every unit of lesson 0's ledger (topic_rl/src/ledger.json) that lived in the tabs moved here
(The field at a glance, Taxonomy, Method atlas, Milestones and benchmarks) must have its key on this page.
usage (from the repo root): python3 technical_knowledge_base/models_and_training/topic_rl/the_whole_field/src/check_cover.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / 'html_utils'))
import ledger  # noqa: E402
here = Path(__file__).resolve().parent
units = json.loads((here.parent.parent / 'src' / 'ledger.json').read_text())
page = 'models_and_training/topic_rl/the_whole_field'
text = ledger.norm(ledger.visible(page))
root = ledger.norm(ledger.visible('models_and_training/topic_rl'))
moved = [u for u in units if u['label'] != 'fat' and not u['label'].startswith('owned:') and (u.get('rebuilt_2026_12_16') == 't-field' or u['tab'] in ('t-tax', 't-atlas', 't-miles'))]
miss = [u for u in moved if ledger.norm(u['key']) not in text]
print(f'root ledger units from the moved tabs: {len(moved)}; keys found here: {len(moved) - len(miss)}; missing: {len(miss)}')
for u in miss:
    print(f"  MISSING {u['id']} ({u['label']}, {u.get('rebuilt_2026_12_16') or u['tab']}) key {u['key']!r}: {u['text'][:110]}")
sys.exit(1 if miss else 0)
