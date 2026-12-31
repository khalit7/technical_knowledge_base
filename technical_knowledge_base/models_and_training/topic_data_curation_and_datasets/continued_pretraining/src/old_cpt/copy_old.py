"""One-off (2026-12-28): copy the published Data mixing page's continued-pretraining units (HEAD 3b82b89ed, sections
mx2-s6 and mx2-s7, the CPT part of mx2-s8, the CPT recipes tab) and the root Mixing lab's mx-s6 into this page's
Advanced tab, with ids, figures and scripts kept. Edits: headings renumbered A1 to A9; references to the old page's own
sections pointed at lessons 11 and 12; one sentence with a personal detail rewritten without it
(privacy rule, decisions.md 2026-12-28). Input: `git show HEAD:<path>` copies in $OLD (default ~/kb_data/data/l13/old/dm,
the data_mixing folder) and $ROOT_MIX (the root's 34_tab_mix_d.html). Writes parts/30_tab_adv_b.html ... _e.html."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PARTS = os.path.join(HERE, "..", "parts")
OLD = os.path.expanduser(os.environ.get("OLD", "~/kb_data/data/l13/old/dm")) + "/src/parts"
d = open(os.path.join(OLD, "20_read_d.html")).read()
e = open(os.path.join(OLD, "20_read_e.html")).read()
root = subprocess.run(["git", "show", "HEAD:technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/parts/34_tab_mix_d.html"],
                      capture_output=True, text=True, cwd=HERE, check=True).stdout

def rep(s, a, b, n=1):
    assert s.count(a) == n, (a, s.count(a)); return s.replace(a, b)

d = rep(d, '<h2>6. Continued pretraining: the same split, made later</h2>', '<h2>A1. Continued pretraining against its neighbours, and when it is worth it</h2>\n<p class="ms-from">Extends sections 1 and 2. From the former Data mixing page, section 6 (with the former CPT page it absorbed), kept unchanged except where noted in <code>src/README.md</code>.</p>')
d = rep(d, '(OLMo 2: 50B tokens; section 5 here, and Pretraining, section 5)', '(OLMo 2: 50B tokens; lesson 12, Choosing weights with small proxy runs; stages and annealing, and Pretraining, section 5)')
d, n = re.subn(r'A domain-specific [^.:]*? followed the usual shape: select', 'Domain projects usually follow the same shape: select', d); assert n == 1   # a sentence with a personal detail
d = rep(d, 'with a private in-house benchmark. Every step of that shape is below.', 'often with a private in-house benchmark. Every step of that shape is below.')
d = rep(d, '<h3>6a. Forgetting, watched</h3>', '<h2>A2. Forgetting, watched on a character-level toy</h2>\n<p class="ms-from">Extends sections 2 and 5: the old page\'s own replay experiment (Apple M1 Pro, October 2026), a smaller and older cousin of sparrow\'s runs.</p>')
d = rep(d, 'All nine runs per seed are in the toy block of 6b.', 'All nine runs per seed are in the toy block of A3.')
d = rep(d, '<h3>6b. The two levers: replay and the re-warmed peak</h3>', '<h2>A3. The two levers on the toy and in the papers: replay and the re-warmed peak</h2>\n<p class="ms-from">Extends sections 4 and 5.</p>')
d = rep(d, '(section 1) become part of your CPT mix', '(lesson 11) become part of your CPT mix')
d = rep(d, 'compare "No replay, peak 0.1×" with "No replay" in 6a.', 'compare "No replay, peak 0.1×" with "No replay" in A2.')
d = rep(d, '<h3>6c. Schedules that resume without re-warming</h3>', '<h2>A4. Schedules that resume without re-warming</h2>\n<p class="ms-from">Extends section 4.</p>')
d = rep(d, '<h3>6d. Choosing the ratio: the CMR and D-CPT laws</h3>', '<h2>A5. Choosing the ratio: the CMR and D-CPT laws in detail</h2>\n<p class="ms-from">Extends section 7.</p>')
d = rep(d, '<h3>6e. What labs did</h3>', '<h2>A6. What labs did</h2>\n<p class="ms-from">Extends sections 6 and 7 and the At scale boxes.</p>')
# section 7 (checklist) and the CPT items of section 8 (common mistakes, one interview question)
s7 = e[e.index('<section id="mx2-s7">'):e.index('<section id="mx2-s8">')]
s7 = rep(s7, '<h2>7. Checklist for a CPT run</h2>', '<h2>A7. The old page\'s checklist for a CPT run</h2>\n<p class="ms-from">From the former Data mixing page, section 7; the lesson\'s own checklist is in its summary.</p>')
s7 = rep(s7, 'compute each source\'s epochs (section 1)', 'compute each source\'s epochs (lesson 11)')
mist = re.findall(r'<details class="mist"><summary>(?:Copying a published mixture or mixture ratio|Continuing the chat model instead of the base|No general evaluation until the end of a CPT run|Blaming the learning rate for all the forgetting|Comparing losses across tokenizers or scales|Reading a headline budget as a run cost|How do you pick the replay ratio for a legal-domain continued pretraining\?)</summary>.*?</div></details>', e)
assert len(mist) == 7, len(mist)
s8 = ('<section id="mx2-s8-cpt">\n<h2>A8. Common mistakes in a CPT run, and one interview question</h2>\n<p class="ms-from">The continued-pretraining items of the former Data mixing page\'s section 8 (its mixing items stay with lesson 11).</p>\n'
      + "\n".join(mist[:6]) + '\n<h3>Interview question</h3>\n' + mist[6] + '\n</section>\n')
rs = root[root.index('<section id="mx-s6">'):root.index('<section id="mx-s7">')]
rs = rep(rs, '<h2>Continued pretraining: how much domain data before the model forgets</h2>', '<h2>A9. The course root\'s Mixing lab note on continued pretraining</h2>\n<p class="ms-from">From the root\'s Mixing lab, section mx-s6, kept as it was.</p>')
rs = rep(rs, '{{Data mixing|n:3c65c17b0d0d819ea5d6c59471e66875}}, section 6, owns CPT: forgetting, re-warming, schedules and a CMR calculator with these ratios; this lab\'s bar chart of them was retired on 2026-10-24.',
         'This lesson now owns CPT (its Reading and sections A1 to A8 above, with the CMR calculator in A5); the lab\'s bar chart of these ratios was retired on 2026-10-24.')
# the CMR calculator moves to Reading section 7 (parts/20_read_e.html holds the same card); A5 keeps a pointer
i = d.index('<div class="card" id="cmCard">'); j = d.index('</div></div></div></div>', i) + len('</div>')
cm = d[i:j]
d = d[:i] + '<div class="card"><p class="small">The CMR calculator that stood here is now beside Reading section 7, {{Critical mixture ratio|#t-read}}.</p></div>' + d[j:]
open(os.path.join(HERE, "cmcard.html"), "w").write(cm)
open(os.path.join(PARTS, "30_tab_adv_b.html"), "w").write(d)
open(os.path.join(PARTS, "30_tab_adv_c.html"), "w").write(s7 + s8)
open(os.path.join(PARTS, "30_tab_adv_d.html"), "w").write(rs)
print("ok", len(d), len(s7 + s8), len(rs))
