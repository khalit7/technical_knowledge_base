"""Recomputes the derived numbers of the page from the recorded data (../inputs, the course's world) and checks that the page prints them."""
import html, json, math, os, re
H = os.path.dirname(os.path.realpath(__file__)); J = lambda f: json.load(open(f'{H}/{f}'))
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', '', open(H + '/../../index.html').read(), flags=re.S)))); t = re.sub(r' ([.,;:)%])', r'\1', t).replace('( ', '(')
bad = 0
def want(*texts):
    global bad
    for x in texts:
        ok = x in t; bad += not ok; print('ok  ' if ok else 'MISSING', x)
p1 = lambda x: f'{x:.1f}'; bar = lambda p, n: 196 * math.sqrt(p * (1 - p) / n)
F, R, T, size = J('../inputs/facts.json'), J('../inputs/redux_all.json'), J('../inputs/tables.json'), J('../inputs/mmlu_test_sizes.json')['test_n']
K = J('../../../src/world/runs/numbers.json')['key']; card = next(r for r in J('../../../src/world/card.json')['rows'] if r['row'] == 4)
# 1: MMLU-Redux
ty = R['types']; fl = sum(v for k, v in ty.items() if k != 'ok'); assert R['n'] == 5700 and fl == 370 and ty['wrong_groundtruth'] == 106 and -71 + 24 == -47 and -23 + 24 == 1
assert [ty[k] for k in ('no_correct_answer', 'multiple_correct_answers', 'bad_question_clarity', 'bad_options_clarity', 'expert')] == [36, 39, 132, 25, 32]; want(f'370 questions, or {37000 / 5700:.2f}%', f'106 of 5,700 have a wrong key, and that is {10600 / 5700:.2f}%')
f1 = lambda s: sum(v for k, v in s.items() if k in ty and k != 'ok'); vir = R['subjects']['virology']; assert f1(vir) == 57 and vir['wrong_groundtruth'] == 33; few = sum(f1(s) <= 2 for s in R['subjects'].values()); print('subjects with at most two flagged:', few, 'none:', sum(f1(s) == 0 for s in R['subjects'].values()))
w = sum(f1(s) / s['n'] * size[k] for k, s in R['subjects'].items()) / sum(size.values()); assert sum(size.values()) == 14042; want(f'it gives {100 * w:.1f}% of the 14,042')
# 2: ceiling
Y = F['yue_vance']; c = 100 * Y['known_wrong'] / Y['questions']; want(f'which is {c:.1f}%', f'the ceiling is {100 - round(c, 1):.1f}%', f'(106 + 36) / 5,700 = {14200 / 5700:.1f}%', f'100 − 2.5 = {100 - 2.5}%', f"on {Y['best_model_errors_wrong_key']} of these {Y['best_model_errors']}"); assert 87 + 6 == 93 and 92 + 8 == 100 and 197 / 200 == .985 and Y['known_wrong'] == Y['found_by_experts'] + Y['refuted']
# 3: the small model
o, n, s, x = K['both_keys_on_usable']['old'], K['both_keys_on_usable']['corrected'], K['old_key_on_sound_questions'], K['wrong_key_questions']; assert (s['k'], s['n'], x['model_gives_old_key'], x['model_gives_corrected'], x['n']) == (31, 43, 3, 23, 33) and o['k'] == 34 and n['k'] == 54
want(f"34 = {100 * 34 / 76:.1f}%", f"54 = {100 * 54 / 76:.1f}%", f"(23 − 3) / 76 = 20 / 76 = {K['both_keys_on_usable']['corrected_minus_old']['diff']} points higher", 'about 15 to 38 points')
assert p1(196 * math.sqrt(26 - 400 / 76) / 76) == '11.7' and p1(math.sqrt(26 - 400 / 76) ** 2) == '20.7'; TT = T['REDUX_T2']
def possible(i, k):  # can the score before (on all n questions of the subject) and after (on the good ones of 100) come from the same answers?
    g, n = R['subjects'][k]['ok'], size[k]; return [m for m, v in TT.items() if (1 - v[i][2] - .005) * g > (1 - v[i][0] + .005) * n or (v[i][2] - .005) * g > (v[i][0] + .005) * n]
ks = ['virology', 'logical_fallacies', 'college_chemistry', 'professional_law', 'human_sexuality']; print('not from the same answers:', {k: possible(i, k) for i, k in enumerate(ks)}); assert not any(possible(i, ks[i]) for i in (0, 1, 3)) and len(possible(2, ks[2])) == 2 and 'GPT-4 (0613)' in possible(4, ks[4])
L4 = TT['Llama 3.1 Instruct Turbo (405B)'][0]; assert L4 == [.57, 16, .93, 1] and 1 + sum(v[0][1] < 16 for v in TT.values()) == 8; up = [round(100 * (v[0][2] - v[0][0])) for v in TT.values()]; want(f'by {min(up)} to {max(up)} points')
# 4: the filter
assert .9 * 950 == 855 and 190 * .1 == 19 and round(950 * .02) == 19; want(f'45 / 140 = {45 / 140:.0%}', f'45 / 64 = {45 / 64:.0%}'); P = F['physics']; assert P['hle_faulty'] + P['hle_grader'] + P['hle_model'] == P['hle_rejected'] and P['hle_questions'] - P['hle_faulty'] == 116
a, g, m = P['all']; want(f'{a + g} of {a + g + m}, or {100 * (a + g) / (a + g + m):.1f}%', f'90 of 98, or {9000 / 98:.1f}%')
a, b2 = P['run4_all'], P['run4_kept']; want(f'{a[0]} {100 * a[0] / a[1]:.1f}%', f'{b2[0]} {100 * b2[0] / b2[1]:.1f}%', f'{a[0] - b2[0]} {100 * (a[0] - b2[0]) / 344:.1f}%', f'86 of the 202 questions, {86 / 202:.0%}', '55.9% (113 of 202) to 91.4% (106 of 116)'); assert a[1] == 808 and b2[1] == 464 and p1(11300 / 202) == '55.9' and p1(10600 / 116) == '91.4'
# 6: audits
E = F['epoch_fields']; assert sum(e[1] for e in E) == 22 and sum(e[2] for e in E) == 100; W = [e[2] * e[1] / 6 for e in E]; want('= ' + ' + '.join(p1(W[i]) for i in (0, 1, 2, 3, 4, 5, 6, 7)) + f' = {p1(sum(W))}%')
b = bar(22 / 48, 48); want(f'from about {100 * 22 / 48 - b:.0f}% to {100 * 22 / 48 + b:.0f}%'); assert round(100 * 22 / 48) == 46 == round(100 * 1143 / 2500) and 668 + 1143 + 689 == 2500 and round(41 / 6, 1) == 6.8
# 7: repairs and tools
H2 = T['HLEV_T2'].values(); full, rev = [v[2] - v[0] for v in H2], [v[6] - v[4] for v in H2]; want(f'between {p1(min(full))} and {p1(max(full))} points', f'{p1(min(rev))} to {p1(max(rev))} points'); q = [100 * a / b for a, b in zip(full, rev)]; want(f'{min(q):.0f} to {max(q):.0f}% for the seven models'); assert all(v[1] > v[3] for v in H2)
d = [b - a for _, a, b in F['tools'][1][1]]; want(f'+{p1(min(d))} to +{p1(max(d))}', 'about 16 to 32 points')
h = F['hle_verified']; q = h['text_questions_changed'] / h['text_questions']; want(f'572 of 2,158, or {100 * q:.1f}%', f'26.5% of 29.9 = {.265 * 29.9:.1f}', f'26.5% of 39.6 = {.265 * 39.6:.1f}'); assert sum(h['text_split']) == 2158
# 8: twelve models
assert Y['already_corrected'] + Y['refuted'] + Y['open'] == 69 and round(6300 / 69) == 91 and round(3400 / 69) == 49 and 85 - 34 == 51
# 9: the card
A, H1 = card['announced'], card['honest']; want('Marram 57.8%, Osier 54.0%, Sedge 49.6%', ', '.join(f"{k} {100 * v['got'] / v['of']:.1f}%" for k, v in H1.items())); assert 100 * A['Marram']['got'] / 2500 == 57.8 and p1(100 - 66.4) == '33.6'; p2 = lambda n, k: 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n; border = lambda net: max(n for n in range(net, 900, 2) if p2(n, (n + net) // 2) <= .05)
assert (border(49), border(33)) == (599, 267) and p2(601, 325) > .05 and max(n for n in range(49, 900, 2) if 49 > 1.96 * n ** .5) == 623; ind = lambda p, q: 1000 * (p * (1 - q) + (1 - p) * q); assert round(ind(.664, .615)) == 462 and round(ind(.615, .582)) == 481 and 49 + 2 * 336 == 721
print('MISSING', bad); raise SystemExit(bool(bad))
