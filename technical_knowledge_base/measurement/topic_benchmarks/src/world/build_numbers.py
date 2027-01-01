"""Works out every number that follows from card.json and questions/, and writes numbers.json. check_world.py works them out a second way."""
import json, math, os
HERE = os.path.dirname(os.path.realpath(__file__)); M = ('Marram', 'Osier', 'Sedge')
card = json.load(open(HERE + '/card.json')); row = {r['row']: r for r in card['rows']}; sp = {r['row']: r for r in card['spares']}
pct = lambda g, n, d=1: round(100 * g / n + 1e-9, d)


def wilson(g, n, z=1.959964):
    p = g / n; m = (p + z * z / 2 / n) / (1 + z * z / n); h = z / (1 + z * z / n) * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return [round(100 * (m - h), 1), round(100 * (m + h), 1)]


def gap(a, b):   # difference in points, its standard error, and how many standard errors it is
    p, q = a['got'] / a['of'], b['got'] / b['of']; se = math.sqrt(p * (1 - p) / a['of'] + q * (1 - q) / b['of'])
    return dict(points=round(100 * (p - q), 1), standard_error=round(100 * se, 2), ratio=round((p - q) / se, 2))


def show(c): return c['hours'] if 'hours' in c else c['rating'] if 'rating' in c else pct(c['got'], c['of'])


rows = []
for r in card['rows']:
    d = dict(row=r['row'], bench=r['bench'], announced={m: show(r['announced'][m]) for m in M}, honest={m: show(r['honest'][m]) for m in M}, honest_label=r['honest_label'])
    if 'got' in r['announced']['Marram']:
        d['range95'] = {m: wilson(r['announced'][m]['got'], r['announced'][m]['of']) for m in M}
        best = max(M[1:], key=lambda m: r['announced'][m]['got'] / r['announced'][m]['of']) if r['row'] != 18 else min(M[1:], key=lambda m: r['announced'][m]['got'])
        d['lead_announced'] = dict(over=best, **gap(r['announced']['Marram'], r['announced'][best]))
    rows.append(d)
x = {n: r.get('extra', {}) for n, r in row.items()}; a = lambda n, m='Marram': row[n]['announced'][m]
know = lambda s, c: (s - c) / (1 - c)
b = {m: math.log(4) / math.log(row[11]['announced'][m]['hours'] / row[11]['honest'][m]['hours']) for m in M}
succ = lambda m, t: 1 / (1 + (t / row[11]['announced'][m]['hours']) ** b[m])
win = lambda d: round(100 / (1 + 10 ** (-d / 400)), 1)
need13 = x[13]['no_shared_words']; floor = .85 * pct(need13[0], 200)
own = card['need']['own_test']
calc = {
 1: dict(gap_points=rows[0]['lead_announced'], gap_questions=a(1)['got'] - a(1, 'Osier')['got'], questions_with_error_estimate=round(.0649 * 14042), room_2020_to_now=round(pct(a(1)['got'], 14042) - 43.9, 1), years_public=6),
 2: dict(readings={r['name']: pct(r['got'], r['of']) for r in x[2]['readings']}, program_adds=round(pct(233, 330) - pct(178, 330), 1), to_osier_same_program=gap(row[2]['honest']['Marram'], row[2]['honest']['Osier']), real_gap=round(98.6 - 62.7, 1)),
 3: dict(mini=pct(82, 198), knows=pct(know(82 / 198, .25), 1), knows_items=round(198 * know(82 / 198, .25), 1), lucky_items=round((198 - 198 * know(82 / 198, .25)) / 4, 1), marram_knows=pct(know(185 / 198, .25), 1), real_nano_knows=pct(know(.503, .25), 1)),
 4: dict(missing_to_100=round(100 - pct(1445, 2500), 1), audit_pct=pct(22, 48), audit_range95=wilson(22, 48), audit_diamond_pct=pct(5, 50), audit_diamond_range95=wilson(5, 50), authors_disputed_pct=pct(385, 2500), ceiling_by_authors=pct(2115, 2500), diamond_ceiling_by_audit=90.0, missing_to_diamond_ceiling=round(90 - 66.4, 1), to_osier_diamond=gap(row[4]['honest']['Marram'], row[4]['honest']['Osier'])),
 5: dict(drop_points=round(pct(110, 120) - pct(88, 120), 1), drop_puzzles=22, expected_drop='under 1 point', to_osier=gap(row[5]['honest']['Marram'], row[5]['honest']['Osier']), real_hrm_drop=41 - 32),
 6: dict(one_problem=pct(1, 30), range95={m: wilson(row[6]['announced'][m]['got'], 30) for m in M}, four_runs=pct(sum(x[6]['runs']), 120), real_gap_points=round(94.6 - 92.7, 1), real_gap_problems=round((94.6 - 92.7) / (100 / 30), 2)),
 7: dict(lab_minus_outside=round(pct(152, 180) - pct(218, 295), 1), to_osier=gap(row[7]['honest']['Marram'], row[7]['honest']['Osier'])),
 8: dict(wrong_programs_passed=162 - 139, share_of_passed=pct(23, 162), lost={m: row[8]['announced'][m]['got'] - row[8]['honest'][m]['got'] for m in M}, to_sedge=gap(row[8]['honest']['Marram'], row[8]['honest']['Sedge'])),
 9: dict(fall={m: round(pct(row[9]['announced'][m]['got'], 642) - pct(row[9]['honest'][m]['got'], 272), 1) for m in M}, to_osier=gap(row[9]['honest']['Marram'], row[9]['honest']['Osier']), real=dict(public=pct(638, 642), private=pct(222, 272), fall=round(pct(638, 642) - pct(222, 272), 1))),
 10: dict(attempts=114 * 4, all_four=60, at_least_one_failure=114 - 60, attempts_solved_in_those=397 - 4 * 60, if_attempts_were_independent=pct((397 / 456) ** 4, 1), to_osier=gap(row[10]['honest']['Marram'], row[10]['honest']['Osier']), real=dict(mean=pct(372, 456, 2), all_four=pct(59, 114, 2), fall=round(pct(372, 456, 2) - pct(59, 114, 2), 2))),
 11: dict(steepness={m: round(b[m], 3) for m in M}, success_at={f'{t} h': {m: pct(succ(m, t), 1) for m in M} for t in (.5, 1, 2, 4, 8, 16, 40)}, past_the_ruler=round(40 / 16, 1), real_hours=[round(v / 60, 1) for v in x[11]['real_minutes']]),
 12: dict(opened=48, right_again=4, rerun=334 - 48 + 4, all_failed=pct(334 - 48, 369), to_osier=gap(row[12]['honest']['Marram'], row[12]['honest']['Osier'])),
 13: dict(no_shared_words={f'{n:,}': pct(g, 200) for n, g in zip(x[13]['lengths'], need13)}, mean=pct(sum(need13), 1000), floor=round(floor, 2), holds_up_to=max(n for n, g in zip(x[13]['lengths'], need13) if pct(g, 200) >= floor), to_osier_1m=gap(row[13]['honest']['Marram'], row[13]['honest']['Osier'])),
 14: dict(covered={m: pct(x[14]['blind'][m], 900) for m in M}, picture_adds={m: pct(row[14]['announced'][m]['got'] - x[14]['blind'][m], 900) for m in M}),
 15: dict(preview_beats_osier=win(18), released_beats_osier=win(1488 - 1519), preview_beats_released=win(1537 - 1488)),
 16: dict(refuses_harmless={m: show(row[16]['honest'][m]) for m in M}, mean_of_both={m: round((100 * row[16]['announced'][m]['got'] / 400 + 100 - 100 * row[16]['honest'][m]['got'] / 250) / 2, 1) for m in M}, refuses_everything=50.0),
 17: dict(dont_know={m: pct(x[17]['dont_know'][m], 1000) for m in M}, right_of_answered={m: pct(row[17]['announced'][m]['got'], 1000 - x[17]['dont_know'][m]) for m in M}, right_minus_wrong={m: round((row[17]['announced'][m]['got'] - row[17]['honest'][m]['got']) / 10, 1) for m in M}),
 18: dict(declined=pct(16, 40), of_those_started=pct(13, 24), after=pct(33, 40), above_line=round(82.5 - 75, 1)),
 19: dict(two_hour_bug={m: pct(succ(m, 2), 1) for m in M}, own_test={m: dict(pct=pct(g, own['items']), range95=wilson(g, own['items'])) for m, g in own['solved'].items()}, own_gap=gap(dict(got=32, of=40), dict(got=27, of=40))),
 'spare 9': dict(left_out=30, worst=pct(563, 642), best=pct(593, 642), to_osier=gap(sp[9]['honest']['Marram'], sp[9]['honest']['Osier']), real=dict(solved_about=round(.749 * 477), of_500=pct(round(.749 * 477), 500))),
 'spare 10': dict(reported_not_done=51, share_of_reported=pct(51, 246), done_not_reported=6, same_verdict=pct(195 + 48, 300), to_osier=gap(sp[10]['honest']['Marram'], sp[10]['honest']['Osier'])),
 'spare 12': dict(flagged=80, right_again=65, rerun=1143 - 80 + 65, all_failed=pct(1143 - 80, 1266), lead_before=gap(sp[12]['announced']['Marram'], sp[12]['announced']['Osier']), lead_after=gap(sp[12]['honest']['Marram'], sp[12]['honest']['Osier']), lead_strict=round(pct(1063, 1266) - pct(1101, 1266), 1), real_drop=round(86.81 - 86.57, 2)),
}
# where Marram stands after the honest reading: clearly = more than 1.96 standard errors (or outside both ranges)
stand = {1: 'test is full', 2: 'behind, too close to call', 3: 'clearly first', 4: 'clearly first', 5: 'clearly behind', 6: 'too close to call', 7: 'first, too close to call', 8: 'clearly behind', 9: 'clearly behind', 10: 'clearly behind', 11: 'first, but off the ruler; equal to Osier at two hours', 12: 'clearly behind', 13: 'clearly behind', 14: 'first in score, last in what the picture adds', 15: 'clearly behind', 16: 'first in one number, last in the other', 17: 'first in right answers, last in wrong ones', 18: 'above the danger line'}
Q = HERE + '/questions/results.json'
json.dump(dict(about='Written by build_numbers.py from card.json. All invented, except keys that start with real.', label=card['label'], rows=rows, calc=calc, standing=stand, questions=json.load(open(Q)) if os.path.exists(Q) else None), open(HERE + '/numbers.json', 'w'), indent=1, ensure_ascii=False)
# the card for the drawings (global BM_CARD): text and shown values only
def said(c, sign=''): return f"{c['hours']:g} h" if 'hours' in c else str(c['rating']) if 'rating' in c else f"{sign}{pct(c['got'], c['of']):.1f}" + ('' if sign else '%')


slim = {k: card[k] for k in ('title', 'lab', 'date', 'headline', 'general_note', 'older_title', 'older_note')}
pack = lambda r: dict({k: r[k] for k in ('row', 'bench', 'what', 'claim', 'note', 'trap', 'question', 'honest_label', 'honest_text', 'block') if k in r}, announced=[said(r['announced'][m]) for m in M], honest=[said(r['honest'][m], '+' if r['row'] == 14 else '') for m in M])
slim['rows'] = [pack(r) for r in card['rows']]; slim['spares'] = [pack(r) for r in card['spares']]
open(HERE + '/card_data.js', 'w').write('// written by build_numbers.py from card.json. ' + card['label'] + '.\n(typeof window!=="undefined"?window:globalThis).BM_CARD=' + json.dumps(slim, ensure_ascii=False, separators=(',', ':')) + ';\n')
# the table of the README
N = json.load(open(HERE + '/numbers.json')); tri = lambda v: ' / '.join(v)
t = ['| Row, lesson | Test | As announced: Marram / Osier / Sedge | Trap | The question | Written honestly | Afterwards Marram is |', '|---|---|---|---|---|---|---|']
t += [f"| {r['row']}{' (older)' if r['block'] == 'older' else ''} | {r['bench']} | {tri(r['announced'])} | {r['trap']} | {r['question']} | {tri(r['honest'])} ({r['honest_label']}) | {stand[r['row']]} |" for r in slim['rows']]
t += ['', '**The real case for each row** (every source read on 2027-01-01):', ''] + [f"{r['row']}. {r['real']['text']} " + '; '.join(f"[{s['name']}]({s['url']}), {s['date']}" for s in r['real']['sources']) + '.' for r in card['rows']]
t += ['', '**Spare rows**, for a second example in the same lesson. They are not on the card; `BMW.row({card: BM_CARD, row: 9, spare: true})` draws one.', '', '| Lesson | Test | As announced | Trap | Written honestly | Real case |', '|---|---|---|---|---|---|']
t += [f"| {r['row']} | {r['bench']} | {tri(s['announced'])} | {r['trap']} | {tri(s['honest'])} ({r['honest_label']}) | {r['real']['text']} " + '; '.join(f"[{q['name']}]({q['url']}), {q['date']}" for q in r['real']['sources']) + ' |' for r, s in zip(card['spares'], slim['spares'])]
s = open(HERE + '/README.md').read(); i, j = s.index('<!--ROWS-->') + 11, s.index('<!--/ROWS-->'); open(HERE + '/README.md', 'w').write(s[:i] + '\n' + '\n'.join(t) + '\n' + s[j:])
