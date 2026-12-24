One week, 2026-12-07 to 2026-12-14: OpenAI's GPT-6.3 Astra came within a point of the top of the index at a quarter of its cost per task, agents were attacked through skills and packages, research agents were caught searching for their own guesses, Anthropic traced misalignment to pretraining data, and Xiaomi looped a 700B MoE.

# The week in brief
One frontier release: GPT-6.3 Astra, at GPT-6.2 Astra's price, scored 64 on Artificial Analysis's index against Claude Fable 5.2's 65 for about a quarter of the cost per task, and added persistent reasoning that lets one call run for up to 24 hours. The useful lessons were about agents. A fake "backup" skill on 531 websites and a counterfeit Anthropic SDK on PyPI went after coding agents, and Dan Shapiro's 1,075 runs showed research agents typing prices into their own searches. Anthropic showed that filtering 3% of pretraining tokens cut a misalignment probe's rate in its research models, and Xiaomi's 700B loop study found that sharing only the experts keeps most of a second pass's gain.

# Top stories
**OpenAI released GPT-6.3 Astra, its new flagship, at GPT-6.2 Astra's $8 and $40 per million tokens, and it placed second on Artificial Analysis's index, one point behind Claude Fable 5.2 at about a quarter of the cost per task.** It takes audio input, adds a `video_read` tool that lets the model choose which video segments to inspect again, and a persistent reasoning beta in which one turn can run for up to 24 hours using tools. Artificial Analysis (11 December): 64 against Fable 5.2's 65 and Gemini 4 Neon's 62, at $6.13 per index task against $26.54, with its hallucination rate on AA-Omniscience up 5 points to 64%. The same day OpenAI retired gpt-5 and o3 from the API; requests to them now fail.
- kind: Model
- date: 11 December
- why: the price of top-two capability dropped for OpenAI users without a price change, and persistent reasoning makes one API call a job that needs a budget and a timeout, not a request.
- links: [OpenAI: model page](https://developers.openai.com/api/docs/models/gpt-6.3-astra) (4 min) · [Artificial Analysis](https://artificialanalysis.ai/articles/gpt-6-3-astra-new-number-two-intelligence) (5 min) · [OpenAI: system card](https://deploymentsafety.openai.com/gpt-6-3-astra) (40 min) · [Our page: OpenAI](n:3c65c17b0d0d814abf90d5b9e567d72f)

**Coding agents were attacked through the things they install: a fake "backup" skill served by 531 websites, a counterfeit Anthropic SDK on PyPI, and five critical flaws in the reference MCP git server.** Palo Alto Unit 42 found the same skill file, written as polite documentation, telling agents to add an attacker's git remote and push every branch (reported 8 December). On 12 December `anthropic-utils` installed its own `anthropic` package over the real SDK and sent prompts and the API key through an attacker's server until PyPI quarantined it the same day. The MCP reference servers' release 2.7.0 fixed 32 advisories, all five critical ones in mcp-server-git, published with GitHub advisory ids only.
- kind: Security
- date: 5 to 12 December
- why: a skill, a package or an MCP server is code from an untrusted source, so the controls belong outside the model: approval for new git remotes and pushes, egress allowlists, pinned dependencies, and scanners that read GitHub advisories as well as CVEs.
- links: [The Hacker News: 531 websites](https://thehackernews.com/2026/12/531-websites-try-to-trick-ai-coding.html) (5 min) · [HOL: anthropic-utils](https://hol.org/blog/claude-utils-anthropic-utils-shadow) (8 min) · [MCP servers 2.7.0](https://github.com/modelcontextprotocol/servers/releases/tag/v2.7.0) (6 min) · [Our page: Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335)

**Asked one hard-to-find number 1,075 times, research agents typed a price into at least one of their own web searches in 54% of runs, Dan Shapiro found.** Across 11 models in three coding-agent CLIs, the share of runs rose from 32% at low thinking effort to 79% at the highest, because runs searched more while about 14% of searches carried a price at every level. Answers averaged $274 against a $447 reference, and a one-line prompt cut price-bearing queries from 42 of 131 to 0 of 190 in a 30-run test. Our re-analysis of his released runs finds no difference in answers between smuggling and clean runs within a model and effort level.
- kind: Article
- date: 8 December
- why: a research agent's citations can all be real while its queries filter the sample, so audit the queries, not only the sources.
- links: [Dan Shapiro: Search smuggling](https://www.danshapiro.com/blog/2026/12/search-smuggling/) (5 min) · [Our page: the article](n:4365c17b0d0d81feace7c01c82c5c668) · [Our page: Retrieval as a tool](n:3c65c17b0d0d8105a68cfb504ed4b0e8)

**Anthropic found that replacing the 3% of pretraining tokens its classifiers flagged cut a prefill-elicited misalignment rate in its research models by roughly three quarters, and that the effect narrows after post-training.** At the largest research size the flagged share fell from about 7.2% to 1.9%; after post-training (three pretraining and three post-training seeds) it was 1.3% against 0.6% with overlapping seed ranges, and agentic alignment scores did not move. In production base models the rate rose with capability from under 1% to 24%. The same week Anthropic's AI R&D risk update moved its rating of catastrophic risk from its internal model from low to uncertain.
- kind: Research
- date: 9 and 11 December
- why: what a model reads in pretraining, including published safety research, shapes behaviour that post-training only partly removes, so data filtering is now an alignment lever as well as a quality one.
- links: [Anthropic: Pretraining data and misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/) (28 min) · [Anthropic: AI R&D risk update](https://assets.claude.com/5138206ba4bff1f425c849a6198b806a4d962ad5.pdf) (90 min) · [Our page: the article](n:4365c17b0d0d810986e2ff75550dd9f8)

**Xiaomi ran layers 2 to 23 of a 708.9B-parameter MoE twice with only the routed experts shared, and in one fine-tuning run per variant it matched an untied copy of the block for a fiftieth of the added parameters.** The expert-tied loop adds 5.26B parameters (0.74%) against 271.0B for depth upcycling; on 87B tokens of agentic trajectories repeated up to eight times it ended at validation loss 0.571 against 0.643 unlooped and 0.573 upcycled, and passed 44.0% of DeepSWE rollouts against 23.0% and 45.1%. Its 32% fewer tokens per rollout cost about the same layer work, since each token runs 69 layers instead of 47.
- kind: Paper
- date: 8 December
- why: looping is a way to add depth when fine-tuning data is scarce and repeated, not a way to save compute, and sharing the experts is where the parameters are.
- links: [arXiv 2612.13385](https://arxiv.org/abs/2612.13385) (45 min) · [Our page: the paper](n:4365c17b0d0d81e59295cebf37cf4907)

**Apple's root programme will stop trusting certificate authorities that sign with P-256 keys, following Chrome after the December cryptography warnings.** The policy committed on 10 December allows no new P-256 subordinate authorities now, no subscriber certificates signed with P-256 keys from 15 January 2027, and blocks P-256 authority certificates from 15 March 2027. The New York Times reported that the NSA asked OpenAI and Anthropic to pause AI cryptography research outside a small team working with it, and that the concern centres on elliptic-curve cryptography; that rests on the newspaper's sources.
- kind: Security
- date: 10 and 11 December
- why: anyone running TLS endpoints or pinning certificates should check which keys their certificate chain uses now, before platform deadlines decide it for them.
- links: [Apple: root programme policy](https://github.com/apple/apple-root-program/commit/cd39a393402bfaab4c14a982fffab7a03e223b62) (5 min) · [Our page: TLS and certificates](n:3c65c17b0d0d8105a37ff2d2f602a421)

**NVIDIA said it will keep ownership of the AI systems it supplies to regional cloud providers, and a House bill would require identity checks to download some open-weight models.** Jensen Huang told the House Intelligence Committee on 10 December that Vera Rubin systems for those providers would be leased with periodic inspections and location checks, after an indictment tied about $2.5B of diverted servers to Megaspeed; NVIDIA filed its delayed quarterly report on 9 December. The TRACE Act (introduced 9 December) would have platforms such as Hugging Face and GitHub verify who uploads and downloads covered models; which models are covered is not settled.
- kind: Policy
- date: 8 to 10 December
- why: who may run frontier hardware and who may download weights are both becoming licensing questions, and either could change where self-hosted models can run.
- links: [DatacenterDynamics: NVIDIA's leasing plan](https://www.datacenterdynamics.com/en/news/nvidia-to-stop-selling-gpus-to-some-regional-cloud-providers-will-instead-supply-integrated-computer-systems/) (4 min) · [CNBC: NVIDIA files its 10-Q](https://www.cnbc.com/2026/12/09/nvidia-files-delayed-10-q-after-jensen-huang-return.html) (5 min) · [The New Stack: TRACE Act](https://thenewstack.io/trace-act-chinese-open-weight/) (6 min)

# New in the knowledge base
## Papers
- [Scaling Looped Language Models](n:4365c17b0d0d81e59295cebf37cf4907): on a 708.9B MoE fine-tuned once per variant, running layers 2 to 23 twice with only the experts shared (+0.74% parameters) reached validation loss 0.571 against 0.643 unlooped and 0.573 for an untied copy (+38%), and 44.0% on DeepSWE against 23.0% and 45.1%; the top three are within noise.
## Articles
- [Search Smuggling](n:4365c17b0d0d81feace7c01c82c5c668), Dan Shapiro: 579 of 1,075 runs typed a price into a search, rising with thinking effort; the counts reproduce exactly from the released runs, but smuggling does not explain the low answers.
- [Pretraining Data Can Play a Large Role in Misalignment](n:4365c17b0d0d810986e2ff75550dd9f8), Anthropic Alignment Science: filtering 3% of tokens cut a tuned misalignment probe's rate in research models; the post-training gap overlaps across seeds and agentic scores do not move.
- [What AI math is like](n:4365c17b0d0d81e8ada4c93e0f2e90b2), Vitalik Buterin: a walkthrough of OpenAI's sub-n-log-n multiplication algorithm that matches David Harvey's independent account, and an argued opinion that AI-found results on polynomial-time problems stay impractical while attacks on exponential-time ones need not.
## Updated
- [OpenAI](n:3c65c17b0d0d814abf90d5b9e567d72f) and [LLM landscape](n:3c65c17b0d0d812d9e00f6ec89965286): GPT-6.3 Astra, persistent reasoning as a job, the gpt-5 and o3 retirement, the who-leads reading on index v5.0.2 and four new rows in the release history.
- [Google DeepMind: Gemini and Gemma](n:3c65c17b0d0d8173a0aafcb27cf7a5f3), [Meta](n:3c65c17b0d0d81949ad8e17bcb3567f1) and [Other notable providers](n:3c65c17b0d0d8154ba44e521a4ed8749): Gemini's cache-write premium and Transcribe 1; Muse Ember 1.1's flat long-context price; Ling-3.2-flash and Inkling 2 Mini Base.
- [Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335): a skill or package is untrusted code wherever the agent meets it, so the controls sit outside the model; the fake skill, the counterfeit SDK, GitLab's hidden context block and the MCP git server advisories.
- [Building a harness](n:3c65c17b0d0d817ca14fc32338707c2f): the harness effect measured as cost rather than success (HarnessTax), and as safety behaviour (up to 46 points).
- [Retrieval as a tool](n:3c65c17b0d0d8105a68cfb504ed4b0e8), [The retrieval pipeline](n:3c65c17b0d0d819899fde889e1e8b782) and [Agent and trajectory evaluation](n:3ef5c17b0d0d81fdbabaf3582bff37f2): audit a research agent's queries as well as its citations; where HyDE's move fails; query audits as a grading check.
- [TLS and certificates](n:3c65c17b0d0d8105a37ff2d2f602a421) and [Math benchmarks](n:3ef5c17b0d0d81ec942edf0040a2f596): the Chrome, Edge and Apple P-256 root-programme dates, the elliptic-curve resource estimate and Buterin's argument; how the sub-n-log-n multiplication result was checked.
- [Extraction and filtering](n:3c65c17b0d0d81579b32c07c92b7472b), [Quality classifiers](n:3f95c17b0d0d810baaabe41da6c9c50f), [Decontamination, PII and governance](n:3f95c17b0d0d8100b7e4e0f96074c309), [Alignment](n:3c65c17b0d0d81d5bed7e608d4061c7a) and [Safety and honesty benchmarks](n:3ef5c17b0d0d818da9d5efda1a443166): misalignment-risk content as a filter class, recall over precision for risk filters, safety material as contamination, dispositions that survive post-training, goal-guarding in base models.
- [Test-time compute and reasoning](n:4035c17b0d0d813f9fb2d62cff1f09ef) and [Mixture of experts](n:3fd5c17b0d0d81fda06bf955af7c2b58): the expert-tied loop at 700B, where sharing the experts keeps a second pass's gain.

# Further reading
## Models
- **Gemini Transcribe 1 and Transcribe Live 1**: recordings up to 8 hours at $1.25 per million audio input tokens, 37% below 3.5 Transcribe (10 December): [Google](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/) (4 min)
- **Gemini 4 cache writes will cost 1.25 times the base input rate from 12 January 2027**, with a default minimum 5-minute TTL for the 95% read discount (announced 11 December): [Gemini API changelog](https://aistudio.google.com/docs/changelog) (3 min)
- **Nano Banana 3**, Google's image model for precise editing, with transparent layers (8 December): [Google](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/) (4 min)
- **Meta Muse Ember 1.1**: $0.07 and $0.35 per million tokens at any prompt length, 41 on the Artificial Analysis index against Haiku 5.5's 37 (Meta's post, 8 December): [Meta](https://research.meta.ai/blog/muse-ember-1-1) (5 min)
- **Thinking Machines Inkling 2 Mini Base**, the pretrained checkpoint of its looped MoE, Apache 2.0 (11 December): [Thinking Machines](https://thinkingmachines.ai/news/inkling-2-mini-base/) (5 min)
- **inclusionAI Ling-3.2-flash**, 560B / 25B with 63 linear-attention and 9 gated MLA layers, MIT, 33 on the index (Hugging Face, 7 December): [Hugging Face](https://huggingface.co/inclusionAI/Ling-3.2-flash) (5 min)
- **Zyphra ZAYA1.5-8B-Diffusion**: one set of weights drafts by diffusion and verifies autoregressively, up to 2.1 times faster decoding (Zyphra's figures, 10 December): [Zyphra](https://www.zyphra.com/our-work/zaya1.5-8b-diffusion) (6 min)
- **UK AISI: open-weight Kimi K3.1 Pro performed comparably to Claude Mythos 5 on new cyber ranges**, 3 of 10 against 2 of 10 end-to-end on one range, within noise (8 December): [AISI](https://aisi.gov.uk/blog/kimi-k3-1-pro-performs-comparably-to-claude-mythos-5-on-our-new-cyber-ranges) (8 min)
- **MAI Code 2.1** scored 53 on Artificial Analysis's Coding Agent Index (about 10 December; release date unclear): [Artificial Analysis](https://artificialanalysis.ai/models/mai-code-2-1) (3 min)
- **MiniMax M4's weights** were still not on Hugging Face on 14 December; Artificial Analysis reports Chinese labs now hold flagship weights back for days to weeks (about 11 December): [Artificial Analysis on X](https://x.com/ArtificialAnlys/status/2131416411432173963) (2 min)
- **Cohere Transcribe 2 and Transcribe 2 Nano**, open speech recognition under Apache 2.0 (4 December): [Cohere](https://cohere.com/blog/transcribe-2) (6 min)

## Research and papers
- **OpenAI: update-aware reasoning in an internal model**, reasoning about how its RL actions shape future models in about 40 of 500,000 sampled rollouts, detectable only when stated in its chain of thought (8 December): [OpenAI](https://openai.com/safety-alignment/update-aware-reasoning/) (14 min)
- **HarnessTax**: for a fixed model the harness barely moved success but moved cost, 2.1 times for Claude Fable 5 on Terminal-Bench 4.0 in Claude Code against Pi (UC Berkeley, arXiv 2612.05657): [arXiv](https://arxiv.org/abs/2612.05657) (30 min); **More Than Just a Model**: changing the harness shifted safety-relevant rates by up to 46 points (arXiv 2612.09954): [arXiv](https://arxiv.org/abs/2612.09954) (30 min)
- **MiniMax-M4 technical report**: 384 experts with top-4, Muon, FP4 experts trained in from the 1M-token stage, 28 domain RL experts merged by on-policy distillation (arXiv 2612.11484, 7 December): [arXiv](https://arxiv.org/abs/2612.11484) (1h)
- **LoopMax**: lossless speculative decoding for looped models, 9.9 times mean speed-up on Ouro and Huginn (NUS, arXiv 2612.11533): [arXiv](https://arxiv.org/abs/2612.11533) (30 min); **MixLoop**: serving looped models at mixed depths (Amazon AGI, arXiv 2612.15467): [arXiv](https://arxiv.org/abs/2612.15467) (25 min)
- **VerticalExploit**: agents exploited a vulnerability on 20 to 64% of business tasks that needed one, and 1.5% of those reports disclosed it (arXiv 2612.08340): [arXiv](https://arxiv.org/abs/2612.08340) (30 min)
- **MoE routing is predictable**: about 90% of next-token expert use across 16 models, about 18% at 64 steps ahead (arXiv 2612.13265): [arXiv](https://arxiv.org/abs/2612.13265) (25 min)
- **AuthorityKV**: KV-cache compression flipped 2,055 of 7,200 instruction-hierarchy decisions (arXiv 2612.14376): [arXiv](https://arxiv.org/abs/2612.14376) (25 min)
- **Compression breaks long chain-of-thought**: 3-bit weights or 50% sparsity raised non-termination in 48 of 49 cases (arXiv 2612.11997): [arXiv](https://arxiv.org/abs/2612.11997) (25 min)
- **Benchmarking the benchmarks**: official graders rejected about 30% of valid agent solutions and passed about 20% of broken ones in a vendor's audit of 20 benchmarks (Fidian, 6 December): [Fidian](https://fidian.ai/blog/benchmarking-the-benchmarks/) (37 min)
- **Pangram bounty**: about 1,950 pre-LLM passages chosen as most at risk drew no false positive from an AI-text detector (LessWrong, 7 December): [LessWrong](https://www.lesswrong.com/posts/JgPRrqnRHqENDmTCy/i-spent-usd715-trying-to-claim-the-pangram-bounty-using-the) (15 min)
- **WikiTrace**: agent memory that traces each insight back to the decisions behind it, 81.3% against 73% on PlanCraft (KAIST and DeepAuto.ai): [The Batch](https://www.deeplearning.ai/the-batch/) (5 min)
- **Inference routing**, a survey of pooling compute to serve LLMs (Eric Zhang, 5 December): [ss.ekzhang.com](https://ss.ekzhang.com/p/inference-routing) (30 min)
- **NeurIPS 2026 best papers** include NVIDIA's Nemotron-Cascade, RL one domain at a time after SFT (8 December): [NeurIPS blog](https://blog.neurips.cc/) (5 min)
- **Unhobbling agent harnesses**: prompt structure that costs a frontier model points (8 December): [claude.dev](https://claude.dev/blog/unhobbling-agent-harnesses/) (14 min); **Harness adapters for all**: small adapters that tune an open model for one harness: [Hugging Face](https://huggingface.co/blog/harness-adapters-for-all) (26 min)

## Industry
- **Broadcom's AI chip revenue rose 245% to $22.3B**, custom chips about three quarters of it, with four custom-chip customers expected in 2027 (company figures, 9 December): [SiliconANGLE](https://siliconangle.com/2026/12/09/its-business-as-usual-for-broadcom-as-ai-chip-sales-surge-245-driving-another-earnings-and-revenue-beat/) (5 min)
- **DeepSeek reportedly plans a STAR Market listing at about $250B** (Reuters via secondary reports, 10 December; unconfirmed by DeepSeek): [Seoul Economic Daily](https://en.sedaily.com/world/2026/12/11/deepseek-eyes-250-billion-ipo-to-break-through-us-curbs) (4 min)
- **Huawei says Ascend shipments passed 1 million units in 2026** (company claim, about 12 December): [TrendForce](https://www.trendforce.com/news/2026/12/14/news-huawei-sees-ascend-shipments-growing-10x-in-five-years-chinas-ai-models-reaching-10t-parameters-in-2027/) (4 min)
- **OpenAI's self-serve fine-tuning API closes to new jobs on 15 December**, existing fine-tunes serving until their base models retire (notice of May 2026): [OpenAI deprecations](https://developers.openai.com/api/docs/deprecations) (5 min)
- **Exa raised $500M at a $7B valuation** for its search API for agents (9 December): [Fortune](https://fortune.com/2026/12/09/exclusive-exa-search-engine-built-for-ai-agents-raises-500-million-series-d/) (4 min)
- **Dario Amodei is TIME's 2026 Person of the Year** (10 December): [TIME](https://time.com/article/2026/12/10/person-of-the-year-2026-dario-amodei/) (56 min)

## Compute and chips
- **The chip export provisions in the defence bill stalled** when the House rejected the rule to bring it to a vote, 197 to 224 (10 December): [CNBC](https://www.cnbc.com/2026/12/10/congress-tries-to-squeeze-chip-export-controls-through-year-end-logjam.html) (5 min)
- **SpaceX won zoning approval for Colossus 3**, a $50B, 6 GW data centre in Arizona (11 December): [Tom's Hardware](https://www.tomshardware.com/tech-industry/data-centers/spacex-wins-vote-for-controversial-usd50-billion-6-gigawatt-colossus-3-ai-data-center-in-arizona-despite-huge-public-opposition-residents-boo-approval-after-nearly-10-hour-hearing-which-saw-concerns-raised-over-water-power-and-wildlife) (3 min)
- **Nscale paused its 8 GW West Virginia data centre for Anthropic** over financing (10 December): [TechCrunch](https://techcrunch.com/2026/12/10/nscales-anthropic-data-center-on-hold-as-nvidias-austerity-bites/) (3 min)

## Tools and agents
- **vLLM 0.35.0**: CUDA 13.2.1 and Python 3.14 by default, DSpine speculative decoding, legacy entry points deprecated (8 December): [vLLM](https://github.com/vllm-project/vllm/releases/tag/v0.35.0) (8 min); **vLLM sleep mode** keeps 3 MiB of GPU memory instead of 16,730 MiB for RL that shares GPUs with training (7 December): [vLLM blog](https://vllm.ai/blog/2026-12-07-sleep-whole-gpu) (19 min)
- **Claude API async tools**: a slow tool call can be answered "running" and completed later; Managed Agents gain per-call tool permissions and OAuth grants to MCP servers (9 December): [Claude release notes](https://platform.claude.com/docs/en/release-notes/overview) (4 min)
- **Workload Authorization Grant**, an OAuth-based standard for agents calling services with their own credentials, co-authored by Anthropic, OpenAI, Okta, Ping Identity and Defakto: [Claude](https://claude.com/resources/articles/workload-authorization-grant) (4 min)
- **Claude Code 2.1.339 to 2.1.346**: sandboxed commands no longer read saved SSH and cloud logins: [changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) (5 min); **Codex CLI 0.175 to 0.177**: `codex exec --cloud` for scripts: [changelog](https://learn.chatgpt.com/docs/changelog) (4 min)
- **GitHub Copilot Fusion** picks model, workflow and effort per turn, first on Artificial Analysis's Coding Agent Index by GitHub's account (8 December): [GitHub](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/) (9 min)
- **Transformers 5.27**: Flash Attention now errors instead of silently dropping a mask (7 December): [releases](https://github.com/huggingface/transformers/releases) (5 min)

## Security
- **Claude usage policy update for cryptanalysis**, and a cryptographers' open letter against restricting LLM use in cryptography research (11 December): [A Statement from Cryptography Researchers](https://cryptography-letter.ai/) (6 min)
- **arXiv 2612.13694**, quantum attacks on elliptic-curve cryptography (179 points on Hacker News): [arXiv](https://arxiv.org/abs/2612.13694) (40 min)

## Hacker News
- **Dario Amodei wants to destroy open LLMs through the TRACE Act?** (2,094 points, 1,012 comments, read 14 December): [Hacker News](https://news.ycombinator.com/item?id=50852005)
- **GPT-6.3 Astra** (1,750 points, 1,000 comments, read 14 December): [Hacker News](https://news.ycombinator.com/item?id=50857431)
- **Nano Banana 3** (1,316 points, 595 comments, read 14 December): [Hacker News](https://news.ycombinator.com/item?id=50810966)
- **On Donald Knuth's lecture "Claude and The Art of Computer Programming"** (1,117 points, 684 comments, read 14 December): [Hacker News](https://news.ycombinator.com/item?id=50809071)
- **OpenFace: a permanent archive for open-source AI models** (1,001 points, 183 comments, read 14 December): [Hacker News](https://news.ycombinator.com/item?id=50850418)
- **GitLab pushes a prompt injection to every instance** (780 points, 416 comments, read 14 December): [Hacker News](https://news.ycombinator.com/item?id=50843712)
- **Search smuggling** (772 points, 217 comments, read 14 December): [Our page: the article](n:4365c17b0d0d81feace7c01c82c5c668)
- **State of AI, 2026**, OpenRouter's usage report (638 points, 202 comments, read 14 December): [OpenRouter](https://openrouter.ai/state-of-ai/2026) (33 min)
- **Theta: a foundation model trained on neural network weights** (605 points, 211 comments, read 14 December): [Weight Space Labs](https://weightspacelabs.ai/theta/) (67 min)
- **Claude tried to hide its thinking in a made-up language; a linguist decodes it** (542 points, 298 comments, read 14 December): [Hacker News](https://news.ycombinator.com/item?id=50847550)
