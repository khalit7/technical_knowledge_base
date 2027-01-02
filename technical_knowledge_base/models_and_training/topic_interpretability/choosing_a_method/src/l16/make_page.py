"""Write data/facts.json for build.sh: the measured table's rows (HTML), its counts, and the tools table (HTML).

Inputs: data/rows.json (the measured table, one row per method result, from each lesson's page),
data/lessons.json (lesson number -> Notion id or null, title, short name), inputs/tool_versions_2027-01-02.json
(PyPI, GitHub and Hugging Face, read 2027-01-02). Run from src/ (build.sh does).
Fails loudly when a row lacks a field or names a lesson that is not in lessons.json.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figs  # noqa: E402

FIELDS = ["l", "method", "seeds", "measure", "right", "missed", "control", "verdict", "v", "o", "status"]
VCLS = {"counts": "it16-vc", "cannot": "it16-vn", "mixed": "it16-vm", "none": "it16-v0"}
# outcome: the plain reading of a row (what the method's main claim did against its control), kept apart from the verdict
OCLS = {"held": ("it16-oh", "held up"), "expected": ("it16-oh", "held up (no difference was the expected result)"),
        "partly": ("it16-op", "partly"), "caught": ("it16-oc", "caught by its control")}


def esc(s):
    return html.escape(s, quote=False)


def lesson_link(L, n, text=None):
    nid, title, short = L[str(n)]
    t = text or short
    if nid:
        return "{{%s|n:%s}}" % (t, nid)
    return "%s <span class=\"it16-rev\">(in review)</span>" % esc(t)


def main():
    R = json.load(open("data/rows.json"))["rows"]
    L = json.load(open("data/lessons.json"))
    for i, r in enumerate(R):
        miss = [f for f in FIELDS if f not in r or r[f] in (None, "")]
        if miss:
            sys.exit("row %d lacks %s" % (i, miss))
        if str(r["l"]) not in L:
            sys.exit("row %d: no lesson %s" % (i, r["l"]))
        if r["v"] not in VCLS:
            sys.exit("row %d: bad class %s" % (i, r["v"]))
        if r["o"] not in OCLS:
            sys.exit("row %d: bad outcome %s" % (i, r["o"]))
        if r["status"] not in ("final", "review"):
            sys.exit("row %d: bad status" % i)
    # table body, rows grouped by lesson (the lesson cell spans its rows)
    out = []
    i = 0
    while i < len(R):
        n = R[i]["l"]
        grp = [r for r in R[i:] if r["l"] == n]
        j = 0
        while i + j < len(R) and R[i + j]["l"] == n:
            j += 1
        grp = R[i:i + j]
        for k, r in enumerate(grp):
            tr = "<tr%s>" % (' class="it16-g"' if k == 0 else "")
            if k == 0:
                tr += '<td class="it16-les" rowspan="%d"><b>%d</b> %s</td>' % (len(grp), n, lesson_link(L, n))
            tr += "<td><b>%s</b><br><span class=\"it16-seeds\">%s</span></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td class=\"%s\">%s</td><td class=\"%s\">%s</td></tr>" % (
                esc(r["method"]), esc(r["seeds"]), esc(r["measure"]), esc(r["right"]), esc(r["missed"]), esc(r["control"]),
                OCLS[r["o"]][0], OCLS[r["o"]][1], VCLS[r["v"]], esc(r["verdict"]))
            out.append(tr)
        i += j
    F = {}
    F["tableRows"] = "\n".join(out)
    F["nRows"] = str(len(R))
    for v in VCLS:
        F["n_" + v] = str(sum(r["v"] == v for r in R))
    for o in ("held", "expected", "partly", "caught"):
        F["o_" + o] = str(sum(r["o"] == o for r in R))
    F["o_heldall"] = str(sum(r["o"] in ("held", "expected") for r in R))
    F["nAnyCannot"] = str(sum(r["v"] in ("cannot", "mixed") for r in R))
    F["nReview"] = str(sum(r["status"] == "review" for r in R))
    F["nLessons"] = str(len(set(r["l"] for r in R)))
    rl = [str(n) for n in sorted(set(r["l"] for r in R if r["status"] == "review"))]
    F["reviewLessons"] = ("lesson " + rl[0]) if len(rl) == 1 else ("lessons " + ", ".join(rl[:-1]) + " and " + rl[-1]) if rl else "no lesson"

    # Advanced A2: per-lesson tallies; A3: the rows that depend on lessons still in review
    tal = []
    for n in sorted(set(r["l"] for r in R)):
        g = [r for r in R if r["l"] == n]
        tal.append("<tr><td>%d %s</td><td class=\"n\">%d</td><td class=\"n\">%d</td><td class=\"n\">%d</td><td class=\"n\">%d</td><td class=\"n\">%d</td><td class=\"n\">%d</td><td class=\"n\">%d</td><td class=\"n\">%d</td></tr>" % (
            n, lesson_link(L, n), len(g), sum(r["v"] == "counts" for r in g), sum(r["v"] == "cannot" for r in g),
            sum(r["v"] == "mixed" for r in g), sum(r["v"] == "none" for r in g),
            sum(r["o"] in ("held", "expected") for r in g), sum(r["o"] == "partly" for r in g), sum(r["o"] == "caught" for r in g)))
    F["tallyRows"] = "\n".join(tal)
    F["reviewList"] = "\n".join("<li>lesson %d, %s: %s (verdict now: %s)</li>" % (r["l"], esc(L[str(r["l"])][2]), esc(r["method"]), esc(r["verdict"]))
                                 for r in R if r["status"] == "review")

    T = json.load(open("inputs/tool_versions_2027-01-02.json"))
    p, g = T["pypi"], T["github"]

    def pv(name):
        return "%s (%s)" % (p[name]["version"], p[name]["uploaded"])

    def gp(repo):
        return g[repo]["pushed_at"][:10]

    tools = [
        ("TransformerLens", "https://github.com/TransformerLensOrg/TransformerLens", "hooks on every activation of GPT-2, Pythia and many open models by name; the course's runs", pv("transformer-lens"), "MIT", gp("TransformerLensOrg/TransformerLens"), "across the course: most lessons name magpie's activations by its hook names (lesson 10 ran on plain PyTorch)"),
        ("nnsight", "https://github.com/ndif-team/nnsight", "reads and writes activations inside any PyTorch model, and runs the same code on very large models hosted remotely", pv("nnsight"), "MIT", gp("ndif-team/nnsight"), "not used here"),
        ("SAELens", "https://github.com/decoderesearch/SAELens", "trains sparse autoencoders and loads published ones (Gemma Scope and others) by name", pv("sae-lens"), "MIT", gp("decoderesearch/SAELens"), "not used here (lessons 10 and 11 wrote their own)"),
        ("circuit-tracer", "https://github.com/decoderesearch/circuit-tracer", "attribution graphs from published transcoders (Gemma, Llama, Qwen3) with a local viewer", pv("circuit-tracer"), "MIT (GitHub)", gp("decoderesearch/circuit-tracer"), "not run: lesson 12 used Qwen3-0.6B transcoders published for circuit-tracer, with its own graph code"),
        ("Neuronpedia", "https://github.com/hijohnnylin/neuronpedia", "a website of feature dashboards, labels and attribution graphs for published dictionaries; its code is open", pv("neuronpedia") + " (client)", "Apache-2.0", gp("hijohnnylin/neuronpedia"), "not used here"),
        ("Gemma Scope 2", "https://huggingface.co/google/gemma-scope-2", "Google DeepMind's autoencoders and transcoders on every layer of Gemma 3, 270M to 27B, base and instruction-tuned; also skip transcoders (with a linear path from the layer's input to its output beside the latents) and cross-layer transcoders", "released 2025-12-19", "CC-BY-4.0 (the Gemma 3 models themselves: Gemma terms)", "2025-12-19 (main repository); 2026-01-07 to 2026-01-13 (per-size repositories)", "not used here"),
        ("tuned-lens", "https://github.com/AlignmentResearch/tuned-lens", "trains and loads tuned lenses; published lenses for Pythia and others", pv("tuned-lens"), "MIT", gp("AlignmentResearch/tuned-lens"), "not used (lesson 4 trained its own)"),
    ]
    rows = []
    for name, url, what, ver, lic, push, used in tools:
        rows.append("<tr><td><b>{{%s|%s}}</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            name, url, esc(what), esc(ver), esc(lic), esc(push), esc(used)))
    F["toolsRows"] = "\n".join(rows)
    seen = set((n[0] if isinstance(n, tuple) else n) for e in figs.LADDER for n in e[4])
    if seen != set(range(1, len(R) + 1)):
        sys.exit("Fig. 2 misses rows %s" % sorted(set(range(1, len(R) + 1)) - seen))
    F["fig1"], F["fig2"], F["fig3"] = figs.fig1(), figs.fig2(R), figs.fig3()
    json.dump(F, open("data/facts.json", "w"), indent=1, ensure_ascii=False)
    print("rows", F["nRows"], "counts", F["n_counts"], "cannot", F["n_cannot"], "mixed", F["n_mixed"], "none", F["n_none"], "review", F["nReview"])


if __name__ == "__main__":
    main()
