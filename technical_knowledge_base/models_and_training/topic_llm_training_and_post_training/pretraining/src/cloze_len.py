"""cloze_len.py: why summed and per-token scoring of the story-ending test differ (lesson 7, section 6).

The wrong endings of each item are the true endings of three other items, so on average they are as long as the true
one; but within an item the true ending may be the longest or the shortest. For robin-base: mean option length in tokens,
the share of items whose true ending is the longest and the shortest option, and accuracy under each scoring for the
items where the true ending is longest, shortest, or neither. Writes runs/cloze_len.json (under a minute, GPU lock).
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../src/world"))
import common as C  # noqa: E402
import cloze  # noqa: E402


def main():
    C.set_deterministic()
    its = cloze.items()
    lens = np.array([[len(C.encode(" " + o)) for o in it["options"]] for it in its])
    ans = np.array([it["answer"] for it in its])
    tl = lens[np.arange(len(its)), ans]
    longest = np.array([tl[i] > max(np.delete(lens[i], ans[i])) for i in range(len(its))])
    shortest = np.array([tl[i] < min(np.delete(lens[i], ans[i])) for i in range(len(its))])
    m = C.load("robin-base")
    r = cloze.score(m, its, per_item=True)
    s, mn = np.array(r["sum"]), np.array(r["mean"])
    grp = lambda f: {"items": int(f.sum()), "acc_sum": round(float(s[f].mean()), 4), "acc_mean": round(float(mn[f].mean()), 4)}
    out = {"mean_true_tokens": round(float(tl.mean()), 2), "mean_option_tokens": round(float(lens.mean()), 2),
           "true_longest": grp(longest), "true_shortest": grp(shortest), "neither": grp(~longest & ~shortest),
           "all": {"acc_sum": round(float(s.mean()), 4), "acc_mean": round(float(mn.mean()), 4)}}
    print(out)
    C.write_json(os.path.join(HERE, "runs", "cloze_len.json"), out)


if __name__ == "__main__":
    main()
