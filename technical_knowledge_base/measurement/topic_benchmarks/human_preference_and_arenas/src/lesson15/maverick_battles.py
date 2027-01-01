"""Counts over the battles of Llama-4-Maverick-03-26-Experimental that LMArena published on 7 and 8 April 2025.
usage: python3 -I maverick_battles.py <clean-llama4.jsonl>   (from the Hugging Face space lmarena-ai/Llama-4-Maverick-03-26-Experimental_battles,
commit ea946d0; 129 MB, no licence stated there: only counts are kept here, no text). Writes maverick_battles.json."""
import json, os, re, statistics as st, sys
ME = 'Llama-4-Maverick-03-26-Experimental'
EMOJI = re.compile('[\U0001F300-\U0001FAFF\u2600-\u27BF]')
won = lost = tie = bad = longer = pairs = 0; len_me, len_op, emo_me, emo_op = [], [], [], []
for line in open(sys.argv[1]):
    r = json.loads(line); s = 'a' if r['model_a'] == ME else 'b'; o = 'b' if s == 'a' else 'a'; w = r['winner']
    won += w == 'model_' + s; lost += w == 'model_' + o; tie += w == 'tie'; bad += w == 'tie (bothbad)'
    text = lambda x: '\n'.join(m['content'] if isinstance(m['content'], str) else '' for m in r['conversation_' + x] if m['role'] == 'assistant')
    m = r['conv_metadata']; a, b = m[f'sum_assistant_{s}_tokens'], m[f'sum_assistant_{o}_tokens']
    len_me.append(a); len_op.append(b); pairs += 1; longer += a > b
    emo_me.append(bool(EMOJI.search(text(s)))); emo_op.append(bool(EMOJI.search(text(o))))
out = dict(battles=pairs, won=won, lost=lost, tie=tie, both_bad=bad, tokens_median=[st.median(len_me), st.median(len_op)], longer=longer,
           with_emoji=[sum(emo_me), sum(emo_op)])
out['longer_pct'] = round(100 * longer / pairs, 1); out['emoji_pct'] = [round(100 * x / pairs, 1) for x in out['with_emoji']]
out['won_of_decided_pct'] = round(100 * won / (won + lost), 1)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maverick_battles.json'), 'w'), indent=1); print(out)
