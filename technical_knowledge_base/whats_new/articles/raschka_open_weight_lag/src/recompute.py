"""Recompute every lag in the post from public release dates, and the same lags under other dating rules.

  python3 src/recompute.py        (from the page folder; writes src/inputs/lags.json, which mk_article.py ships to the
                                   page as window.ARTICLE.lags and check_page.mjs compares with the figures and prose)

The post prints nine lags in its chart (four in its text) and two lags on 3 December. It names the matching proprietary
model only for Kimi K3.1 Pro (Claude Fable 5.1) and Amazon Ergo (Claude Fable 5). For the other seven, the match below
is the proprietary release that sits exactly the printed number of days before the open-weight release (every one is
a known frontier release, and each sits where the post's chart draws that model's horizontal line start). Release dates
are the labs' own announcement or Hugging Face dates, listed with their source in RELEASES. Scores are only those the
post or Artificial Analysis print; nothing is read from the post's raster chart except where ALT says "about".

Alternatives (each one rule changed, everything else as the post):
  - continuous availability: Claude Fable 5 was public 9 to 12 June 2026, suspended for all customers, and back on
    1 July (the post's chart marks it); counting from 1 July moves Ergo's match date.
  - first public access instead of weights: Kimi K3 was usable through Moonshot's API and app from 16 July 2026, its
    weights from 27 July.
  - three points lower: Ergo (323) sits about three points above Kimi K3, whose dot the post's chart puts on the 320
    gridline (read from figure, about); at that level the match is the earlier GPT-5.5 date.
  - another index: Epoch AI's Capabilities Index puts DeepSeek-R1 just over a month after o1 (released 5 December
    2024) and Llama 3.1 405B 71 days after GPT-4o (The Register, 4 December 2026, reading Epoch's data).
"""
import datetime as dt, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = dt.date.fromisoformat

# name, origin, weights public, printed lag (days), matched proprietary model, its release date, score if printed
ROWS = [
    ('Llama 3.1 405B', 'US', '2024-07-23', 71, 'GPT-4o', '2024-05-13', None),
    ('DeepSeek-R1', 'CN', '2025-01-20', 130, 'o1-preview', '2024-09-12', None),
    ('gpt-oss-120b', 'US', '2025-08-05', 133, 'Gemini 2.5 Pro', '2025-03-25', None),
    ('Kimi K2 Thinking', 'CN', '2025-11-06', 91, 'GPT-5', '2025-08-07', None),
    ('Kimi K2.5', 'CN', '2026-01-27', 173, 'GPT-5', '2025-08-07', None),
    ('Gemma 4 31B', 'US', '2026-04-02', 351, 'o3', '2025-04-16', None),
    ('Kimi K3', 'CN', '2026-07-27', 95, 'GPT-5.5', '2026-04-23', None),
    ('Kimi K3.1 Pro', 'CN', '2026-11-04', 64, 'Claude Fable 5.1', '2026-09-01', 337),
    ('Amazon Ergo', 'US', '2026-12-01', 175, 'Claude Fable 5', '2026-06-09', 323),
]
RELEASES = {  # where each date comes from (all public announcements)
    'Llama 3.1 405B': 'Meta, 23 July 2024', 'GPT-4o': 'OpenAI, 13 May 2024', 'DeepSeek-R1': 'DeepSeek, 20 January 2025',
    'o1-preview': 'OpenAI, 12 September 2024', 'gpt-oss-120b': 'OpenAI, 5 August 2025', 'Gemini 2.5 Pro': 'Google, 25 March 2025',
    'Kimi K2 Thinking': 'Moonshot, 6 November 2025', 'GPT-5': 'OpenAI, 7 August 2025', 'Kimi K2.5': 'Moonshot, 27 January 2026',
    'Gemma 4 31B': 'Google, 2 April 2026', 'o3': 'OpenAI, 16 April 2025', 'Kimi K3': 'Moonshot, weights 27 July 2026 (API 16 July)',
    'GPT-5.5': 'OpenAI, 23 April 2026', 'Kimi K3.1 Pro': 'Moonshot, weights 4 November 2026 (the post)',
    'Claude Fable 5.1': 'Anthropic, 1 September 2026 (the post)', 'Amazon Ergo': 'Amazon, 1 December 2026 (the post)',
    'Claude Fable 5': 'Anthropic, 9 June 2026 (the post); suspended 12 June to 1 July',
}
ASOF = '2026-12-03'
days = lambda a, b: (D(b) - D(a)).days

rows = []
for n, o, w, lag, m, md, sc in ROWS:
    got = days(md, w)
    assert got == lag, (n, got, lag)  # every printed lag reproduces to the day
    rows.append({'n': n, 'o': o, 'w': w, 'lag': lag, 'm': m, 'md': md, 'sc': sc})
asof = {r['n']: days(r['md'], ASOF) for r in rows if r['n'] in ('Kimi K3.1 Pro', 'Amazon Ergo')}
assert asof == {'Kimi K3.1 Pro': 93, 'Amazon Ergo': 177}, asof  # the post's table on 3 December
lags = sorted(r['lag'] for r in rows)
alt = [  # model, rule, lag, from, to
    ['Amazon Ergo', 'as published (Fable 5, 9 June)', 175, '2026-06-09', '2026-12-01'],
    ['Amazon Ergo', 'from Fable 5\'s return, 1 July', days('2026-07-01', '2026-12-01'), '2026-07-01', '2026-12-01'],
    ['Amazon Ergo', 'if it scored 3 points lower (GPT-5.5)', days('2026-04-23', '2026-12-01'), '2026-04-23', '2026-12-01'],
    ['Kimi K3', 'as published (weights, 27 July)', 95, '2026-04-23', '2026-07-27'],
    ['Kimi K3', 'from API launch, 16 July', days('2026-04-23', '2026-07-16'), '2026-04-23', '2026-07-16'],
    ['DeepSeek-R1', 'as published (Progress Index)', 130, '2024-09-12', '2025-01-20'],
    ['DeepSeek-R1', 'Epoch ECI (o1, 5 Dec 2024)', days('2024-12-05', '2025-01-20'), '2024-12-05', '2025-01-20'],
    ['Llama 3.1 405B', 'as published (Progress Index)', 71, '2024-05-13', '2024-07-23'],
    ['Llama 3.1 405B', 'Epoch ECI (GPT-4o)', 71, '2024-05-13', '2024-07-23'],
]
out = {'rows': rows, 'asof': asof, 'asof_date': ASOF, 'median': lags[len(lags) // 2], 'min': lags[0], 'max': lags[-1],
       'flagship_max': max(r['lag'] for r in rows if r['n'] != 'Gemma 4 31B'),
       'cn_us_gap': asof['Amazon Ergo'] - asof['Kimi K3.1 Pro'], 'alt': alt, 'sources': RELEASES}
assert out['median'] == 130 and out['flagship_max'] == 175 and out['cn_us_gap'] == 84
json.dump(out, open(os.path.join(HERE, 'inputs', 'lags.json'), 'w'), indent=1)
print('all 9 printed lags reproduce; on 3 Dec:', asof, '; median', out['median'], '; alternatives',
      [(a[0], a[2]) for a in alt])
