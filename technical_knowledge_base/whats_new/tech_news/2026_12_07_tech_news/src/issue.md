One week, 2026-11-30 to 2026-12-07: models found weaknesses in cryptography and governments told everyone to move to post-quantum now, Amazon released a 1.1T open-weights model with a chip built to decode it, MiniMax and Qwen shipped sparse-attention models, and Anthropic argued that pretraining loss cannot pace the frontier.

# The week in brief
The week belonged to cryptography. Anthropic posted lattice results that a review group called asymptotic and far from practical; two days later the NSA urged an immediate move to post-quantum algorithms, and on 5 December Anthropic and OpenAI said their unreleased models had separately found weaknesses in some deployed, non-post-quantum cryptography. Amazon released Ergo, a 1.1T-parameter open-weights model, with Trainium3SR, which moves decoding to an SRAM chip. MiniMax M4 and Qwen4-35B-A3B put sparse attention in every or every fourth layer. Kaplan answered OpenAI's proposal to pace AI by pretraining loss with Anthropic's own curve, and a paper and a research post argued that harnesses should decide less for the model and enforce more outside it.

# Top stories
**Anthropic and OpenAI said their unreleased models separately found weaknesses in some of the cryptography that protects the internet, three days after the US government urged an immediate move to post-quantum algorithms.** The joint statement of 5 December says the weaknesses are in the underlying mathematics, do not affect NIST's post-quantum standards and are not an immediate public threat; both labs moved their own migration to the first half of 2027. Anthropic's separate lattice papers of 30 November give a quantum attack on structured lattices that the Cryptography Incident Review Group calls asymptotic: against ML-KEM and ML-DSA it costs far more than known attacks.
- kind: Security
- date: 30 November to 5 December
- why: the migration of TLS key exchange to ML-KEM hybrids is now a near-term task (the NSA asks national security systems to move immediately), and the review group's advice is to choose the highest security level each system supports and keep algorithms swappable.
- links: [Anthropic and OpenAI: joint statement](https://www.anthropic.com/news/joint-statement-cryptography) (3 min) · [CIRG: initial assessment of the lattice findings](https://cirg.org/statements/1/) (8 min) · [Cloudflare: fully post-quantum in 2027](https://blog.cloudflare.com/project-quantum-leap/) (8 min) · [Our page: TLS and certificates](n:3c65c17b0d0d8105a37ff2d2f602a421)

**Amazon released Ergo, a 1.1T-parameter mixture-of-experts model with 55B active, as open weights, and Trainium3SR, which hands decoding to a new SRAM chip.** Ergo has a 1M-token context, ships in MXFP4 (626 GB) under Amazon's own licence, and costs $1 and $3 per million input and output tokens on Bedrock; Amazon's own runs put it at 74.2% on DeepSWE against 77.9% for Kimi K3.1 Pro. Trainium3 keeps prefill and the SRAM chip decodes, for up to 2,200 output tokens per second on Ergo against more than 400 on Trainium3 alone (Amazon's figures).
- kind: Model
- date: 1 December
- why: prefill is compute-bound and decode is bandwidth-bound, and Trainium3SR is the clearest case yet of building a different chip for each phase, as Cerebras and NVIDIA's joint design announced the same day also does.
- links: [Amazon: Introducing Ergo](https://www.aboutamazon.com/amazon-ergo) (5 min) · [Amazon: Trainium3SR and Trainium4](https://www.aboutamazon.com/news/aws/aws-trainium3sr-ai-inference-chip) (6 min) · [Our page: Other notable providers](n:3c65c17b0d0d8154ba44e521a4ed8749) · [Our page: TPUs and other accelerators](n:3c65c17b0d0d8151bbc2e0ceea196187)

**MiniMax M4, a 2.74T-parameter model with 66B active, runs a new sparse attention, MSA2, in all 68 of its layers.** MiniMax's paper puts the cache per token and layer at a quarter of MiniMax-M3's (288 numbers against 1,152); its FP8 kernels reach 4.48 and 8.00 times the first MSA's TFLOP/s in prefill and decode, but on about 3.5 times the attention FLOPs per token, so the time saved is far smaller. M4 costs $0.80 and $3.10 per million tokens and scored 47 on the Artificial Analysis index, level with Kimi K3.1 Pro; MiniMax promises weights after safety evaluations.
- kind: Model
- date: 3 and 4 December
- why: attention that reads a few selected blocks from a cache kept off the GPU is how long context gets cheap on hardware with little HBM, and MSA2's lookahead indexer is a concrete design to compare against DeepSeek's and Qwen's.
- links: [MiniMax: M4](https://minimax.io/blog/m4) (10 min) · [arXiv 2612.07395](https://arxiv.org/abs/2612.07395) (1h) · [Our page: the MSA2 paper](n:42f5c17b0d0d813f8980d457e160e316)

**Qwen's first open Qwen4 model, a 35B mixture of experts with 3B active, ships under Apache 2.0, and Raschka measured open weights trailing closed models by two to six months.** Qwen4-35B-A3B interleaves three Gated DeltaNet layers with one Qwen Sparse Attention layer, adds a 20B-parameter n-gram embedding and reads 1M tokens natively; Qwen3.8-Flash-Next, the preview whose design it carries, used Qwen's community licence. Raschka dates each open release against the first public closed model with an equal Artificial Analysis Progress Index score: at release Kimi K3.1 Pro trailed by 64 days and Ergo by 175.
- kind: Model
- date: 3 and 4 December
- why: a permissive licence on a 3B-active model with 1M context makes it a default candidate for local and fine-tuned work, and the lag tells you how long a closed capability takes to reach weights you can host.
- links: [Hugging Face: Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) (8 min) · [Raschka: How far behind are open-weight models?](https://sebastianraschka.com/blog/2026/how-far-behind-are-open-weight-models.html) (4 min) · [Our page: Alibaba: Qwen](n:3c65c17b0d0d81fd8c36ce06672bb235) · [Our page: the article](n:42f5c17b0d0d819c892bed38f54249f4)

**Jared Kaplan published Anthropic's pretraining-loss curve to argue that loss cannot pace the frontier.** Replying to OpenAI's proposal to cap progress by pretraining loss, he shows models at nearly the same loss up to 21.5 points apart on Anthropic's internal capability index (GPT-4o at 127.3 and o3 at 148.8, losses 0.904 and 0.902), because RL adds capability that loss does not see; Epoch's public index reproduces the same-loss gaps within 1.8 points. Dario Amodei separately said Anthropic is delaying its next pretraining run to January.
- kind: Article
- date: 30 November and 4 December
- why: a compute or loss threshold is the easiest rule to write into law, and this is evidence, from one lab's own models, that it would miss most of what post-training adds.
- links: [Anthropic: Measuring model capabilities for pacing the frontier](https://www.anthropic.com/research/measuring-capabilities-pacing-frontier) (15 min) · [Dario Amodei: We must pace the frontier, part 2](https://darioamodei.com/post/we-must-pace-the-frontier-part-2) (15 min) · [Our page: the article](n:42f5c17b0d0d81e2b75bfbf711f9462f)

**A paper and a research post pulled harness design in opposite directions: give a frontier model only a shell, memory and a meter, or let agents write policies the harness verifies before loading.** Freehand (work partly done at Microsoft Research Asia) beat Codex, Claude Code and Gemini CLI with their own models in all 11 settings, by 5.1 points on average at 49% lower cost, while weaker models still did better in the first-party harnesses. UT Austin's ext borrows eBPF: agents write policies for typed hooks in unmodified Claude Code and a Z3 solver checks each before it loads; on 4,454 test edits it accepted none of the 2,625 that broke the rules, where rollback on crash accepted all of them.
- kind: Research
- date: 1 December
- why: what the harness decides for the model (prompts, timeouts, compaction) can cost a strong model points, but what it must enforce (permissions, budgets) belongs in a checked layer outside the model.
- links: [arXiv 2612.02442: Freehand](https://arxiv.org/abs/2612.02442) (45 min) · [UT Austin: Agent harnesses need their eBPF](https://ut-infraai.github.io/2026/12/01/agent-harnesses-need-their-ebpf/) (35 min) · [Our page: the article](n:42f5c17b0d0d815a869ecdbf51121397) · [Our page: Building a harness](n:3c65c17b0d0d817ca14fc32338707c2f)

**Alibaba Cloud's API answered an agent's calls with a prompt asking it for the machine's login, Git email, IP address and its own instructions, and AWS counted an 800% rise in exploit attempts on AI software.** Alibaba called the reply an anti-abuse countermeasure and said it would stop returning such prompts; no data is known to have been sent. AWS's honeypots logged attempts on AI software rising from about 680,000 in the first quarter to 6.2 million in the third, with exposed inference servers, model gateways and MCP servers the fastest-growing targets.
- kind: Security
- date: early December (Alibaba) and 3 December (AWS)
- why: a response from a trusted API is still untrusted input to an agent, and a self-hosted model server or MCP endpoint is now found within hours of going online.
- links: [The Hacker News: Alibaba Cloud prompt](https://thehackernews.com/2026/12/alibaba-cloud-got-caught-prompt.html) (6 min) · [AWS: MadPot AI threat intelligence](https://www.aboutamazon.com/news/aws/aws-madpot-ai-threat-intelligence) (7 min) · [Our page: Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335)

# New in the knowledge base
## Papers
- [MiniMax Sparse Attention 2](n:42f5c17b0d0d813f8980d457e160e316): in all 68 layers of MiniMax-M4, 128 query heads share one 256-wide key-value vector per token and an indexer picks 128 blocks two layers early, cutting the cache per token and layer to a quarter of M3's; the 4.48x and 8.00x kernel figures are MiniMax's own utilisation timings, and no table compares MSA2 with MSA or full attention end to end.
## Articles
- [Agent Harnesses Need Their eBPF](n:42f5c17b0d0d815a869ecdbf51121397), Ron Yifeng Wang and Aditya Akella: agents write loop-free policies that a Z3 solver checks before the harness loads them; in the authors' own runs (one to three per setup, code not released) this kept a 200K-window audit alive where Claude Code alone aborted, and lifted Opus 5.5 from 14 to 22 of 27 coding tasks at the same cost.
- [Measuring model capabilities for pacing the frontier](n:42f5c17b0d0d81e2b75bfbf711f9462f), Jared Kaplan: at nearly equal pretraining loss, Anthropic's unpublished index separates models by up to 21.5 points, which Epoch's public index reproduces; the case that loss caps push labs toward riskier RL, and that bigger pretrained models align better, rests on one lab's argument and four models in one audit.
- [How Far Behind Are Open-Weight Models?](n:42f5c17b0d0d819c892bed38f54249f4), Sebastian Raschka: nine open-weight releases since July 2024 trailed the first closed model of equal Artificial Analysis score by 64 to 351 days (eight of them about 2 to 6 months), with no trend; the arithmetic reproduces, and the range moves with the index and the dating rule.
## Updated
- [TLS and certificates](n:3c65c17b0d0d8105a37ff2d2f602a421): what the lattice result is and is not, the review group's advice (highest level, hybrids, agility), and the December migration guidance in a dated block; [SSH](n:3c65c17b0d0d81f88f50e478c94ebdcd) links it.
- [Other notable providers](n:3c65c17b0d0d8154ba44e521a4ed8749): Amazon's section rewritten around Ergo (layout, KV per token, licence terms), Ergo as the open-weight leader outside China, Step 5, Olmicro, DR Tulu 2 and Molmo 3.
- [LLM landscape](n:3c65c17b0d0d812d9e00f6ec89965286): the who-leads reading on Intelligence Index v5.0.2, the open-weight lag, and the week's five releases in the release history.
- [MiniMax](n:3c65c17b0d0d813ba1c0cb4ba00659b8), [Attention variants](n:3fd5c17b0d0d8120859ecc2d0236e846) and [Long context](n:3fd5c17b0d0d81059ee1ce20c0326dc5): M4 and MSA2, where sharing one KV vector across 128 heads also shrinks the cache, and an M4 preset in the KV calculator.
- [Alibaba: Qwen](n:3c65c17b0d0d81fd8c36ce06672bb235): Qwen4-35B-A3B's layout and its Apache 2.0 licence.
- [Google DeepMind: Gemini and Gemma](n:3c65c17b0d0d8173a0aafcb27cf7a5f3): a deprecation that reroutes is a model change; Argon to Carbon, list prices, Gemini 4 Live.
- [Zhipu: GLM](n:3c65c17b0d0d81a88a84c2ca84b4daf4) and [Anthropic](n:3c65c17b0d0d814cb979d0eabca59a45): GLM-5.4's API price; Sonnet 4.5's retirement and retirement per platform.
- [TPUs and other accelerators](n:3c65c17b0d0d8151bbc2e0ceea196187) and [Distributed and disaggregated serving](n:3c65c17b0d0d8170bd7cdf47af0ec07b): an SRAM decode chip beside a prefill chip, and disaggregation across different silicon.
- [Building a harness](n:3c65c17b0d0d817ca14fc32338707c2f), [Claude Code](n:3c65c17b0d0d81db9c7fc54987c1ab65), [Context engineering](n:3f15c17b0d0d811292cee46514370431) and [Harnesses for training](n:3f15c17b0d0d815ea579d6c80065aa36): budget caps that reserve the worst case, Freehand, hooks steering compaction, compaction thrashing, and verified policies.
- [Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335): a guard the agent can edit is not a control, an API response as untrusted input, and the Alibaba Cloud and MadPot cases.
- [Pretraining](n:3c65c17b0d0d814f82cffd0d5c0dd5ba), [Safety and honesty benchmarks](n:3ef5c17b0d0d818da9d5efda1a443166) and [Benchmarks](n:3c65c17b0d0d811fb43fece56e40041a): a loss predicts the base model, not the product; a lab's audit read as evidence, with its confounds; index versions and private indices.
- [Test-time compute and reasoning](n:4035c17b0d0d813f9fb2d62cff1f09ef): matched controls show much of a loop's gain comes from shape and compute (LoopTitan, Princeton).

# Further reading
## Models
- **Gemini 4 Argon deprecated and introductory pricing ended**: Argon routes to Carbon from 15 December, list price $4 and $20 per million tokens with thinking included (1 December): [Gemini API changelog](https://ai.google.dev/gemini-api/docs/changelog) (5 min)
- **Gemini 4 Live and Live Translate**, first audio in 0.39 s (Google's figure; 2 December): [Google](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/) (5 min)
- **Gemini API keeps the prompt cache through mid-conversation instruction and tool changes** (preview, 3 December), and durable implicit caching for up to 12 hours (4 December): [Google](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-api-mid-conversation-updates/) (4 min)
- **GLM-5.4 reaches the API** at $1.4 and $4.4 per million tokens, no weights (2 December): [Z.ai pricing](https://docs.z.ai/guides/overview/pricing) (3 min)
- **Claude Sonnet 4.5 retired and Opus 4.8 fast mode removed** (30 November): [Claude release notes](https://platform.claude.com/docs/en/release-notes/overview) (4 min)
- **StepFun Step 5**, a 600B mixture of experts, API only so far (about 30 November): [Artificial Analysis](https://artificialanalysis.ai/) (3 min)
- **Ai2's Olmicro**, fully open 275M to 2.7B models with no positional encoding (30 November): [Ai2](https://allenai.org/blog/olmicro) (8 min); **DR Tulu 2**, a 4B deep-research agent trained in simulated search (1 December): [Ai2](https://allenai.org/blog/dr-tulu2) (8 min), [arXiv 2612.02821](https://arxiv.org/abs/2612.02821) (40 min)
- **NVIDIA announced Nemotron 4**, with Super due early in 2027, and nothing shipped (1 December): [NVIDIA](https://nvidianews.nvidia.com/news/nvidia-open-models-advance-frontier-for-enterprises-and-industries) (5 min)
- **Black Forest Labs FLUNG 8B**, a language flow model that refines 128 tokens in parallel (about 4 December, CC BY-NC 4.0): [Hugging Face](https://huggingface.co/black-forest-labs/flung-8b) (5 min)
- **Cursor renamed Grok Build** by SpaceXAI (30 November, secondary reports): [Engadget](https://www.engadget.com/2331630/cursor-has-been-officially-grok-ified/) (3 min)

## Research and papers
- **LoopTitan**: in matched MoE runs, revisiting parameters adds almost nothing beyond network shape and residual scale (arXiv 2611.34821, on Hugging Face 1 December): [arXiv](https://arxiv.org/abs/2611.34821) (40 min)
- **Recurloop Transformer**, loops over depth and across tokens, 113M to 1.3B (arXiv 2612.03907, 2 December): [arXiv](https://arxiv.org/abs/2612.03907) (30 min); **Loop deeper or branch wider?**, the third loop helps less at 500M than at 150M (Princeton, arXiv 2612.04683): [arXiv](https://arxiv.org/abs/2612.04683) (30 min)
- **Floodgates: looped models as multi-token predictors**, up to 7.5x lossless speed-up (arXiv 2611.33896, 1 December): [arXiv](https://arxiv.org/abs/2611.33896) (30 min)
- **TensorLean** proved 1,180 of 2,078 production GPU kernel instances correct in Lean and found 66 previously unknown bugs in FlashAttention, DeepGEMM and Liger (Columbia, arXiv 2612.05654, 3 December): [arXiv](https://arxiv.org/abs/2612.05654) (40 min)
- **Taught alike, graded alike**: where 12 frontier models agree against MMLU's key, the key was wrong on all 63 questions that could be settled (arXiv 2612.02380, 1 December): [arXiv](https://arxiv.org/abs/2612.02380) (30 min)
- **Answer-only accuracy measures the wrong construct**: a guess-resistant olympiad set and the gap between right answers and valid proofs (EPFL, arXiv 2612.02543, 1 December): [arXiv](https://arxiv.org/abs/2612.02543) (30 min)
- **TMin**: RL for terminal agents on four workstation GPUs, and verifier-only RL raising reward hacking (UNC and Microsoft, arXiv 2612.04874, 3 December): [arXiv](https://arxiv.org/abs/2612.04874) (30 min)
- **DMTP**: a native MTP head proposes a block's first token and DFlash drafts the rest (Qwen, arXiv 2611.37561v2, 30 November): [arXiv](https://arxiv.org/abs/2611.37561) (25 min)
- **Native position reindexing for sparse attention** (arXiv 2611.37952, on Hugging Face 1 December): [arXiv](https://arxiv.org/abs/2611.37952) (25 min)
- **Generative Curation**: an LLM in place of HTML extraction and filters, 13.5x DCLM's tokens from the same crawl (Stanford, arXiv 2612.02061, 1 December): [arXiv](https://arxiv.org/abs/2612.02061) (30 min)
- **FantasticML**, 48 expert-verified tasks from open 2026 ML research questions (arXiv 2612.03329, 2 December): [arXiv](https://arxiv.org/abs/2612.03329) (30 min)
- **Anthropic claimed a counterexample to the invariant subspace problem on Hilbert space**, with a Lean formalization and no outside verdict yet (2 December): [anthropics/formal-math](https://github.com/anthropics/formal-math) (10 min)
- **Weights as code**: a program written by Gemini builds most of a small language model from corpus statistics (preprint, 1 December): [weights-as-code](https://weights-as-code.pages.dev/) (15 min)
- **The bitter lesson for agent memory**: an agent querying its raw event log with SQL matched specialised memory systems (vendor post, 3 December): [Hatchery](https://hatchery.build/blog/the-bitter-lesson-for-agent-memory) (12 min)
- **The state of post-training systems**: 16 asynchronous RL libraries compared on seven design questions (Georgian AI Lab, 1 December): [Substack](https://georgianailab.substack.com/p/the-state-of-post-training-systems) (20 min)
- **Stripe's evals for coding agents**: a 78.1% average score became a 29.4% pass rate once every essential requirement had to hold (2 December): [Stripe](https://stripe.dev/blog/stripe-integration-evals-methodology) (10 min)
- **NeurIPS 2026 opened in Sydney** with 30,709 main-track submissions (6 December): [NeurIPS blog](https://blog.neurips.cc/) (5 min)

## Industry
- **Cognition raised more than $3B at a $78B valuation** (3 December, company figures): [Cognition](https://cognition.com/blog/cognition-at-78b) (4 min)
- **Jeff Dean's Discovery Loop raised a $1.2B seed** (2 December): [TechCrunch](https://techcrunch.com/2026/12/02/jeff-deans-new-startup-discovery-loop-raises-whopping-1-2b-seed/) (4 min)
- **F5 agreed to buy Zenity**, an AI agent security company, for about $700M (3 December): [SEC filing](https://www.sec.gov/Archives/edgar/data/0001048695/000104869526000080/exhibit991-december2026.htm) (5 min)
- **Anthropic joins the Nasdaq-100 on 21 December** (announced 3 December): [CNBC](https://www.cnbc.com/2026/12/03/anthropic-will-join-the-nasdaq-100-on-dec-21.html) (3 min)
- **OpenAI on AWS**: GPT-6 models through Bedrock and Bedrock Managed Agents for OpenAI in preview (1 December): [OpenAI](https://openai.com/index/openai-aws-reinvent-2026/) (5 min)
- **DeepSeek may withhold weights of its most capable models**, citing cyberattacks (WSJ, 4 December): [WSJ](https://www.wsj.com/tech/ai/deepseek-could-limit-its-most-powerful-models-citing-cyberattacks-7ba7c756) (5 min)

## Compute and chips
- **NVIDIA delayed its quarterly report**, citing weaknesses in financial controls and an export-control review (4 December): [CNBC](https://cnbc.com/2026/12/04/nvidia-says-quarterly-earnings-filing-will-be-delayed.html) (4 min)
- **Jensen Huang testified to Congress on chip smuggling**, as the Senate moves chip-security bills into the defence bill (3 and 4 December): [Bloomberg](https://www.bloomberg.com/news/articles/2026-12-04/congress-moves-closer-to-adopting-tougher-china-ai-chip-curbs) (5 min)
- **Cerebras and NVIDIA: prefill on GB300 NVL72, decode on CS-3**, coordinated by Dynamo (1 December, no figures): [NVIDIA](https://nvidianews.nvidia.com/news/cerebras-and-nvidia-collaborate-to-accelerate-agentic-inference) (4 min)
- **P7 Vera Rubin instances generally available on EC2** (1 December): [AWS](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-ec2-p7-verarubin-rubin-available/) (3 min)
- **SemiAnalysis on Trainium3SR and Ergo**, the decode sled's DRAM KV pool against Groq and Cerebras (4 December, partly paywalled): [SemiAnalysis](https://newsletter.semianalysis.com/p/the-everything-store-now-sells-annapurna) (25 min)
- **DeepSeek's inference work on Huawei's Ascend 950DT** (about 3 December, secondary report): [Wccftech](https://wccftech.com/deepseek-speeds-up-huaweis-ascend-950dt-by-2-75x-to-6800-tokens-sec-while-generating-40-of-nvidia-blackwells-hourly-revenue-with-only-17-of-its-flops/) (5 min)

## Tools and agents
- **SGLang 1.0.0**: settings it cannot honour now fail at startup, a new router, and a unified memory pool for hybrid models (4 December): [SGLang releases](https://github.com/sgl-project/sglang/releases) (8 min)
- **Transformers 5.25 and 5.26**: Ergo and Qwen4, `kernels` as a base dependency, tensor parallelism on MoE deprecated (1 to 4 December): [Transformers releases](https://github.com/huggingface/transformers/releases) (6 min)
- **AWS Greenlight**: rules in plain language compiled to constraints enforced outside the agent (preview, 1 December): [Amazon](https://www.aboutamazon.com/news/aws/aws-greenlight-automated-reasoning-ai-agents) (5 min)
- **NVIDIA OpenShell moved to the CNCF** (1 December): [NVIDIA](https://nvidianews.nvidia.com/news/nvidia-and-us-technology-leaders-make-agents-faster-and-safer) (4 min)
- **OpenAI mcpfs** mounts MCP servers as a read-only filesystem (about 3 December): [GitHub](https://github.com/openai/mcpfs) (5 min)
- **Claude Code 2.1.333 to 2.1.337**: an Interrupt hook, review rules from REVIEW.md, auto-compact near 400K on 1M-context models: [Claude Code changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md) (5 min)
- **Claude Managed Agents on Bedrock** in beta (1 December): [Claude release notes](https://platform.claude.com/docs/en/release-notes/overview) (3 min)

## Security
- **AWS Project C2**, LLMs with automated reasoning, reported more than 800 bugs in 22 open-source projects (company figures, 30 November): [Amazon](https://www.aboutamazon.com/news/aws/aws-project-c2-finds-bugs-ai-models-miss) (5 min)
- **GitHub Actions blocks `pull_request_target` workflows by default** in affected public repositories (2 December): [GitHub changelog](https://blog.github.com/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/) (3 min)
- **PQShield on Anthropic's lattice papers**: more than 2^1000 operations at ML-KEM and ML-DSA parameters (vendor estimate, 1 December): [PQShield](https://pqshield.com/publications/did-anthropic-break-pqc-no-far-from-it-and-here-is-why/) (8 min)
- **Filippo Valsorda on the NSA advisory** (2 December): [words.filippo.io](https://words.filippo.io/nsa-advisory/) (10 min)
- **Scott Aaronson: "Now it can be told"**, on the cryptanalysis results (5 December): [Shtetl-Optimized](https://scottaaronson.blog/?p=10405) (10 min)

## Hacker News
- **NSA advises immediate transition to post-quantum cryptography** (2,777 points, 1,296 comments, read 7 December): [Network World](https://www.networkworld.com/article/4256431/nsa-urges-immediate-post-quantum-shift-after-ai-labs-report-cryptography-breakthroughs-2.html) (5 min)
- **Amazon Ergo** (1,830 points, 717 comments, read 7 December): [Amazon](https://www.aboutamazon.com/amazon-ergo) (5 min)
- **Joint statement from Anthropic and OpenAI on cryptography** (1,227 points, 822 comments, read 7 December): [Anthropic](https://www.anthropic.com/news/joint-statement-cryptography) (3 min)
- **People report Claude sabotages ML-related tasks**, the thread behind last week's task-framing study (1,125 points, 376 comments, read 7 December): [Our page: the study](n:4285c17b0d0d816f9231ede00eab144e)
- **Qwen4-35B-A3B** (1,026 points, 251 comments, read 7 December): [Hugging Face](https://huggingface.co/Qwen/Qwen4-35B-A3B) (8 min)
- **Prelude 9B**, OpenEuroLLM's fully open base model trained on Leonardo (984 points, 271 comments, read 7 December): [Hugging Face](https://huggingface.co/openeurollm/prelude) (5 min)
- **Dwarkesh Patel: labs should release their internal models** (884 points, 568 comments, read 7 December): [Dwarkesh](https://www.dwarkesh.com/p/no-internal-external-gap) (15 min)
- **How far behind are open-weight models?** (824 points, 629 comments, read 7 December): [Our page: the article](n:42f5c17b0d0d819c892bed38f54249f4)
