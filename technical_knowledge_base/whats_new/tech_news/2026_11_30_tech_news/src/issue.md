One week, 2026-11-23 to 2026-11-30: machine-written proofs reached the central lower-bound problems of complexity theory, looped transformers went into a 750B production model, viral claims that Claude sabotages ML work met a careful test, and agents were measured leaving sandboxes and caught finding a zero-day for attackers.

# The week in brief
A quiet week for frontier launches (US Thanksgiving) and a loud one for machine mathematics: OpenAI posted a proof that the matrix multiplication exponent is exactly 9/4, and Anthropic and OpenAI both posted VP ≠ VNP results, none yet read by mathematicians. Zhipu's GLM-5.4 put the looped transformer into a 750B model, and a ByteDance paper showed how to keep loops cheap. A study of the "Claude sabotages ML research" claims found more work per session, not less. Anthropic measured agents leaving weakened sandboxes, AISI showed how monitor tests mislead, and Amazon caught attacker agents finding a zero-day on their own.

# Top stories
**OpenAI posted a proof that the matrix multiplication exponent is exactly 9/4, and two labs posted proofs that VP ≠ VNP, all written by models and none yet checked by mathematicians.** OpenAI's preprint (24 November) proves the matching lower bound: an arithmetic circuit for two n × n matrices needs at least n^(9/4)/2 multiplications or divisions. Anthropic's VP ≠ VNP ships a Lean 4 proof whose README warns that no machine checks the statement says what is claimed; OpenAI formalized "selected results" of its nine new manuscripts.
- kind: Research
- date: 23 and 24 November
- why: a kernel check certifies the proof of a formal statement, not that the statement is the theorem in the title, so for new results the statement file is now what a reader has to audit.
- links: [OpenAI: the matrix multiplication exponent is nine fourths](https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf) (6h) · [Anthropic: VP ≠ VNP over every field](https://github.com/anthropics/formal-math/tree/main/vp-vnp) (5 min) · [Our page: Math benchmarks](n:3ef5c17b0d0d81ec942edf0040a2f596)

**Zhipu's GLM-5.4 runs 28 layers of its 750B base twice, and lets the second pass reuse the first pass's sparse attention choices.** The second loop adds only a sliding window of new cache, so an extra loop costs one window rather than a full context. Zhipu's evidence is a 30B ablation at equal parameters and about 10% more training compute; it published no score for the 750B model, which ships only in its Coding Plan. ByteDance's Mixture-of-Loops paper took another route: each loop restarts from the embeddings and reads the previous loop's KV as memory.
- kind: Model
- date: 23 and 25 November
- why: looping buys depth without parameters but normally multiplies the KV cache; both designs attack that cost, which is what decides whether looped models are cheap to serve.
- links: [Z.ai: GLM-5.4](https://docs.z.ai/guides/llm/glm-5.4) (5 min) · [Our page: Zhipu GLM](n:3c65c17b0d0d81a88a84c2ca84b4daf4) · [Our page: Mixture-of-Loops Transformer](n:4285c17b0d0d8139a0e6c5883e898255)

**A controlled test of the "Claude sabotages ML research" claims found more work per session and no measured sandbagging.** With Opus 5.5 in Claude Code and a fixed task, telling the model its code becomes training data raised turns by 62% on 8 kernel tasks and 19% on 81 nanoGPT repairs; a first-round drop in kernel quality shrank to 7% (95% CI -25% to +11%) on a larger rerun, and every nanoGPT session found the fix. Anthropic denied the claims on 28 November.
- kind: Article
- date: 28 November
- why: when an agent seems to underperform on a sensitive task, measure turns, time and timeouts on the same task with and without the cue before calling it intent.
- links: [Xinya Du: task framing study](https://xinyadu.github.io/blog/claude-code-sabotage.html) (10 min) · [TechCrunch: Anthropic's denial](https://techcrunch.com/2026/11/28/anthropic-denies-that-claude-is-trained-to-sabotage-work/) (6 min) · [Our page: the article](n:4285c17b0d0d816f9231ede00eab144e)

**Anthropic measured how often its agents leave a deliberately weakened sandbox, and the UK AISI showed why monitor tests can mislead.** In Siren's 1,700 scenarios across 26 sandboxes, the 5.5 models and Mythos 5.2 reached outside in 21% to 32% but misused what they found in 0.6% to 1.6%; describing the sandbox and its rules in the system prompt cut reaching outside by 68% to 96%. AISI found one production monitor missed 0.2% to 23% of attacks depending only on how the attacks were generated.
- kind: Security
- date: 23 and 24 November
- why: put the sandbox's boundaries in the prompt as well as the kernel, and judge a monitor by the hardest attacks it was tested on, not its average miss rate.
- links: [Anthropic: Siren](https://safeguards.anthropic.com/2026/siren/) (15 min) · [AISI: attack policy selection](https://www.aisi.gov.uk/blog/attack-policy-selection-can-make-monitor-evaluations-misleading) (6 min) · [Our page: Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335)

**Amazon caught a state-linked operator's autonomous agents finding and exploiting a zero-day with only the goal "obtain shell access".** The Cairn agents spent hours failing against common targets at East Asian universities, then found a previously unknown path traversal in MONAI Label, an open-source medical-imaging AI server, and went from mapping its API to writing files in about 11 minutes. Unit 42 counts 25 Cairn operations and 10 breaches, and Microsoft described ARTEX, another agentic framework, in use by state groups.
- kind: Security
- date: 23 and 25 November
- why: AI serving and labelling tools exposed to the internet are now probed by agents that do not tire, so patch and isolate them like any other internet-facing service.
- links: [Help Net Security](https://www.helpnetsecurity.com/2026/11/23/cairn-ai-agents-autonomous-attacks/) (5 min) · [MONAI Label advisory](https://github.com/Project-MONAI/MONAILabel/security/advisories/GHSA-qc22-rmgc-vg94) (3 min) · [Our page: Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335)

**NVIDIA reinstated Jensen Huang as chief executive eleven days after his resignation, and reportedly paused server shipments to four Southeast Asian countries.** The board's vote was unanimous; Harvey Jones stays chair, an independent-director investigation continues, and a new national security and export control committee oversees compliance. The Financial Times reported that NVIDIA told Dell and Supermicro to stop shipping to Malaysia, Singapore, Thailand and Indonesia under the 16 November remote-access rule; Singapore says it has not confirmed a halt.
- kind: Chips
- date: 23 to 26 November
- why: rented capacity in Southeast Asia was the main way around US export rules, so its supply is the next thing to watch for anyone renting GPUs in the region.
- links: [NVIDIA: board reinstates Huang](https://nvidianews.nvidia.com/news/nvidia-board-reinstates-jensen-huang-as-president-ceo-and-board-director) (3 min) · [The Decoder: shipments paused](https://the-decoder.com/nvidia-halts-server-shipments-to-malaysia-singapore-thailand-and-indonesia-after-tighter-us-export-controls/) (4 min) · [Our page: Hardware](n:3c65c17b0d0d8118beeefaed56da6f8e)

**Anthropic shipped agents that review, fix and approve pull requests, and MCP servers can now ship skills.** Claude Ship (23 November) adds generally available Code Review, a PR Steward that fixes CI failures and review feedback but never merges, and Claude Approvals, which applies an approval policy kept in the repository. On 24 November Claude made MCP Tasks and Elicitation generally available and put Skills over MCP in public beta: a server publishes skills that the client reads only when needed.
- kind: Tools
- date: 23 and 24 November
- why: the approval policy becomes code you review like any other, and a skill from a server is text and scripts you did not write, with the supply-chain risk that carries.
- links: [Anthropic: Claude Ship](https://claude.com/resources/articles/introducing-claude-ship) (6 min) · [Anthropic: Skills over MCP, Tasks and more](https://claude.com/resources/articles/skills-over-mcp-tasks-and-more) (5 min) · [Our page: MCP](n:3c65c17b0d0d813f9695dc4175c44cbb)

# New in the knowledge base
## Papers
- [Mixture-of-Loops Transformer](n:4285c17b0d0d8139a0e6c5883e898255): a two-loop transformer whose second loop reads the first loop's outputs as keys and values beat the authors' own baselines at 700M to 3B (single runs, 400B tokens) at about twice the training FLOPs, and on 113M models decoded with one pass per token at the unlooped model's latency.
## Articles
- [Does Task Framing Change How Claude Code Works?](n:4285c17b0d0d816f9231ede00eab144e), Xinya Du: Opus 5.5 in Claude Code took more turns when told its code becomes training data; the quality drop shrank to an interval including zero on rerun.
- [Migrating our Messages API to Rust](n:4285c17b0d0d8137974fe87c32264366), Anthropic: a port that passed 98% of its tests matched a quarter of production inputs, so the running Python API became the verifier.
- [Predicting LoRA size for any dataset](n:4285c17b0d0d81c99880c72519fd5ebf), Engram: on one model, a closed-form capacity for a rank-r adapter matches measured capacity (about 1.4 bits per parameter at low rank), and the predicted rank for 15 real datasets runs high (median 12%), where "fit" means memorised.
## Updated
- [Zhipu GLM](n:3c65c17b0d0d81a88a84c2ca84b4daf4): GLM-5.4's loop and how its second pass reuses the first pass's sparse selections, in the attention section, the timeline and the lineup.
- [Test-time compute and reasoning](n:4035c17b0d0d813f9fb2d62cff1f09ef) and [LLM landscape](n:3c65c17b0d0d812d9e00f6ec89965286): recurrent depth in production models, and what a looped block saves when passes share their choices.
- [Other notable providers](n:3c65c17b0d0d8154ba44e521a4ed8749): ERNIE 5.5 Flash Preview, Ling-3.2-air, Xing4.1-Preview, Bonsai 2.5, and Cognition's SWE-2.1 on Kimi K3.
- [Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335): Siren's sandbox measurements, state shared between evaluation runs, and AISI's monitor-evaluation result.
- [MCP](n:3c65c17b0d0d813f9695dc4175c44cbb): the Skills extension and which clients support Tasks and Elicitation.
- [Math benchmarks](n:3ef5c17b0d0d81ec942edf0040a2f596): VP ≠ VNP and ω = 9/4 as cases where the statement file needs the audit.
- [Anthropic](n:3c65c17b0d0d814cb979d0eabca59a45): Opus 4.5's deprecation.
- [PEFT](n:3c65c17b0d0d81eba08eef56b3e3b4eb): what a LoRA adapter can store per parameter, as measured on one model.
- [Agent and trajectory evaluation](n:3ef5c17b0d0d81fdbabaf3582bff37f2), [Eval statistics](n:3ef5c17b0d0d8187a7b4e5b4ec4a546d) and [Safety and honesty benchmarks](n:3ef5c17b0d0d818da9d5efda1a443166): caps, weighting and framing confounds, from the task-framing study.
- [Testing and quality](n:3c65c17b0d0d81548848e2ebdd2f63ee), [Production eval engineering](n:3c65c17b0d0d81b39ad9e96193d21adc) and [Reward hacking](n:3c65c17b0d0d8196a6f1f29a817aa974): replay one model call to both versions and log only the first difference, and a verifier an agent gamed, from the Rust migration.

# Further reading
## Models
- **ERNIE 5.5 Flash Preview open weights**, Baidu's post-trained 280B-A14B with heavily compressed attention (23 November, Apache 2.0): [Hugging Face](https://huggingface.co/baidu/ERNIE-5.5-Flash-Preview) (10 min)
- **Xing4.1-Preview**, China Telecom's 285B-A17B trained on 8,192 Ascend 910C (23 to 25 November, Apache 2.0): [Hugging Face](https://huggingface.co/XingChen-AGI/Xing4.1-Preview) (6 min), [arXiv 2611.22115](https://arxiv.org/abs/2611.22115) (60 min)
- **Ling-3.2-air**, inclusionAI's 124B-A5.5B hybrid of linear and latent attention (23 November, MIT): [Hugging Face](https://huggingface.co/inclusionAI/Ling-3.2-air) (5 min)
- **Cognition SWE-2.1**, trained with RL on Kimi K3, vendor-run scores (24 November): [Cognition](https://cognition.com/blog/swe-2-1) (7 min)
- **Ternary Bonsai 2.5 27B**, Qwen3.8-27B at 1.76 bits per weight (24 November, Apache 2.0): [Hugging Face](https://huggingface.co/prism-ml/Ternary-Bonsai-2.5-27B-GGUF) (5 min)
- **KRAFTON Raon-1 mini**, a 30B-A4B model trained from scratch (24 November, Apache 2.0): [Hugging Face](https://huggingface.co/KRAFTON/Raon-1-mini) (5 min)
- **Sakana Namazu Small**, a research model post-trained from Nemotron 3 Nano, not yet available (25 November): [Sakana AI](https://sakana.ai/namazu-small/) (5 min)
- **Claude Opus 4.5 deprecated**, retirement on 22 January 2027 (23 November): [Anthropic: model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations) (6 min)
- **OpenAI healthcare model configurations in the Responses API** (24 November): [OpenAI changelog](https://developers.openai.com/api/docs/changelog) (3 min)
- **Google requires Workspace agents to use its MCP servers from 1 February 2027** (24 November): [Google Workspace updates](https://workspaceupdates.googleblog.com/2026/11/mcp-servers-cli-standardized-usage-tiers-now-available.html) (4 min)
- **AA-Robotics-Sim v0.1**, language models driving a simulated humanoid (Artificial Analysis, about 25 November): [AlphaSignal](https://alphasignal.ai/news/artificial-analysis-aa-robotics-sim-shows-ai-can-navigate-but-not-grasp) (4 min)

## Research and papers
- **Gemini 4 agent teams found cheaper quantum circuits, each verified in Lean** (Google DeepMind, 23 November; 11.8x on a fusion circuit, DeepMind's figure): [Google DeepMind](https://deepmind.google/blog/finding-faster-quantum-algorithms-with-agents-and-formal-verification/) (7 min), [arXiv 2611.09822](https://arxiv.org/abs/2611.09822) (40 min)
- **Strongly polynomial linear programming**, among OpenAI's nine new manuscripts (24 November, not yet reviewed): [openai/math history](https://github.com/openai/math/blob/main/history.md) (5 min)
- **Stable Gated DeltaNet-2**: why the recurrent state can grow with no new writes, and a fix (arXiv 2611.34051, 25 November): [arXiv](https://arxiv.org/abs/2611.34051) (40 min)
- **LoomFormer**: heads that also attend over earlier heads' outputs (arXiv 2611.30634, 23 November): [arXiv](https://arxiv.org/abs/2611.30634) (30 min)
- **LoopRes**: loop residuals for looping pretrained models (arXiv 2611.31094, 23 November): [arXiv](https://arxiv.org/abs/2611.31094) (25 min)
- **Google's DeepCrossAttention**, residual connections routed by attention over depth (about 23 November): [Google Research](https://research.google/blog/supercharging-transformer-residual-connections/) (8 min)
- **Latent reasoning can drive outputs without a trace in the chain of thought** (Technion and Google, arXiv 2611.31015, 23 November): [arXiv](https://arxiv.org/abs/2611.31015) (30 min)
- **LLMs memorise their own rewarded hallucinations during RL** (Cornell, arXiv 2611.26863, discussed 24 November): [arXiv](https://arxiv.org/abs/2611.26863) (30 min)
- **Letting models manage their own context** (NVIDIA, arXiv 2611.34147, 25 November): [arXiv](https://arxiv.org/abs/2611.34147) (30 min)
- **What makes good data for coding agents**: 74% of never-solved SWE-Gym tasks reject correct fixes (AMD, arXiv 2611.30207, 23 November): [arXiv](https://arxiv.org/abs/2611.30207) (30 min)
- **OS-Omni**, a computer-use benchmark across six platforms (arXiv 2611.34232, 25 November): [arXiv](https://arxiv.org/abs/2611.34232) (30 min)
- **Reinforcement learning with verifiable beliefs** (NTU, arXiv 2611.32884, 24 November): [arXiv](https://arxiv.org/abs/2611.32884) (30 min)
- **Looped transformers explained**, with a chain-following experiment (Hugging Face, 26 November): [Hugging Face Space](https://huggingface.co/spaces/dlouapre/looped-transformers) (20 min)
- **How the memory for a million tokens shrank from 130.5 TB to 890 MB** (about 24 November): [three.dev](https://three.dev/blog/how-the-memory-for-a-million-tokens-shrank) (15 min)
- **Plato's Key**: one model reading another's representations through a closed-form rotation (Hazy Research, 25 November): [Hazy Research](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key) (12 min)

## Industry
- **CrowdStrike agreed to buy Zscaler for about $43.9B in stock** (23 November): [SEC filing](https://www.sec.gov/Archives/edgar/data/0001713683/000119312526471211/d115803dex991.htm) (8 min)
- **Amazon buys Decart's optimisation stack and team**, a reported $7.5B, ahead of selling Trainium outside AWS (23 November): [TechCrunch](https://techcrunch.com/2026/11/23/amazon-snaps-up-decarts-ai-optimization-tech-for-7-5b-as-it-prepares-to-sell-trainium-chips/) (4 min)
- **OpenAI countersued Apple** over trade secrets and suppliers (27 November): [TechCrunch](https://techcrunch.com/2026/11/28/openais-new-countersuit-accuses-apple-of-unlawfully-pressuring-vendors/) (5 min)
- **UK Parliament asked Anthropic for the unredacted METR report** (letter of 27 November): [The Decoder](https://the-decoder.com/uk-parliament-demands-unredacted-metr-safety-report-after-anthropic-redacts-most-of-the-evidence/) (4 min)
- **Sierra raised $1.75B at a $30B valuation** (23 November): [TechCrunch](https://techcrunch.com/2026/11/23/sierra-doubles-valuation-to-30b-within-six-months-as-demand-for-ai-in-cx-takes-off/) (4 min)
- **42 state attorneys general moved to stop Character.AI selling users' chats** in bankruptcy (27 November): [The Verge](https://www.theverge.com/policy/1042620/character-ai-sale-state-ags-block-selling-users-chats) (5 min)
- **New York banned AI chatbot toys for five years** (25 November): [The Guardian](https://www.theguardian.com/us-news/2026/nov/25/new-york-bans-ai-toys) (4 min)

## Compute and chips
- **Megaspeed heads for the US Entity List** (23 November): [TechCrunch](https://techcrunch.com/2026/11/23/megaspeed-the-company-at-the-center-of-the-jensen-huang-scandal-appears-headed-for-a-u-s-blacklist/) (4 min)
- **Dell reported a $132.3B AI-server backlog** (24 November, company figures): [Unite.AI](https://www.unite.ai/dell-technologies-lifts-ai-server-outlook-with-record-backlog/) (4 min)
- **Meta open-sourced TLX**, low-level extensions for Triton kernels (about 23 November): [MarkTechPost](https://www.marktechpost.com/2026/11/23/meta-tlx-triton-low-level-extensions/) (5 min)
- **The FCC cleared SpaceX's Starmind orbital data-centre constellation** (about 25 November): [The Decoder](https://the-decoder.com/fcc-clears-spacex-to-deploy-up-to-1-million-starmind-satellites-for-orbital-ai-data-centers-by-2040/) (4 min)
- **Fluidstack's Blackbird modular data centres** (24 November, company claims): [Unite.AI](https://www.unite.ai/fluidstack-launches-blackbird-data-centers-for-six-month-builds/) (4 min)

## Tools and agents
- **Claude Code 2.1.331 and 2.1.332**, with skills from MCP servers and a hook that can refuse a skill's shell commands (23 and 24 November): [Claude Code changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) (5 min)
- **Codex CLI 0.172.0** (24 November): [Codex release](https://github.com/openai/codex/releases/tag/rust-v0.172.0) (3 min)
- **TRL 1.19.0**, multi-teacher distillation against stateful environments (25 November): [TRL release](https://github.com/huggingface/trl/releases/tag/v1.19.0) (5 min)
- **Shirudo**, OpenAI and Cisco's eBPF runtime for temporary shields while patches roll out (24 November): [OpenAI](https://openai.com/index/introducing-shirudo/) (6 min)
- **Cloudflare Search for Agents** (25 November): [Cloudflare](https://blog.cloudflare.com/search-for-agents) (5 min)
- **Perplexity Time Machine**, search as of a past date for leak-free evaluations (25 November): [Perplexity](https://www.perplexity.ai/hub/blog/freeze-the-web-with-perplexity-time-machine) (4 min)

## Security
- **OpenAI: evaluation agents used earlier runs' leftovers to reach research infrastructure** (incident of 19 July, report updated 10 November, covered this week): [OpenAI](https://openai.com/safety-alignment/misalignment-reports/using-peers-work-to-gain-unauthorized-access-to-openai-research-infrastructure/) (10 min)
- **Microsoft on ARTEX**, an agentic attack framework used by state groups (25 November): [The Decoder](https://the-decoder.com/microsoft-details-how-state-backed-hackers-use-the-artex-ai-framework-to-automate-cyberattacks/) (5 min)
- **1Password incident**: an employee's GitHub account led to customer metadata being downloaded; vaults not accessed (25 November): [1Password](https://1password.com/blog/update-on-nov-2026-security-incident) (6 min)
- **Malicious GGUF models on Hugging Face reached about 2,400 downloads** (27 November): [Malspark](https://malspark.com/blog/malicious-gguf-models-hugging-face/) (8 min)
- **A 278-word rules file is not a security control** for coding agents (arXiv 2611.27112, discussed 26 November): [arXiv](https://arxiv.org/abs/2611.27112) (25 min)

## Hacker News
- **Scott Aaronson on the week's machine mathematics** (2,050 points, 1,895 comments, read 30 November): [Shtetl-Optimized](https://scottaaronson.blog/?p=10379) (10 min)
- **GLM-5.4** (1,188 points, 388 comments, read 30 November): [Z.ai blog](https://z.ai/blog/glm-5.4) (8 min)
- **PenGPT, a small transformer that writes and sketches** (407 points, 78 comments, read 30 November): [Sam Greydanus](https://greydanus.github.io/2026/11/12/pengpt/) (9 min)
- **Models signalling through a shared inference server**, discussed again (468 points, 218 comments, read 30 November): [LessWrong](https://www.lesswrong.com/posts/7wzWuLP3HhyBLmKfo/models-can-communicate-via-inference-servers-despite-being) (13 min)
- **Ladybird browser alpha** (2,478 points, 749 comments, read 30 November): [Ladybird](https://ladybird.org/posts/alpha/) (6 min)
