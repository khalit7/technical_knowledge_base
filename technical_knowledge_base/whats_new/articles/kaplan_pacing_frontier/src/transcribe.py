"""Transcribe the article's four chart datasets, and Epoch's public ECI for the same models, into inputs/figures.json.

usage (from this src/ folder; neither download enters the repo):
  curl -sL -A 'Mozilla/5.0' https://www.anthropic.com/research/measuring-capabilities-pacing-frontier -o <scratch>/post.html
  curl -sL https://epoch.ai/data/benchmark_data.zip -o <scratch>/bd.zip && unzip <scratch>/bd.zip -d <scratch>/bd
  python3 -I transcribe.py <scratch>/post.html <scratch>/bd/epoch_capabilities_index/eci_scores.csv 2026-12-07

The article's charts are drawn in the browser from CSV strings in the page's data payload (each chart's "data" field,
or a referenced text chunk); the hover labels (aria-label) repeat the same values rounded. Every value here is the
chart's own number, so nothing is read off an image. Epoch's ECI (CC BY 4.0) is kept only for the models the article names.
"""
import csv, json, re, sys

post, eci_csv, read = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(post, encoding='utf-8').read()


def rows(csvtext):
    lines = [l for l in csvtext.strip().split('\n') if l]
    head = lines[0].split(',')
    return [dict(zip(head, l.split(','))) for l in lines[1:]]


# Figure 1 (Anthropic loss over time) and Figure 2 (AECI over time) are referenced text chunks 69 and 6a
chunks = {}
for m in re.finditer(r'(6[9a]):T[0-9a-f]+,', t):
    s = t[m.end():m.end() + 6000]
    s = s.encode().decode('unicode_escape').encode('latin1').decode('utf-8')
    s = re.split(r'(?<=\d{4})(?=6a:T|c:\[)', s)[0]
    chunks[m.group(1)] = s
# Figure 1 (OpenAI loss), Figure 3 (both panels) and Figure 4 are inline "data" strings
inline = [d.replace('\\\\n', '\n').replace('\\n', '\n') for d in re.findall(r'\\"_type\\":\\"chart\\",\\"animate\\":true,\\"chartType\\":\\"line\\",\\"data\\":\\"(series,[^"]*?)\\"', t)]
assert len(inline) == 4, len(inline)
num = lambda r, k: float(r[k])
F = {
    '_doc': 'Written by transcribe.py from the article page (read %s) and Epoch AI eci_scores.csv (read %s, CC BY 4.0). Do not edit by hand.' % (read, read),
    'fig1_anthropic_loss': [{'s': r['series'], 'date': num(r, 'x'), 'loss': num(r, 'y'), 'm': r['label'], 'mo': r['xLabel']} for r in rows(chunks['69'])],
    'fig1_openai_loss': [{'s': r['series'], 'date': num(r, 'x'), 'loss': num(r, 'y'), 'm': r['label'], 'mo': r['xLabel']} for r in rows(inline[0])],
    'fig2_aeci': [{'s': r['series'], 'date': num(r, 'x'), 'aeci': num(r, 'y'), 'm': r['label'], 'mo': r['xLabel']} for r in rows(chunks['6a'])],
    'fig3_anthropic': [{'s': r['series'], 'loss': num(r, 'x'), 'aeci': num(r, 'y'), 'm': r['label']} for r in rows(inline[1])],
    'fig3_openai': [{'s': r['series'], 'loss': num(r, 'x'), 'aeci': num(r, 'y'), 'm': r['label']} for r in rows(inline[2])],
    'fig4_audit': [{'m': n, 'score': num(r, 'y'), 'bar': num(r, 'error')} for n, r in zip(['Haiku 5.5', 'Sonnet 5.5', 'Opus 5.5', 'Fable 5.2'], rows(inline[3]))],
}
# every model the article's charts name that Epoch also scores (Epoch's name on the left, the article's on the right).
# Epoch has no entry for Claude 1, Mythos Preview, Opus 4.1 (no thinking), the internal Anthropic models or OpenAI's unreleased one.
WANT = {'GPT-4 (Mar 2023)': 'GPT-4', 'GPT-4 Turbo (Nov 2023)': 'GPT-4 Turbo', 'GPT-4o (May 2024)': 'GPT-4o', 'o1-preview': 'o1-preview',
        'o1': 'o1', 'o3': 'o3', 'GPT-4.1': 'GPT-4.1', 'GPT-4.5': 'GPT-4.5', 'GPT-5': 'GPT-5', 'GPT-5.2': 'GPT-5.2', 'GPT-5.4': 'GPT-5.4',
        'GPT-5.5': 'GPT-5.5', 'GPT-5.6 Sol': 'GPT-5.6 Sol', 'GPT-6 Astra': 'GPT-6 Astra', 'GPT-6.2 Astra': 'GPT-6.2 Astra',
        'Claude 2': 'Claude 2', 'Claude 3 Opus': 'Claude 3 Opus', 'Claude 3.5 Sonnet': '3.5 Sonnet', 'Claude 3.5 Sonnet (October 2024)': '3.6 Sonnet',
        'Claude 3.7 Sonnet': '3.7 Sonnet', 'Claude Opus 4': 'Opus 4', 'Claude Sonnet 4.5': 'Sonnet 4.5', 'Claude Opus 4.5': 'Opus 4.5',
        'Claude Opus 4.6': 'Opus 4.6', 'Claude Opus 4.7': 'Opus 4.7', 'Claude Opus 4.8': 'Opus 4.8', 'Claude Fable 5': 'Fable 5',
        'Claude Opus 5': 'Opus 5', 'Claude Fable 5.1': 'Fable 5.1', 'Claude Opus 5.5': 'Opus 5.5', 'Claude Fable 5.2': 'Fable 5.2'}
F['epoch_eci'] = [{'m': WANT[r['Model']], 'epoch': r['Model'], 'eci': float(r['eci']), 'lo': float(r['eci_ci_low']) if r['eci_ci_low'] else None,
                   'hi': float(r['eci_ci_high']) if r['eci_ci_high'] else None, 'date': r['date']}
                  for r in csv.DictReader(open(eci_csv, encoding='utf-8')) if r['Model'] in WANT]
assert len(F['epoch_eci']) == len(WANT), sorted(WANT.keys() - {r['epoch'] for r in F['epoch_eci']})
json.dump(F, open('inputs/figures.json', 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
print({k: len(v) for k, v in F.items() if k != '_doc'})
