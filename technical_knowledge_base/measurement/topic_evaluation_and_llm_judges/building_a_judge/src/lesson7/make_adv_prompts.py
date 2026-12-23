"""Writes src/parts/30_tab_adv_a.html: the Advanced tab's opening and every prompt of this lesson, word for word from
jobs7.py (so the page cannot drift from the prompts that ran). Run: python3 make_adv_prompts.py"""
import html
import os

import jobs7 as J

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
W = "{the three words}"
S = J.STORIES.format(a="{story A}", b="{story B}")


def block(title, text):
    return f'<details class="ev-why"><summary>{title}</summary><pre class="ev-prompt">{E(text.strip())}</pre></details>\n'


qs = "\n".join(f"{i + 1}. " + q.format(w0="{word 1}", w1="{word 2}", w2="{word 3}") for i, q in enumerate(J.CHECK_Q))
parts = [
    ("Lesson 6's prompt (the baseline; Claude and Qwen)", J.CRIT_1.format(w=W) + J.TAIL_R.format(a="{story A}", b="{story B}")),
    ("The reference block (added before the stories)", J.REF.format(r="{the dataset's story}")),
    ("Verdict only (no comparison first)", J.CRIT_1.format(w=W) + J.TAIL_NOREASON.format(a="{story A}", b="{story B}")),
    ("The anchored rubric (Qwen's rubric lever; with the reference block, the gold slice's prompt to Opus)",
     J.RUBRIC.format(w=W) + J.TAIL_RUBRIC.format(a="{story A}", b="{story B}")),
    ("The checklist", J.CHECK_HEAD.format(w=W) + J.CHECK_TAIL.format(a="{story A}", b="{story B}", qs=qs)),
]
out = ['<div class="tab" id="t-adv" role="tabpanel" hidden>\n<style>#t-adv .ev-prompt{white-space:pre-wrap;font-size:12.5px;'
       'background:var(--soft);border:1px solid var(--line);border-radius:8px;padding:10px 12px;margin:6px 0}</style>\n',
       '<section id="l7a-prompts">\n<h2>The prompts, word for word</h2>\n',
       '<p class="small"><b>In the lesson:</b> sections 1, 3 and 4. Every judge got the same system message: "'
       + E(J.SYS_R) + '" Braces mark what is filled in for each pair; each pair is judged twice, the stories swapped.</p>\n']
out += [block(t, x) for t, x in parts]
out.append('<p><b>How the checklist becomes a verdict.</b> A script, not the judge, compares the two rows of answers: a story '
           'with yes to all three word questions beats one without; otherwise the story with more yes answers to questions 4 '
           'to 8 wins, and equal counts are a tie. A reply not in the required form is unreadable.</p>\n')
out.append('<p class="ev-src">Prompts: <code>src/lesson7/jobs7.py</code>; this block is written from it by '
           '<code>make_adv_prompts.py</code>. The rubric\'s four anchors are quoted from the 20 pairs of the dev slice '
           '(requests 26, 6 and 1; the last from lesson 0\'s run without the brake on request 1).</p>\n</section>\n')
open(os.path.join(HERE, "../parts/30_tab_adv_a.html"), "w").write("".join(out))
print("written")
