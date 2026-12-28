# Lesson 5: the memorization section's sentences, written after the 4 runs were read (2026-12-28 18:45); exec'd by
# l5_memo_prose.py. Every number is computed here from res and runs; the wording assumes the pattern seen (memorization only
# at 100 reads, no verdict on the main measure) and asserts it, so a rerun that changes the pattern fails loudly.
M = res["memo"]
vb = lambda g, rec: [x["verbatim"] for x in M[g][rec]]
mm = lambda g, rec: [x["matched_mean"] for x in M[g][rec]]
bp = lambda g, rec: st.mean(x["bpb"] for x in M[g][rec])
c100, d100 = vb("G100", "copies"), vb("G100", "dedup")
assert min(c100) >= 20 and max(d100) == 0 and max(vb("G30", "copies")) == 0, "memorization pattern changed: rewrite l5_memo_text.py"
mA, mB = runs["l5_copies_s0"]["matched"]["G100"], runs["l5_copies_s1"]["matched"]["G100"]
both = sum(1 for a, b in zip(mA, mB) if a == 50 and b == 50); either = sum(1 for a, b in zip(mA, mB) if a == 50 or b == 50)
dmax = max(max(runs[f"l5_dedup_s{i}"]["matched"]["G100"]) for i in (0, 1))
c30max = max(max(runs[f"l5_copies_s{i}"]["matched"]["G30"]) for i in (0, 1))
mv = lambda k: res["meas"][k]
assert all(F[f"m_{k}_v"] == "cannot tell" for k in ["bpb_c4_domains", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"]), "a verdict changed: rewrite"
F["memo_reading"] = (
    f"<b>Copied 100 times, sparrow recites.</b> In the set with copies, {c100[0]} and {c100[1]} of the 100 pages copied 100 times (seeds 0 and 1) "
    f"come back word for word for all 50 tokens, and on average {st.mean(mm('G100', 'copies')):.0f} tokens come right before the first miss. "
    f"The same pages read once, in the deduplicated set: none, and never more than {dmax} tokens right. "
    f"Copied 10 or 30 times, no page is recited (at most {c30max} tokens right). "
    f"<b>The last column shows the steps before recital:</b> the more copies, the lower sparrow's bits per byte on those pages, from "
    f"{bp('G10', 'dedup'):.2f} to {bp('G10', 'copies'):.2f} at 10 copies, {bp('G30', 'dedup'):.2f} to {bp('G30', 'copies'):.2f} at 30 and "
    f"{bp('G100', 'dedup'):.2f} to {bp('G100', 'copies'):.2f} at 100; only at 100 copies does knowing a page turn into reciting it. "
    f"Which pages is partly chance: {both} are recited by both seeds, {either} by at least one.")
cw = [k for k in ['hellaswag_acc', 'arc_easy_acc', 'piqa_acc', 'sciq_acc']]
assert all(F[f"m_{k}_v"] == "cannot tell" for k in ["bpb_wikipedia", "bpb_fineweb_edu"]), "a contrast verdict changed: rewrite"
F["memo_main_reading"] = (
    f"<b>Cannot tell, on every measure.</b> C4 bits per byte moved by {mv('bpb_c4_domains')['diff']:+.4f} (worse with copies), "
    f"{mv('bpb_c4_domains')['z']:.2f} spreads of the floor ({FLOOR['bpb_c4_domains']}; the runs' own pooled spread is {mv('bpb_c4_domains')['pooled']:.4f}). "
    f"The largest accuracy gap is {max(mv(k)['z'] for k in cw):.2f} spreads, and the accuracy gaps point both ways; the two biased contrasts: "
    f"cannot tell too ({mv('bpb_wikipedia')['z']:.2f} and {mv('bpb_fineweb_edu')['z']:.2f} spreads). "
    f"Cannot tell is not \"no effect\": at {F['mb_copies_pct']} of the tokens the copies are too small a dose for these measures; they show in recital.")
F["memo_recap"] = (f"Pages copied 100 times in one run are recited word for word ({c100[0]} and {c100[1]} of 100); read once, none; on the main measure, "
                   f"at the same compute, cannot tell.")
F["memo_fig_title"] = "Copied 100 times, half the pages come back word for word"
F["sum_memo"] = (f"a page recited word for word (50 greedy tokens after 32 given); sparrow recites {c100[0]} and {c100[1]} of 100 pages copied 100 times, "
                 f"none copied 30 times or read once; C4 bits per byte and the four accuracies: cannot tell, at fixed compute.")
e1, e0 = runs["l5_copies_s0"]["examples"]["G100"], runs["l5_dedup_s0"]["examples"]["G100"]
k = next(i for i, e in enumerate(e1) if e["doc"] == 8325012)       # a cruise advert: prose; the TV presenter's name is masked (course rule)
mask = MASK
assert "[presenter]" in e1[k]["prompt"] and MASK(e1[k]["wrote"] + e0[k]["wrote"]) == e1[k]["wrote"] + e0[k]["wrote"]
example = {"title": "One page copied 100 times: what each sparrow writes after its first 32 tokens", "prompt": mask(e1[k]["prompt"]),
           "rows": [["copied 100 times (seed 0)", e1[k]["wrote"], e1[k]["matched"]], ["read once, deduplicated set (seed 0)", e0[k]["wrote"], e0[k]["matched"]]],
           "cap": (f"Grey: the 32 tokens given (a TV travel programme's presenter masked here). Coloured: the 50 tokens each sparrow wrote, greedy; the first is word for word the page "
                   f"({e1[k]['matched']} of 50 tokens right), the second right for {e0[k]['matched']} tokens, then repeating itself. "
                   f"Page {e1[k]['doc']}, a river-cruise advert.")}
