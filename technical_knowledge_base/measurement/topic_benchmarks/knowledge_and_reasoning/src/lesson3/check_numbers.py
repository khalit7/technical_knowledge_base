"""Recomputes the numbers of the Reading tab from the kept outputs (lesson3/out) and the published counts, and checks that the page prints them."""
import html, json, math, os, re
H = os.path.dirname(os.path.realpath(__file__)); J = lambda f: json.load(open(f'{H}/out/{f}'))
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', '', open(H + '/../../index.html').read(), flags=re.S)))); t = re.sub(r' ([.,;:)%])', r'\1', t).replace('( ', '(')
bad = 0
def want(*texts):
    global bad
    for x in texts:
        ok = x in t; bad += not ok; print('ok  ' if ok else 'MISSING', x)
p1 = lambda x: f'{x:.1f}'; bar = lambda p, n: 1.96 * math.sqrt(p * (1 - p) / n) * 100; coin = lambda n, k: 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n
R, E, S, M, C = J('runs.json'), J('epoch.json'), J('stray_space.json'), J('mmlu_rules.json'), J('two_readings_counts.json'); g = lambda k: E['named'][k]['score']
# section 2
assert p1(g('gpt-4-0314')) == '35.7'; want('(35.7 − 25) / (100 − 25) = 10.7 / 75 = ' + f'{10.7 / 75:.0%}', f'{p1(1070 / 75)} known', p1(100 - 1070 / 75) + ' left', f'14.3 + {p1((100 - 1070 / 75) / 4)} = 35.7')
assert round(100 * (100 / 3 - 25) / 75) == 11 and round(198 * g('gemma-3-4b-it') / 100) == 46 and E['rows'] == 364 and E['below_25'] == 10; want('23.2%. That is 46 of 198', '364 entries', 'Ten of them are below 25%')
# section 3
assert C['letter0']['n'] == C['free']['n'] == 300
for c in ('letter0', 'free'): want(f"{C[c]['prob']} = {p1(C[c]['prob'] / 3)}%")
want(f"{C['letter0']['wrote']} = {p1(C['letter0']['wrote'] / 3)}%"); print('   written and probable agree (letter prompt):', C['letter0']['agree'], ' letters written at once (free prompt):', C['free']['letters'])
# sections 1, 4, 5
want('201 / 300 = 67.0%', f"126 {p1(R['mmlu blind']['pct'])}%"); assert R['mmlu blind']['bar'] == 5.6 and R['mmlu letter0']['bar'] == 5.3 and R['mmlu blind']['right'] == 126 and R['mmlu blind']['chosen']['D'] == 188 and R['mmlu blind']['key_is_last'] == 81
want(f"{M['all_of_the_above']} of them have", f"in {M['all_of_the_above_is_key']} of the {M['all_of_the_above']}, which is {M['all_of_the_above_is_key'] / M['all_of_the_above']:.0%}", f"gives {M['longest_pct']}%", f"{M['key']['D']:,} times D, {M['key']['A']:,} times A")
want(*[f"{R[f'mmlu letter{r}']['right']}" for r in range(4)], *[f"{R[f'mmlu letter{r}']['pct']}%" for r in range(4)]); O = R['orders']; want(f"{O['choice_changes']} of the 300, or {O['choice_changes'] / 300:.0%}", f"Only {O['right_in']['4']} questions", f"That is {p1(O['right_in']['4'] / 3)}%")
want(*[f'{p1(v[0] / 3)}%' for v in O['by_place'].values()]); assert round(232 / 3 - 151 / 3) == 27
# section 6
o = S['options_per_question_new']; assert sum(o.values()) == 12032 and p1(100 * sum(v / int(k) for k, v in o.items()) / 12032) == '11.1'; want(f"{o['10']:,} questions ({o['10'] / 12032:.0%})", f'(67.0 − 25) / 75 = {42 / 75:.0%}', f'(38.3 − 11.1) / 88.9 = {27.2 / 88.9:.0%}', '73 of 300, or 24.3%')
q, w = S['old'], S['old, chemistry, physics and math only']; assert q['with 1 such options'] == 475 and q['the one with the space is right'] == 470 and w['questions'] == 3782; want('470 of these 475', p1(q['expected_with_rule']) + '%', p1(w['expected_blind']) + '%', p1(w['expected_with_rule']) + '%')
# sections 7 to 9
want(f'100 / 198 = {100 / 198:.2f}'); a, b = g('gemini-helium_xhigh'), g('kimi-k3.2-flash_max'); assert p1(a) == '93.6' and p1(b) == '92.1' and p1(a * 1.98) == '185.4' and p1(b * 1.98) == '182.4' and p1(a - b) == '1.5'
assert p1(bar(.921, 198)) == '3.8' and p1(bar(.9, 198)) == '4.2' and p1(bar(.96, 198)) == '2.7' and round(100 * coin(13, 8)) == 58 and round(100 * coin(5, 5)) == 6 and round(100 * coin(6, 6)) == 3 and p1(600 / 198) == '3.0'; print('ok   error bars and coins')
cases = {(3, 0): '25', (5, 0): '6', (6, 0): '3', (10, 4): '18', (20, 8): '4', (21, 9): '4', (22, 10): '5', (7, 1): '7'}
for (w, l), c in cases.items(): assert f'{100 * coin(w + l, w):.0f}' == c, (w, l)
assert 100 * coin(30, 21) < 5 < 100 * coin(32, 22) and 100 * coin(12, 12) < .1 and 1.96 * 28 ** .5 < 12 and 1.96 * 5 ** .5 < 5
want('3: 0 3 25 of 100', '10: 4 6 18 of 100', '20: 8 12 4 of 100', '185 − 173 = 12', '173 − 167 = 6', '1,285', '0.921 × 0.079 = 0.0728', '0.000367', '0.0192', '2 / 64 = 3.1%', f"{E['at_least_90']} entries stand at 90% or more", f"That is {p1(84.8 - 66.0)} points"); assert round(.0728 / 198, 6) == .000368 or round(.921 * .079 / 198, 6) == .000367; assert p1(g('claude-3-7-sonnet-20250219')) == '66.0'
assert sum(n for lo, n in E['bands'] if 40 <= lo < 90) > 364 / 2
assert sum(n for lo, n in E['bands'] if 40 <= lo < 90) == 246 and [p1(x / 1.98) for x in (185, 173, 167)] == ['93.4', '87.4', '84.3'] and round(.187 * 198) == 37
Z = J('stray_space_since.json'); v = list(Z.values()); assert v[0]['one_option_with_a_space'] == 475 and v[-1]['from_scibench'] == 473; lucky = q['expected_with_rule'] * 120.32 - 470; print('   lucky points', lucky); assert abs(lucky - 1285) < 3 and 12032 - 475 == 11557
assert sum(x['cond'] == 'free' and max('ABCD', key=lambda c: -99 if x['logp'][c] is None else x['logp'][c]) == 'A' for x in map(json.loads, open(H + '/out/two_readings.jsonl'))) == 180
# section 10 and the table
want('(41.4 − 25) / 75 = 16.4 / 75 = 22%', '43 + 39 = 82', '(50.3 − 25) / 75 = 25.3 / 75 = 34%', f"gave the same model {p1(g('gpt-4.1-nano-2025-04-14'))}%, which is {(g('gpt-4.1-nano-2025-04-14') - 25) / 75:.0%}"); assert p1(8200 / 198) == '41.4' and round(.219 * 198) == 43 and round(155 / 4) == 39 and p1(1200 / 198) == '6.1'
assert p1(g('gpt-6.2-astra_max')) == p1(g('gemini-4-hydrogen_xhigh')) == '96.8' and p1(g('qwen3.5-9B')) == '79.0'
print('missing', bad); raise SystemExit(bool(bad))
