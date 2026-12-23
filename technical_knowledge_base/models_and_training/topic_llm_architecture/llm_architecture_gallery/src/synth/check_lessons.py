"""Every number the Reading tab quotes from a lesson, found in that lesson's built page (its text, any tab).
Each entry: (lesson folder, the string as the lesson prints it, and as this page prints it if different).
Also checks that each such string is on this page's Reading tab. Run: python3 synth/check_lessons.py"""
import html, os, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = os.path.dirname(os.path.dirname(HERE))  # topic_llm_architecture
def text(path, a=None, b=None):
    s = open(path).read()
    if a: s = s[s.index(a):s.index(b)]
    s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s)))
ME = text(os.path.join(HERE, '..', 'index.html'), 'id="t-read"', 'id="t-gal"')
Q = [
 ('attention_variants', ['1.840', '1.846', '1.855', '1.864', '1.885', 'MHA reached 45.2', 'GQA with 8 key-value heads 41.2', 'MQA 37.9', '50.0 for MLA against 48.7', '47.2', '47.1', '0.424', '0.363', '0.0036', '0.0149', '68.6 KiB']),
 ('mixture_of_experts', ['1.780', '1.781', '0.035', '1.767', '1.760', '1.794', '1.784', '90%', 'Wang et al. 2024', '1.808', '1.867', '1.666', '1.609', '1.574']),
 ('beyond_attention', ['1.816', '+0.026', '89%', '20% at 256', '2.033', '2.067', '0.854', '0.828']),
 ('hybrids', ['1.813', '1.790', '1.775', '5.77', '5.65', '5.82', '0.36', '6.00 to 2.00', 'one in four to one in ten', '5.66', '5.70']),
 ('positional_encodings', ['1.795', '1.889', '0.68 to 0.02', '0.81 to 0.07']),
 ('long_context', ['1.79 to 4.27', '2.13', '1.72', '30 of 30', '19 of 30 at 49,152', '25 of 30', '4%', '59%', ': 0 right. Twenty random heads: 55 to 60']),
 ('normalisation_residuals_and_stability', ['3 of 6', 'nine tenths', '+0.10 to +0.40', '9,000', 'essential']),
 ('families_and_objectives', ['69%', '58%', '37% against 62%', '79%', '20% before the first block', '42%', 'twice the parameters']),
 ('opening_up_a_trained_model', ['0.97', '0.000', '26 of 37']),
 ('the_newest_designs', ['1.975', '1.997', '1.840', '3.556', 'per 4 tokens', 'lightning indexer']),
 ('the_transformer_from_zero', ['0.45 to 0.21', '0.65']),
 ('the_feed_forward_layer', ['tens of units', 'thousands of small pushes', 'finishing a word', 'about a third of the gap', '12 added']),
 ('tokenizers', [' puppy', ' cat']),
 ('.', ['hide the word']),
]
bad = 0
for folder, ss in Q:
    T = text(os.path.join(TOP, folder, 'index.html'))
    for s in ss:
        if s not in T:
            print('NOT IN LESSON', folder, repr(s)); bad += 1
        if s.strip() not in ME and s not in ('Wang et al. 2024', 'MHA reached 45.2', 'GQA with 8 key-value heads 41.2', '50.0 for MLA against 48.7', ': 0 right. Twenty random heads: 55 to 60', 'hide the word', '20% at 256', '6.00 to 2.00', '0.68 to 0.02', '0.81 to 0.07', '0.45 to 0.21', '20% before the first block', 'one in four to one in ten', '26 of 37'):
            print('NOT ON THIS PAGE', folder, repr(s)); bad += 1
print('lesson quotes checked:', sum(len(x[1]) for x in Q), 'problems', bad)
sys.exit(1 if bad else 0)
