"""The generated tables: course() writes the rows of section 1 (titles, sentences, minutes and links from lessons.json; puzzle and answer lines from here), real() the rows of section 7 (from data/defaults.json, so it cannot contradict the tab)."""
import json, os
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); LS = json.load(open(os.path.join(H, 'lessons.json')))
PARTS = [(1, 'Learning from examples', [0, 1, 2, 3, 4]), (2, 'Tables, and data without labels', [5, 6]), (3, 'Neural networks that train', [7, 8, 9, 10, 11]), (4, 'Learning what to look at (wider reading)', [12, 13, 14])]
ROW = {   # lesson: (puzzle, answer)
 0: ('Eight marked messages. What does a program learn from them?', 'Three numbers that make its loss small. Whether they are any good, only unseen messages can say.'),
 1: ('How do clues become a number of minutes, or a yes?', 'Weigh them and add. For a yes or no, the sigmoid turns the sum into a probability.'),
 2: ('No mistakes on last month\'s messages, 15.7% on new ones. What happened?', 'It learned the accidents too. Learn on one part, choose on a second, report on a third.'),
 3: ('Right on 82% of the messages. Is it any good?', 'No: it finds none of the urgent ones. Pick the metric first, and put the threshold where the prices say.'),
 4: ('One absurd record tilts the whole line. Whose fault is it?', 'The record is wrong: repair it. But it outvoted four good ones because squared error lets a large mistake pull hard. Choose the loss by its pull.'),
 5: ('How does a program find the questions to ask?', 'It tries every clue at every value. Many small trees, each repairing the sum before it, beat one tree.'),
 6: ('Nobody marked anything. What can you still find?', 'Neighbours, groups and odd ones out, once the distance is chosen well.'),
 7: ('A clue is missing. Can a program build it by itself?', 'Yes, with hidden units that bend. Some starts get stuck; spare units help.'),
 8: ('One deep network, two random starts. Why does only one learn?', 'Every layer multiplies the size of the signal. Start by rule, normalise, add the input back.'),
 9: ('The slopes are thousands of times apart. Which step size?', 'Divide the size of the slopes out, as Adam does. Then search one step size, and let it shrink.'),
 10: ('99 of 100 right on its own messages. Why is it worse than no network?', 'It is too sure of its wrong answers. Weight decay, dropout or early stopping hold it back.'),
 11: ('Two runs end at the same bad loss, for two reasons. Which is which?', 'Cheap checks in a fixed order, each of which rules causes out.'),
 12: ('What does one network know about photos that the other does not?', 'That small patterns matter, and that they look the same everywhere.'),
 13: ('Two messages, the same words, opposite meanings. What must be kept?', 'The order: in a state that is carried along, or as a place that attention is told.'),
 14: ('6,000 messages and no labels. Can a network still learn?', 'Yes: messages that belong together attract, strangers repel. A few labels then go a long way, if the pairs shared what you ask for.'),
}
def course():
    out = []
    for n, name, ls in PARTS:
        out.append(f'<tr class="pt" style="--pc:var(--c{n})"><td colspan="4"><b class="mm-n">{n}</b>{name}</td></tr>')
        for l in ls:
            L = LS[str(l)]; p, a = ROW[l]
            out.append(f'<tr><td><<{l}|{l} {L["title"].split(":")[0] if l else "The idea of learning"}>></td><td>{p}</td><td>{a}<span class="sl">{L["slogan"]}</span></td><td class="n">{L["minutes"]} min</td></tr>')
    return '\n'.join(out)
W = 'none one two three four five six'.split()
def real():
    D = json.load(open(os.path.join(H, 'data/defaults.json'))); R = [r for r in D['rows'] if r['date'] >= '2026']; assert len(R) == 6
    cell = lambda r, k: r['cells'][k]; known = lambda k: [r for r in R if cell(r, k)['kind'] not in ('nd', 'na', 'unc')]
    fam = lambda k: Counter(cell(r, k).get('fam') for r in known(k)); M = lambda k, f: [r['model'] for r in known(k) if cell(r, k).get('fam') == f]
    a, no, pl, op, sc = fam('act'), fam('norm'), fam('place'), fam('opt'), fam('sched')
    assert a == {'swiglu': 4, 'geglu': 1, 'situ': 1} and no == {'rms': 6} and pl == {'pre': 4, 'sandwich': 2} and op == {'muon': 5} and sc == {'cosine': 3, 'wsd': 1}, (a, no, pl, op, sc)
    wd = known('wd'); assert all(cell(r, 'wd')['n'] == .1 for r in wd); dr = known('drop'); assert [cell(r, 'drop')['n'] for r in dr] == [0]
    lr = sorted((cell(r, 'lr')['n'], r['model']) for r in known('lr')); f = lambda v: f'{v:.5f}'.rstrip('0')
    w = {r['model']: cell(r, 'warm')['v'] for r in R}; assert w['Trinity Large'] == w['DeepSeek-V4-Flash'] == '2,000 steps, linear' and w['Kimi K3'] == '1% of the run, linear' and 'length not' in w['GLM-5'] and 'length not' in w['Qwen3.8-Flash-Next'] and w['Gemma 4 31B'] == 'not disclosed', w
    names = lambda k, f: ', '.join(M(k, f)[:-1]) + ' and ' + M(k, f)[-1]; both = lambda q: ', '.join(r['model'] for r in q[:-1]) + ' and ' + q[-1]['model']
    assert M('sched', 'cosine') == ['Trinity Large', 'GLM-5', 'Kimi K3'] and M('sched', 'wsd') == ['DeepSeek-V4-Flash'] and [r['model'] for r in R if r not in known('opt')] == ['Gemma 4 31B']
    T = [('Activation', '<<7#nn-gate|ReLU for a small network, a gated unit in a language model>> (lesson 7)', f'SwiGLU in {names("act", "swiglu")}; GEGLU in {M("act", "geglu")[0]}. {M("act", "situ")[0]} has SiTU-GLU, a SwiGLU whose two factors are kept from growing without limit'),
         ('Norm, and its place', '<<8#sg-res|x + f(norm(x)): a norm in front of every block>> (lesson 8)', f'RMSNorm in front of each block in all six: it is a little cheaper than LayerNorm and works about as well. {names("place", "sandwich")} add a second norm behind the block, on top of the one in front; it sets the size of what the block adds ({{{{the LLM course, lesson 4|n:3fd5c17b0d0d8163b50dc5e9d9240e89#l4-place}}}})'),
         ('The shortcut, x + f(x)', '<<8#sg-res|adding the input back>> (lesson 8)', 'What the course taught still holds: a layer adds to what came in, and does not replace it. Beyond this course, three models let each layer learn its own mix of what earlier layers wrote: DeepSeek-V4-Flash ({{mHC|n:3fd5c17b0d0d8163b50dc5e9d9240e89#ns-s2}}), Qwen3.8-Flash-Next ({{gated reads|n:3c65c17b0d0d81fd8c36ce06672bb235#s-fnx}}) and Kimi K3 ({{attention over layers|n:3c65c17b0d0d81f5abf5dbdbac821a12#s-ares}})'),
         ('Optimiser', '<<9#op-adam|Adam or AdamW>>; <<9#op-muon|Muon>> treats a table of weights as a table (lesson 9)', 'Muon for the inner tables in all but Gemma 4 31B. Trinity Large, DeepSeek-V4-Flash and Qwen3.8-Flash-Next name AdamW for the first table (a list of numbers per word) and the last (a score per word)'),
         ('Learning rate', '<<9#op-lr|search around 0.001>> and <<9#op-sched|let it fall>> (lesson 9)', f'Peak {f(lr[0][0])} to {f(lr[-1][0])} in {both(known("lr"))}. These are for Muon, not to compare with the 0.001 of Adam: Adam moves each weight by about the step size, Muon scales the step of a whole table. Schedule: a cosine fall in {names("sched", "cosine")}; {M("sched", "wsd")[0]} stays constant first and falls at the end. Warmup: in all but Gemma 4 31B'),
         ('Weight decay', '<<10#rg-wd|0.1 to 30 for 300 messages>>: search it (lesson 10)', f'0.1 in {both(wd)}. Why so small a number can do: with hundreds of times more steps, even a small pull has time to act. Why it is enough: with far more data less brake is needed (in lesson 10, ten times the messages needed only a tenth)'),
         ('Dropout', '<<10#rg-drop|helps a network that is far too large for its data>> (lesson 10)', f'None in {dr[0]["model"]}, taken over from its forerunner, GLM-4.5')]
    return '\n'.join(f'<tr><td><b>{x}</b></td><td>{y}</td><td>{z}</td></tr>' for x, y, z in T)
if __name__ == '__main__': print(course()); print(real())
