#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Assemble ../index.html from parts/: head and CSS, the HTML parts in order, the error box, then each script in its own <script>, tabs last.
# Links in any part are written {{text|url}}; url may be an alias (@name, below) or n:<notion id>.
# They expand to <a href="url" target="_blank" rel="noopener noreferrer">text</a>.
cd "$(dirname "$0")"
{ cat parts/00_top.html parts/01_css.html parts/01b_css.html parts/02_split.html parts/02_header.html parts/03_read_a.html parts/04_read_b.html parts/05_read_c.html parts/07_more.html
  echo '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>'
  cat parts/05z_errbox.js.html
  for f in parts/10_js_common.js parts/21_js_rd_common.js parts/11_js_read.js parts/14_js_ctx.js parts/15_js_line.js parts/22_js_zg_0data.js parts/25_js_s3.js parts/41_js_sc_tw.js parts/42_js_sc_at.js parts/43_js_sc_sl.js parts/99_js_tabs.js; do echo "<script>/* $(basename $f) */"; cat "$f"; echo '</script>'; done
  echo '</body></html>'; } | perl -CSD -pe '
BEGIN{%A=(
r45=>"https://arxiv.org/abs/2508.06471",
r5=>"https://arxiv.org/abs/2602.15763",
zblog=>"https://z.ai/blog",
wiki=>"https://en.wikipedia.org/wiki/Z.ai",
lab=>"https://www.labellerr.com/blog/glm-5-2-open-weight-ai-model/",
d54=>"https://docs.z.ai/guides/llm/glm-5.4",
aa54=>"https://artificialanalysis.ai/models/glm-5-4",
mis54=>"https://mistral.ai/news/glm-5-4/",
tn54=>"https://technode.com/2026/11/23/zhipu-rolls-out-glm-5-4-with-vision-and-million-token-context/",
hf=>"https://huggingface.co/zai-org",
c53=>"https://huggingface.co/zai-org/GLM-5.3",
c52=>"https://huggingface.co/zai-org/GLM-5.2",
cfl=>"https://huggingface.co/zai-org/GLM-5.3-Flash",
c47=>"https://huggingface.co/zai-org/GLM-4.7",
c47f=>"https://huggingface.co/zai-org/GLM-4.7-Flash",
cfg45=>"https://huggingface.co/zai-org/GLM-4.5/blob/main/config.json",
cfgds3=>"https://huggingface.co/deepseek-ai/DeepSeek-V3/blob/main/config.json",
cfgk2=>"https://huggingface.co/moonshotai/Kimi-K2-Instruct/blob/main/config.json",
cfg5=>"https://huggingface.co/zai-org/GLM-5/blob/main/config.json",
cfg53=>"https://huggingface.co/zai-org/GLM-5.3/blob/main/config.json",
cfgfl=>"https://huggingface.co/zai-org/GLM-5.3-Flash/blob/main/config.json",
lic53=>"https://huggingface.co/zai-org/GLM-5.3/blob/main/LICENSE",
hf54=>"https://huggingface.co/zai-org/GLM-5.4",
lic54=>"https://huggingface.co/zai-org/GLM-5.4/blob/main/LICENSE",
lic54h=>"https://huggingface.co/zai-org/GLM-5.4/commits/main",
b52=>"https://huggingface.co/blog/zai-org/glm-52-blog",
dfl=>"https://docs.z.ai/guides/vlm/glm-5.3-flash",
infra=>"https://z.ai/blog/glm-built-its-inference-infrastructure",
price=>"https://docs.z.ai/guides/overview/pricing",
plan=>"https://docs.z.ai/devpack/overview",
rel=>"https://docs.z.ai/release-notes/new-released",
slime=>"https://github.com/THUDM/slime",
atria=>"https://github.com/atria-asi/Atria-Dawn-Preview",
atriap=>"https://arxiv.org/abs/2609.15818",
atriahf=>"https://huggingface.co/internlm/Atria-Dawn-Preview",
sil=>"https://siliconangle.com/2026/08/26/z-ai-open-sources-ox-alpha-model-as-glm-5-3-flash/",
mtpfl=>"https://www.marktechpost.com/2026/08/26/z-ai-releases-glm-5-3-flash-a-320b-a18b-natively-multimodal-moe-with-a-1m-token-context/",
rasch=>"https://sebastianraschka.com/blog/2026/glm-5-2-indexshare.html",
icache=>"https://arxiv.org/abs/2603.12201",
aalb=>"https://artificialanalysis.ai/leaderboards/models",
valslegal=>"https://www.vals.ai/models/zai_glm-legal",
zlegal=>"https://x.com/Zai_org/status/2109678174468534511",
aa53=>"https://artificialanalysis.ai/models/glm-5-3",
aafl=>"https://artificialanalysis.ai/models/glm-5-3-flash",
aak3=>"https://artificialanalysis.ai/models/kimi-k3",
aamimo=>"https://artificialanalysis.ai/models/mimo-v2-6-pro",
rswe=>"https://withspecific.com/benchmarks/real-swe",
rswed=>"https://dev.to/shaam_ai/fable-51-vs-gpt-6-astra-vs-gemini-38-flash-on-real-swe-16k3",
g130=>"https://arxiv.org/abs/2210.02414",
cglm6=>"https://github.com/THUDM/ChatGLM-6B",
cglm2=>"https://huggingface.co/THUDM/chatglm2-6b",
cglm=>"https://arxiv.org/abs/2406.12793",
glm4gh=>"https://github.com/THUDM/GLM-4",
k2=>"https://arxiv.org/abs/2507.20534",
qwen2507=>"https://huggingface.co/Qwen/Qwen3-235B-A22B-Instruct-2507",
);}
s/\{\{([^|{}]+)\|([^{}]+)\}\}/my($t,$u)=($1,$2);$u=$u=~m{^@(\w+)$}?($A{$1}||die "alias $1"):$u;$u=~s{^n:}{https:\/\/app.notion.com\/p\/};"<a href=\"$u\" target=\"_blank\" rel=\"noopener noreferrer\">$t<\/a>"/ge;
' > ../index.html
if grep -q '{{' ../index.html; then echo "unexpanded link"; grep -o '{{[^}]*}}' ../index.html | head; fi
ED=$(printf '\342\200\224'); if grep -q "$ED" ../index.html; then echo "EM DASH FOUND"; fi
# Header reading time: written by hand in parts/02_header.html from html_utils/audit_pages.mjs (230 words a minute, core and closed details apart).
wc -c ../index.html
