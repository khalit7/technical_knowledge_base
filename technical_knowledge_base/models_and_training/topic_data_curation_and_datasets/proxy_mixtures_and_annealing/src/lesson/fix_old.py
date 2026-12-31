"""Lesson 12: corrections to the units copied by make_old.py (expert read v1, fix list 1, 2026-12-30). Run after make_old.py;
idempotent (a replacement already made is skipped). The older pages themselves are not edited."""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "parts")
L11 = "{{Data mixing, curricula and continued-pretraining ratios|n:3c65c17b0d0d819ea5d6c59471e66875}}"
FIX = {
 "37_tab_adv_old.html": [
  ("on reference weights, usually the natural shares.", "on fixed weights (on The Pile, its default weights, set by document counts; on GLaM's sources, equal weights)."),
  ("take a batch with an equal number of examples from each domain;", "take a batch drawn with equal weights on every domain;"),
  ("They chose this form over three alternatives by fit quality (§3.2), then", "Of the forms they tried, two fitted equally well and this one was kept for having fewer coefficients (Table 1); they then"),
  ("Score 100,000 random mixtures with the regression, average the best 128, and train", "Score 100,000 random mixtures with the regression, average the best ones (the paper says the top 100; its released notebook the top 128), and train"),
  ("That is why RegMix averages the top 128 of 100,000 sampled mixtures instead of taking an argmin", "That is why RegMix averages the best mixtures (top 100 in the paper, top 128 of 100,000 in its notebook) instead of taking an argmin"),
  ("<b>Go deeper.</b> " + L11 + ": domains, weights and epochs (section 1), repetition (2), proxy methods with a measured DoReMi run and the mixing-law fitter (3), loaders hitting the weights (4), stages and mid-training (5), continued pretraining and its ratios (6), a CPT checklist (7); its Token-budget planner tab plans stages.",
   "<b>Go deeper.</b> The October page was rebuilt as lesson 11, {{Mixing sources: weights, repetition and epochs|n:3c65c17b0d0d819ea5d6c59471e66875}} (weights, repetition, its Token-budget planner tab), this lesson (proxy methods, stages) and lesson 13, Continued pretraining: adding a domain without forgetting; the section numbers in this box are the October page's."),
  ("DoReMi, RegMix, Data Mixing Laws: {{Data mixing|n:3c65c17b0d0d819ea5d6c59471e66875}}, section 3).", "DoReMi, RegMix, Data Mixing Laws: this lesson, sections 4 to 6)."),
  ("{{Data mixing|n:3c65c17b0d0d819ea5d6c59471e66875}}, section 6, owns CPT (forgetting, re-warming, schedules, the CMR calculator) and section 7 is its checklist.", "Lesson 13, Continued pretraining: adding a domain without forgetting, will own CPT (forgetting, re-warming, schedules)."),
  ("(the root page's section 5)", "(the October root page's section 5; now lessons 7 and 8)"),
  ("(the root page's section 1 table)", "(the October root page's section 1 table)"),
  ("OLMo 2's did (Pretraining, section 5)", "OLMo 2's did (Pretraining a real model)"),
  ("OLMo 2's ablation (Pretraining, section 5)", "OLMo 2's ablation (Pretraining a real model)"),
  ("): final mix roughly 50% general knowledge, 25% maths and reasoning, 17% code, 8% multilingual; annealing", "): whole pretraining mix (not the anneal's) roughly 50% general knowledge, 25% maths and reasoning, 17% code, 8% multilingual; annealing"),
  ("Llama 3's final mix was roughly 50% general knowledge", "Llama 3's whole pretraining mix was roughly 50% general knowledge"),
 ],
 "54_js_mx_4more.js": [
  ("c==='Pile-CC'?'Web only':c", "c==='Pile-CC'?'Pile-CC only':c"),
 ],
 "38_tab_mix_a.html": [
  ("is on the child page " + L11 + ".", "was on the October child page, now lesson 11, {{Mixing sources: weights, repetition and epochs|n:3c65c17b0d0d819ea5d6c59471e66875}}, and this lesson's Advanced tab."),
 ],
}
for f, pairs in FIX.items():
    p = os.path.join(P, f); s = open(p).read()
    for a, b in pairs:
        if b in s and a not in s: continue
        assert a in s, (f, a[:70]); s = s.replace(a, b)
    open(p, "w").write(s)
print("ok")

# fix list 5 (2026-12-31): the copied Mixing lab's figures go into the split layout (text left, visual right), as verify_layout asks.
SP_L, SP_R, SP_E = '<div class="s3sp"><div class="s3L">\n', '</div><div class="s3R"><div class="s3side">\n', '\n</div></div></div>\n'
def split_lab():
    p = os.path.join(P, "38_tab_mix_c.html"); s = open(p).read()
    if 'class="s3sp"' not in s:
        L = s.split("\n"); i = L.index('<section id="mx-s2">'); j = L.index('<div class="mx-svg" id="mx-rm"></div>')
        fig = L[j:j + 2]; del L[j:j + 2]
        k = next(n for n in range(i, len(L)) if L[n] == "</section>")
        L[k] = SP_R + '<div class="card">\n' + "\n".join(fig) + "\n</div>" + SP_E + "</section>"
        L[i] = L[i] + "\n" + SP_L.rstrip("\n")
        open(p, "w").write("\n".join(L))
    p = os.path.join(P, "38_tab_mix_d.html"); s = open(p).read()
    if 'class="s3sp"' not in s:
        L = s.split("\n"); i = L.index('<section id="mx-s4">'); c = L.index('<div class="card" id="mx-st-card">')
        e = next(n for n in range(c + 1, len(L)) if L[n] == "</div>")
        h = L.index("<h3>How big is the final stage? It depends on the lab</h3>"); f = L.index('<div class="mx-svg" id="mx-late"></div>')
        k = next(n for n in range(h, len(L)) if L[n] == "</section>")
        card, fig, rest = L[c:e + 1], L[f:f + 2], [x for x in L[h:k] if x not in L[f:f + 2]]
        top = [L[i], SP_L.rstrip("\n")] + L[i + 1:c] + [SP_R.rstrip("\n")] + card + [SP_E.strip("\n")]
        low = [SP_L.rstrip("\n")] + rest + [SP_R.rstrip("\n"), '<div class="card">'] + fig + ["</div>", SP_E.strip("\n"), "</section>"]
        L = L[:i] + top + low + L[k + 1:]
        open(p, "w").write("\n".join(L))
split_lab(); print("split ok")
