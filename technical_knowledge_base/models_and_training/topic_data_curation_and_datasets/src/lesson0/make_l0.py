"""Lesson 0's generated parts (run by src/build.sh before it assembles the page):
  parts/22_js_l0_data.js       window.L0D: the comparisons (l0_numbers.json) and the five raw-pool pages (l0_pages.json)
  parts/20_read_v_course.html  the course list: ONE list of lessons below (parts, questions), titles and ids from pages.json,
                               each lesson's reading time read from its own built header (so check_times.py keeps it right).
When lesson 20 is published: add its Notion id to LINK_LATER (or it is picked up from pages.json by its path) and rebuild.
usage: python3 src/lesson0/make_l0.py"""
import json, re, html
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent
PAGE = SRC.parent
REPO = PAGE.parents[2]
PAGES = json.loads((REPO / 'technical_knowledge_base/pages.json').read_text())['pages']
BY_PATH = {p['path']: p for p in PAGES}
D = 'technical_knowledge_base/models_and_training/topic_data_curation_and_datasets'

# (part title, [(lesson number, folder, the question it answers)])
COURSE = [
    ('The raw material and the yardstick', [
        (1, 'pretraining_corpora', 'What does a crawl hold, and how do we count it?'),
        (2, 'judging_a_dataset', 'How do we compare two datasets, and when can we not tell?')]),
    ('From a page to clean text', [
        (3, 'extraction_and_filtering', "Which part of a page's HTML is the page's own text?"),
        (4, 'language_id_and_rule_filters', 'What does each filter remove, rightly and wrongly?')]),
    ('Copies', [
        (5, 'deduplication', 'Which pages are exact copies, and what does removing them buy?'),
        (6, 'near_duplicates_minhash_lsh', 'How do we find pages that are almost the same, among millions?')]),
    ('Choosing the best pages', [
        (7, 'quality_classifiers_and_data_selection', 'Can a cheap classifier pick the pages worth training on?'),
        (8, 'llm_graded_quality_and_selection', "Do a language model's grades, or its surprise, pick better pages?")]),
    ('What must leave', [
        (9, 'decontamination_pii_and_governance', "How do we keep the tests' questions out of the training data?"),
        (10, 'personal_data_licences_and_opt_outs', 'What else must go, and what does removing it cost?')]),
    ('Mixing, and text written by models', [
        (11, 'data_mixing', 'How much of each source, and how often may a source repeat?'),
        (12, 'proxy_mixtures_and_annealing', 'How do small runs choose the weights, and what does a last stage on the best data buy?'),
        (13, 'continued_pretraining', 'How does a finished model learn a new domain without forgetting?'),
        (14, 'synthetic_data', 'When does text rewritten or written by a model help?'),
        (15, 'model_collapse', "What happens when models train on models' output?")]),
    ('Post-training data', [
        (16, 'post_training_data', 'What makes a good instruction and answer?'),
        (17, 'preferences_rewards_and_environments', 'Where do preference pairs, checkable rewards and environments come from?')]),
    ('To the GPUs', [
        (18, 'storage_and_loading', 'How are documents stored as tokens the trainer can read?'),
        (19, 'feeding_the_trainer', 'How is the data shuffled, streamed and resumed on many GPUs?')]),
    ('Read last', [
        (20, 'choosing_a_data_recipe', 'How do the steps fit into one recipe for your run?')]),
]
LINK_LATER = {}   # lesson number: Notion id, for a lesson not yet in pages.json
HDR = re.compile(r'Reading:\s*(\d+)\s*min(?:,\s*plus\s*(\d+)\s*in closed (?:details|asides))?')


def lesson(folder):
    path = f'{D}/{folder}'
    built = (REPO / path / 'index.html').read_text(errors='ignore')
    m = HDR.search(built)
    if not m:
        raise SystemExit(f'make_l0: no reading time in the header of {path}')
    title = re.search(r'<h1>(.*?)</h1>', built, re.S).group(1).strip()
    p = BY_PATH.get(path)
    return (p['title'] if p else html.unescape(title)), (p['id'] if p else None), m.group(1)


def course_html():
    out = ['<!-- written by src/lesson0/make_l0.py from its COURSE list, pages.json and each lesson\'s own header; do not edit -->',
           '<div class="l0-course" id="l0-course">']
    for part, rows in COURSE:
        out.append(f'<h3 class="l0-part">{html.escape(part, quote=False)}</h3><ol class="l0-lessons">')
        for n, folder, q in rows:
            title, pid, mins = lesson(folder)
            pid = pid or LINK_LATER.get(n)
            t = html.escape(title, quote=False).replace('|', '&#124;')
            link = f'{{{{{t}|n:{pid}}}}}' if pid else f'<b>{t}</b> <span class="l0-mute">(being published)</span>'
            out.append(f'<li value="{n}"><span class="l0-n">{n}</span><div>{link} {mins} min<br><span class="l0-q">{html.escape(q, quote=False)}</span></div></li>')
        out.append('</ol>')
    out.append('</div>')
    return '\n'.join(out) + '\n'


def data_js():
    num = json.loads((HERE / 'l0_numbers.json').read_text())
    pages = json.loads((HERE / 'l0_pages.json').read_text())
    keep = {k: num[k] for k in ('recipes', 'raw_wet_epochs', 'wet', 'traf_noqual', 'traf_fineweb', 'noqual_vs_fineweb')}
    return ('// written by src/lesson0/make_l0.py from src/lesson0/l0_numbers.json and l0_pages.json; do not edit by hand\n'
            'window.L0D=' + json.dumps({'num': keep, 'pages': pages}, ensure_ascii=False, separators=(',', ':')) + ';\n')


if __name__ == '__main__':
    (SRC / 'parts' / '20_read_v_course.html').write_text(course_html())
    (SRC / 'parts' / '22_js_l0_data.js').write_text(data_js())
    print('make_l0: course list and data written')
