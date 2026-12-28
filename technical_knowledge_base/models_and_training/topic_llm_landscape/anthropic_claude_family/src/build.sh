#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/: head and CSS, the HTML parts in order, then the scripts, tabs last (99_js_tabs.js, 21_js_rd_common.js, 02_split.html and 25_js_s3.js are the explainer-page skill templates, copied unchanged).
# Links in any part are written {{text|url}}; url may be an alias (@name, below) or n:<notion id>.
# They expand to <a href="url" target="_blank" rel="noopener noreferrer">text</a>.
cd "$(dirname "$0")"
{ cat parts/00_top.html parts/01_css.html parts/02_split.html parts/02_header.html parts/03_read_a.html parts/04_read_b.html parts/05_read_c.html parts/05d_read_deep.html parts/06_tabs.html parts/07_more.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  for f in parts/10_js_common.js parts/21_js_rd_common.js parts/11_js_read.js parts/11b_js_figs.js parts/12_js_sim.js parts/13_js_line.js parts/14_js_cost.js parts/15a_aa_data.js parts/15_js_aa.js parts/16a_metr_data.js parts/16_js_metr.js parts/25_js_s3.js parts/41_js_sc_ap.js parts/42_js_sc_ss.js parts/99_js_tabs.js; do echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo '</body></html>'; } | perl -CSD -pe '
BEGIN{%A=(
fab51=>"https://www.anthropic.com/claude-fable-and-mythos-5-1",
fab52=>"https://www.anthropic.com/claude-fable-and-mythos-5-2",
aaf52=>"https://artificialanalysis.ai/models/claude-fable-5-2",
arclb=>"https://arcprize.org/leaderboard",
valsidx=>"https://vals.ai/benchmarks/vals_index",
s1a=>"https://www.sec.gov/Archives/edgar/data/2130357/000162828026068676/anthropicpbc-sx1ax1.htm",
cnbcipo=>"https://www.cnbc.com/2026/11/10/anthropic-sets-price-range-of-70-to-78-in-upcoming-ipo.html",
ipo=>"https://www.anthropic.com/news/anthropic-prices-initial-public-offering",
ajipo=>"https://www.aljazeera.com/economy/2026/11/19/anthropic-starts-trading-in-the-us-after-blockbuster-ipo",
epoch62=>"https://epoch.ai/models/gpt-6-2-astra",
vb=>"https://venturebeat.com/technology/anthropics-claude-fable-5-1-and-mythos-5-1-arrive-with-a-75-cost-reduction-for-fable-cache-reads",
op55=>"https://www.anthropic.com/claude-opus-5-5",
op56=>"https://www.anthropic.com/news/claude-opus-5-6",
mig56=>"https://platform.claude.com/docs/en/models/opus-5-6/migration-guide",
aa56=>"https://artificialanalysis.ai/articles/claude-opus-5-6-and-sonnet-5-6",
ep56=>"https://epoch.ai/models/claude-opus-5-6",
valstb41=>"https://www.vals.ai/benchmarks/terminal-bench-4-1",
metrca=>"https://metr.org/blog/2026-12-22-anthropic-control-assessment/",
so55=>"https://www.anthropic.com/claude-sonnet-5-5",
vel=>"https://www.vellum.ai/blog/claude-opus-5-5-benchmarks-explained",
aaop=>"https://artificialanalysis.ai/models/claude-opus-5-5-medium",
aahk=>"https://artificialanalysis.ai/models/claude-haiku-5-5",
eci=>"https://x.com/EpochAIResearch/status/2110693857742717372",
valstb=>"https://www.vals.ai/benchmarks/terminal-bench-4",
aalb=>"https://artificialanalysis.ai/leaderboards/models",
aameth=>"https://artificialanalysis.ai/methodology/intelligence-benchmarking",
models=>"https://platform.claude.com/docs/en/models/overview",
pricing=>"https://platform.claude.com/docs/en/about-claude/pricing",
think=>"https://platform.claude.com/docs/en/build-with-claude/thinking",
effort=>"https://platform.claude.com/docs/en/build-with-claude/effort",
cache=>"https://platform.claude.com/docs/en/build-with-claude/prompt-caching",
pres=>"https://platform.claude.com/docs/en/build-with-claude/preserved-thinking",
depr=>"https://platform.claude.com/docs/en/about-claude/model-deprecations",
relnotes=>"https://platform.claude.com/docs/en/release-notes/overview",
relapi=>"https://platform.claude.com/docs/en/release-notes/api",
safeai=>"https://www.anthropic.com/news/expanding-safeguards-ai-research",
ctxw=>"https://platform.claude.com/docs/en/build-with-claude/context-windows",
cu=>"https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool",
cc=>"https://code.claude.com/docs/en/overview",
cai=>"https://arxiv.org/abs/2212.08073",
const26=>"https://www.anthropic.com/news/claude-new-constitution",
hk=>"https://hidekazu-konishi.com/entry/anthropic_claude_model_release_timeline.html",
toloka=>"https://toloka.ai/blog/claude-models-explained/",
wiki=>"https://en.wikipedia.org/wiki/Claude_(language_model)",
wanth=>"https://en.wikipedia.org/wiki/Anthropic",
n1=>"https://www.anthropic.com/news/introducing-claude",
k100=>"https://www.anthropic.com/news/100k-context-windows",
n2=>"https://www.anthropic.com/news/claude-2",
n21=>"https://www.anthropic.com/news/claude-2-1",
n3=>"https://www.anthropic.com/news/claude-3-family",
n35=>"https://www.anthropic.com/news/claude-3-5-sonnet",
ncu=>"https://www.anthropic.com/news/3-5-models-and-computer-use",
n37=>"https://www.anthropic.com/news/claude-3-7-sonnet",
n4=>"https://www.anthropic.com/news/claude-4",
n41=>"https://www.anthropic.com/news/claude-opus-4-1",
n1m=>"https://www.anthropic.com/news/1m-context",
ns45=>"https://www.anthropic.com/news/claude-sonnet-4-5",
nctx=>"https://www.anthropic.com/news/context-management",
nh45=>"https://www.anthropic.com/news/claude-haiku-4-5",
nh55=>"https://www.anthropic.com/news/claude-haiku-5-5",
cvp=>"https://www.anthropic.com/news/cyber-verification-program",
q3=>"https://techstartups.com/2026/10/15/anthropics-q3-revenue-hits-16-8-billion-but-2-trillion-ipo-raises-big-questions/",
axrev=>"https://www.axios.com/2026/10/08/openai-50-billion-arr-anthropic-revenue-accounting",
pbf=>"https://www.anthropic.com/news/public-benefit-fund",
no45=>"https://www.anthropic.com/news/claude-opus-4-5",
no46=>"https://www.anthropic.com/news/claude-opus-4-6",
ns46=>"https://www.anthropic.com/news/claude-sonnet-4-6",
no47=>"https://www.anthropic.com/news/claude-opus-4-7",
no48=>"https://www.anthropic.com/news/claude-opus-4-8",
glass=>"https://www.anthropic.com/glasswing",
nf5=>"https://www.anthropic.com/news/claude-fable-5-mythos-5",
ns5=>"https://www.anthropic.com/news/claude-sonnet-5",
no5=>"https://www.anthropic.com/news/claude-opus-5",
efs=>"https://www.anthropic.com/news/enterprise-frontier-safeguards",
threat=>"https://www.anthropic.com/threat-intelligence-report-september-2026",
rswe=>"https://dev.to/shaam_ai/fable-51-vs-gpt-6-astra-vs-gemini-38-flash-on-real-swe-16k3",
circ=>"https://transformer-circuits.pub/2025/attribution-graphs/methods.html",
intro=>"https://transformer-circuits.pub/2025/introspection/index.html",
metr=>"https://metr.org/time-horizons",
metry=>"https://metr.org/assets/benchmark_results_1_1.yaml",
);}
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);$u=$u=~m{^@(\w+)$}?($A{$1}||die "alias $1"):$u;$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224')  # the em-dash character, written as bytes so this file contains none
if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; grep -o ".\{30\}$ED.\{30\}" ../index.html | head; fi
wc -c ../index.html
# Reading time in the header: RT_CORE and RT_DEPTH are filled from rt.json, which html_utils/audit_pages.mjs measures
# on the built page (230 words a minute, core and closed details apart); rerun the audit and update rt.json after editing text.
python3 - <<'PY'
import json
s=open('../index.html').read();r=json.load(open('rt.json'))
s=s.replace('RT_CORE',str(r['core'])).replace('RT_DEPTH',str(r['depth']))
open('../index.html','w').write(s)
PY
