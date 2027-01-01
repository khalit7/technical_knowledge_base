"""Splits the old page's ledger (old_page/ledger.json, 350 units) on 1 January 2027: units of this lesson go to ../ledger.json with keys that stand on the new page,
units of lessons 4, 5, 17 and 19 to ledger_lesson<n>.json with their old labels and keys (the keys are the old page's words: the authors set new ones). Later edits go into the ledgers themselves."""
import json, os
H = os.path.dirname(os.path.realpath(__file__)); U = json.load(open(H + '/old_page/ledger.json')); r = lambda *p: {i for a, b in p for i in range(a, b + 1)}
TO = {4: r((34, 43), (89, 124), (239, 245), (248, 252), (267, 269), (283, 295), (336, 337), (334, 335), (345, 345)), 5: r((173, 231), (256, 258), (261, 263), (296, 311), (340, 344), (347, 350)), 17: r((125, 143), (259, 260), (338, 338)), 19: r((246, 247))}
FAT = {2, 3, 13, 46, 272, 273, 276, 314, 315, 316, 317, 318, 319, 320, 322, 323, 324, 325, 326, 327, 328, 329, 330, 312, 313}  # page furniture, links to other pages, two rules that lessons 1 and 2 now teach
K = {1: 'knowledge exams: mmlu and gpqa', 7: 'how often a model picks the option that the key names', 9: 'highest score we found', 16: '10% for a question with all ten options', 23: 'solved examples in the prompt, step-by-step thinking, tools, effort, the program',
 24: 'hendrycks et al., uc berkeley and others, september 2020', 27: '14,042 questions in 57 subjects, each with four options', 30: 'which teach the form of the answer', 31: 'are asked without examples and with written steps', 44: 'the gap between the best models is smaller than the errors of the key',
 55: 'without its way of asking cannot be compared', 56: '72.6% gpt-4o at launch', 59: 'if one of them is right by accident', 60: 'the highest scores are 89.8 to 91.2%', 61: 'a cheap and stable set to watch your own models with', 62: 'tests the translation as well as the knowledge', 69: 'is the one of the three with clear room',
 74: '18 questions were held back and never published', 75: 'if the second expert made a clear mistake and admitted it', 77: 'becomes 74% if one forgives the mistakes', 78: 'describe the filter as much as the people', 79: 'shuffle the options and average over orders', 80: '± 4.2 points at 90% and ± 2.7 at 96%', 81: 'we show no question of gpqa',
 84: 'many of the best models crowd into the space of a few questions', 85: "rose to 40% of that index's weight", 86: 'between about 60% and 90%', 88: '94.4%; gpt-5.4 pro (xhigh) 94.6%', 170: 'claude fable 5.1 with 86.6%', 172: 'models passed the 83.7% human baseline in 2026', 253: 'ranking by 2 points on gpqa diamond', 255: 'moved one model by 17 points',
 264: 'mixing ways of asking', 265: "gemini ultra's 90.04% and 83.7% on mmlu are one model", 270: 'quoting one average of big-bench extra hard', 271: '44.8% as a harmonic mean and 54.2% as a plain mean', 274: 'real questions from five public exams', 275: 'answer first; then the grader shows the key', 277: 'on seven questions the error bar is so wide',
 279: 'ask that their questions not be published in plain text', 281: 'the wilson 95% interval', 321: 'exams where the answer is written, not picked', 331: "mmlu's paper, 2020: the 57 subjects", 332: 'from four options to ten: what was taken out', 333: 'epoch ai, review of gpqa diamond', 339: 'written steps as a cure for a wrong way of asking', 346: 'what a translated exam keeps of its home country'}
own, left = [], set()
for u in U:
    i = int(u['id']); to = [n for n, s in TO.items() if i in s]
    if to: left.add(i); continue
    u = dict(u); u.pop('where', None)
    if i in FAT: u['label'] = 'fat'
    if i in K: u['key'] = K[i]
    own.append(u)
json.dump(own, open(H + '/../ledger.json', 'w'), ensure_ascii=False, indent=1)
for n, s in TO.items(): json.dump([u for u in U if int(u['id']) in s], open(f'{H}/ledger_lesson{n}.json', 'w'), ensure_ascii=False, indent=1)
print('own', len(own), {n: len(s) for n, s in TO.items()}, 'sum', len(own) + len(left), 'of', len(U))
