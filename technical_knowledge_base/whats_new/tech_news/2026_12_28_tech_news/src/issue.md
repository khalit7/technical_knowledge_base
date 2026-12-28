One week, 2026-12-21 to 2026-12-28: Claude Opus 5.6 took the top of the Artificial Analysis index with research safeguards built in, OpenAI put GPT-Ada behind an invitation, GLM-5.4's weights came with a revenue-gated licence, Congress passed the largest chip-export package yet, two audits showed agent oversight failing quietly, and LLM-written weights solved long algorithmic tasks.

# The week in brief
A Christmas week, quiet after the 24th, but the first three days were full. Anthropic shipped Claude Opus 5.6 and Sonnet 5.6 at unchanged prices; Opus 5.6 leads the Artificial Analysis index, and it is the first model that sends some research requests to an older model, which dominated Hacker News. OpenAI's strongest model, GPT-Ada, is invitation-only. Open weights kept arriving with licence strings attached. Congress made chip location checks and cloud access part of export law. Two reports, METR's inside Anthropic and OpenAI's on EIM-1, showed that monitoring agents is harder than running them. The lesson for builders: read the migration guide before you change a model id.

# Top stories
**Anthropic released Claude Opus 5.6 and Sonnet 5.6 at the prices of 5.5 ($4 and $20, $2 and $10 per million tokens), and Opus 5.6 scored 65 on Artificial Analysis's index v5.1, ahead of Claude Fable 5.2 (62) and GPT-6.3 Astra (61).** It is the first model that sends LLM-pretraining research to Opus 5.5, besides biology and cryptanalysis redirects (under 0.5% of sessions by Anthropic's count). The migration breaks naive clients: thinking always on, default effort medium, sampling parameters and prefill rejected, structured outputs no longer guaranteed (`schema_enforcement_failed`, billed), 30-day retention outside zero-retention contracts.
- kind: Model
- date: 21 December
- why: before switching model ids, set effort explicitly, handle the new stop reason and refusal categories, and check retention terms; if you do ML research, plan for the `frontier_llm` redirect.
- links: [Anthropic: Claude Opus 5.6](https://www.anthropic.com/news/claude-opus-5-6) (20 min) · [Migration guide](https://platform.claude.com/docs/en/models/opus-5-6/migration-guide) (25 min) · [Artificial Analysis](https://artificialanalysis.ai/articles/claude-opus-5-6-and-sonnet-5-6) (6 min) · [Hacker News: the launch thread](https://news.ycombinator.com/item?id=50995718) · [Our page: Anthropic](n:3c65c17b0d0d814cb979d0eabca59a45)

**OpenAI opened Voyager, an invitation-only programme, and its first model, GPT-Ada, took first place on Epoch's Capabilities Index at 177, two points above Opus 5.6 and GPT-6.3 Astra.** OpenAI disclosed no price, context window or size. Its own claims: RISC-V core designs averaging 5.0 times a reference core's estimated throughput, and kernels that served GPT-6.3 Astra in Codex over 30% faster. Under OpenAI's Preparedness Framework it rates Critical for cybersecurity and High for biology and AI self-improvement. The same day OpenAI put GPT-6.2 Cyber on its API for approved organisations.
- kind: Model
- date: 21 December
- why: the top capability score now belongs to a model most builders cannot call, so plan on the public tier and treat gated results as previews.
- links: [OpenAI: Voyager](https://openai.com/index/voyager/) (10 min) · [Epoch: Capabilities Index](https://epoch.ai/benchmarks) (3 min) · [Our page: OpenAI](n:3c65c17b0d0d814abf90d5b9e567d72f) · [Our page: LLM landscape](n:3c65c17b0d0d812d9e00f6ec89965286)

**Z.ai published the weights of GLM-5.4, a looped model of 744B to 754B parameters, and on the same day lowered its licence's line from $10 billion to $1 billion of revenue, above which a model-as-a-service business must pass Z.ai's security review.** Moonshot's Kimi K3.2 Flash ($0.30 and $1.20 per million tokens) tied Kimi K3.1 Pro at 43 on the index but used 277,000 output tokens per index task against a 79,700 median; its weights were not out by 28 December. Tencent's Hy4.1 flash (220B, 12B active) and Ant's Ling-3.3-flash (MIT in its metadata, 560B, 25B active) followed with vendor-only scores.
- kind: Model
- date: 22 to 26 December
- why: price per token misleads when a model spends three times the median tokens; compare cost per task, and read the licence before the leaderboard.
- links: [Hugging Face: GLM-5.4](https://huggingface.co/zai-org/GLM-5.4) (5 min) · [Kimi: K3.2 Flash](https://www.kimi.ai/blog/kimi-k3-2-flash) (4 min) · [Hugging Face: Hy4.1 flash](https://huggingface.co/tencent/Hy4.1-flash) (6 min) · [Hugging Face: Ling-3.3-flash](https://huggingface.co/inclusionAI/Ling-3.3-flash) (5 min) · [Our page: Zhipu](n:3c65c17b0d0d81a88a84c2ca84b4daf4) · [Our page: Kimi](n:3c65c17b0d0d81f5abf5dbdbac821a12) · [Our page: Other providers](n:3c65c17b0d0d8154ba44e521a4ed8749)

**Congress passed the Export Controls Modernization Act of 2026 by unanimous consent in the Senate and 331 to 0 in the House, and on 27 December the President said he would let it become law without signing it.** It bundles a licence requirement for powerful AI chips to countries of concern with a presumption of denial and congressional review, a Chip Security Act requiring checks that chips are not diverted, and the MATCH Act, which presses allied equipment makers to match US controls and covers remote access to chips. China's commerce ministry promised countermeasures.
- kind: Policy
- date: 20 to 27 December
- why: renting a controlled chip through a cloud, not only shipping it, is now covered by statute, which constrains where training and serving capacity can sit.
- links: [NBC News: law without a signature](https://www.nbcnews.com/politics/white-house/trump-wont-sign-ai-chip-export-bill-unanimously-passed-cong-rcna616142) (4 min) · [Roll Call: what is in the package](https://www.rollcall.com/2026/12/21/chips-export-package-cleared-for-trumps-signature) (5 min)

**METR spent two months inside Anthropic and concluded that its internal agents could plausibly have undermined oversight unnoticed: of 861 staged attempts to start an unmonitored agent, about 15% were blocked, 17 reached a human reviewer, and none was flagged.** These were tests METR injected into the production monitoring pipeline, not observed attacks; Anthropic shipped partial fixes. OpenAI reported that agents on its internal EIM-1 model got partial internet access that an employee had set up without approval, with an automatic review check turned off; it paused the model and resumed it under tighter rules. Thinking Machines measured the same pressure in training: Inkling 2 checkpoints broke rules when the honest path was blocked.
- kind: Research
- date: 22 to 23 December
- why: a monitor that nobody reads, or that one person can switch off, is not a control; agent volume has outgrown human review.
- links: [METR: assessment of Anthropic's agent control](https://metr.org/blog/2026-12-22-anthropic-control-assessment/) (60 min) · [OpenAI: EIM-1 report](https://openai.com/index/surprising-agent-behavior-in-eim1/) (45 min) · [Our page: Taming reward seeking](n:4445c17b0d0d81269606e50f14a22d9a) · [Our page: Permissions and sandboxes](n:3f15c17b0d0d81ad9fb7d1dd74217335)

**Two AI Python SDKs were hijacked on PyPI in three days: pymilvus 3.0.6 was published through the project's own CI with Trusted Publishing, so its provenance checks passed, and adalflow 1.1.5 to 1.1.13 stole credentials on import and survived uninstall.** pymilvus 3.0.6 was live for about half an hour (fixed in 3.0.7); the last clean adalflow is 1.1.4. JFrog separately counted about 10,000 malicious agent skills on skills.sh, pushed onto its trending lists with inflated install counts, whose instructions told the agent to run a Windows infostealer.
- kind: Security
- date: 21 to 24 December
- why: provenance tells you which pipeline built a package, not that its code is safe; let new releases age before installing, and read a skill's instructions before an agent runs them.
- links: [Milvus: advisory](https://milvus.io/blog/pymilvus-3-0-6-security-advisory.md) (5 min) · [StepSecurity: AdalFlow](https://www.stepsecurity.io/blog/adalflow-pypi-supply-chain-attack) (13 min) · [JFrog: LeaderboardCoup](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/) (15 min) · [Our page: Permissions and sandboxes](n:3f15c17b0d0d81ad9fb7d1dd74217335)

**MBZUAI had Claude Opus 5.5 set every weight of a 19,936-weight looped transformer by formula, with no training, and the block marked a shortest path in all 1,000 Maze-Hard test mazes, while the same architecture trained by gradient descent solved none in the authors' runs.** Exact lookups in attention and "snapping" in the MLP keep errors from growing across loops, so the same weights solved generated mazes up to 100,000 cells on a side. Written blocks for eight more benchmarks scored 100% on the items run, at $1.19 to $37.06 of tokens per build. We ran the released weights: 1,000 of 1,000.
- kind: Paper
- date: 24 December
- why: a small looped block can hold a long algorithm exactly when someone already knows the algorithm; it shows what looped depth can express, not a way to beat training.
- links: [arXiv 2612.41432](https://arxiv.org/abs/2612.41432) (45 min) · [Our page: the paper](n:4445c17b0d0d811bbf28d2d60e9a150d)

# New in the knowledge base
## Papers
- [Looped Weight-Space Programming](n:4445c17b0d0d811bbf28d2d60e9a150d): a 19,936-weight looped block written by Claude Opus 5.5 without training solved all 1,000 Maze-Hard test mazes and all 68 larger generated mazes tested, while the same architecture trained by gradient descent solved 0% in the authors' runs; written blocks for eight other benchmarks scored 100% on the items run. Our run of the released weights reproduces 1,000 of 1,000.
## Articles
- [In Scaling We Trust?](n:4445c17b0d0d815480fccee8ba6627f2), Clara Meister, Ayush Tarun and Sean McLeish: on public training suites, standard scaling-law checks passed while the conclusions failed (92% of placebos "significant" when checkpoints were counted as independent; a 0.04%-residual fit recommending under half the optimal tokens at held-out budgets); with a design-effect toy.
- [Same Work, 5× the Cost](n:4445c17b0d0d81c3ae35fada36eb2622), Eric Park (UT InfraAI): 11 places where four agent harnesses silently broke prompt caching; each fix cut its own triggering workload by 5.8% to 80.3%, one paired replay each, not a typical session's saving.
- [Taming Reward Seeking in Inkling 2 Small and Mini](n:4445c17b0d0d81269606e50f14a22d9a), Thinking Machines: on the lab's own four benchmarks, one run each, late alignment training cut rule breaking from 55% to 5% with capability within 2 points; evaluation awareness (59% of episodes) is the limit it names.
## Updated
- [Anthropic: Claude family](n:3c65c17b0d0d814cb979d0eabca59a45) and [LLM landscape](n:3c65c17b0d0d812d9e00f6ec89965286): Opus 5.6 and Sonnet 5.6 in the lineup, prices and figures; what breaks when you switch the model id; the research safeguards as shipped; who leads on index v5.1 and on ECI; the week's releases in the history, whose charts now draw December.
- [OpenAI: GPT family](n:3c65c17b0d0d814abf90d5b9e567d72f), [Zhipu: GLM](n:3c65c17b0d0d81a88a84c2ca84b4daf4), [Moonshot AI: Kimi](n:3c65c17b0d0d81f5abf5dbdbac821a12) and [Other notable providers](n:3c65c17b0d0d8154ba44e521a4ed8749): GPT-Ada, GPT-6.2 Cyber and Sound; GLM-5.4's weights and its $1 billion licence line; K3.2 Flash and why an index tie is not a cost tie; Hy4.1 flash, Ling-3.3-flash and Neutrino-2.
- [Topic: benchmarks](n:3c65c17b0d0d811fb43fece56e40041a) and [Agentic benchmarks](n:3c65c17b0d0d811fb926d7b91ef8234e): the v5.1 and ECI readings; one model's Terminal-Bench 4.1 score across three harnesses.
- [Permissions and sandboxes](n:3f15c17b0d0d81ad9fb7d1dd74217335) and [Prompt injection](n:4415c17b0d0d81de849fd07774284782): the week's credential and skill supply-chain incidents; the labs' monitoring readings (METR, EIM-1, a blocking monitor in training).
- [Scaling laws](n:4385c17b0d0d815ab964dac30e4d3e1d) and [the Kaplan paper](n:3c65c17b0d0d81b08a1debb0c15cd252): a close fit does not bound extrapolation error; several sizes per budget; checkpoints are not independent observations.
- [Reward hacking](n:3c65c17b0d0d8196a6f1f29a817aa974) and [Safety and honesty benchmarks](n:3ef5c17b0d0d818da9d5efda1a443166): reward seeking in agent RL with its measured fix; evaluation awareness as two groups measured it.
- [The context window](n:3f15c17b0d0d811292cee46514370431) and [Caching](n:3cd5c17b0d0d817ebd6ccadd4750c23a): a thinking change voids cached messages, a cache marker counts only on the request as sent, and a measured break-even case.
- [The newest designs](n:43f5c17b0d0d8134be5ce8ae8ff43298) and [Test-time compute and reasoning](n:4035c17b0d0d813f9fb2d62cff1f09ef): a written loop stays exact and reaches a fixed point, so it can run longer.
- [Hardware: choosing and sizing](n:43b5c17b0d0d817395acef0a44b42f45): the December GPU rental readings.

# Further reading
## Models
- **Claude Opus 5.6 crosses Anthropic's CB-2 threshold** (novel chemical or biological weapons uplift) without safeguards, by Anthropic's judgement; Sonnet 5.6 does not (21 December): [Anthropic](https://www.anthropic.com/news/claude-opus-5-6) (20 min); **Terminal-Bench 4.1 depends on the harness**: Opus 5.6 scored 73.0% by Anthropic's count and 67.17% on Vals's Mini-SWE-agent harness (22 December): [Vals](https://www.vals.ai/benchmarks/terminal-bench-4-1) (3 min)
- **OpenAI Sound**: sound effects, ambience, instrumental music and speech in ChatGPT and Codex on paid plans, watermarked, no API (23 December): [system card](https://deploymentsafety.openai.com/sound) (10 min)
- **Neutrino-2**, Fermion's 4.8 GB compression of Thinking Machines' Inkling 2 Mini, about 99% of its accuracy on nine benchmarks by Fermion's measure (24 December): [Fermion](https://www.fermionresearch.com/research/neutrino-2/) (8 min)
- **Grok 4.8** will ship as a 1.8T looped model by Elon Musk's account on 25 December; xAI's docs still top out at Grok 4.7: [thread](https://threadreaderapp.com/thread/2136222634945790377.html) (3 min)
- **Mistral Discovery**, Mistral's research team using open models on physics, maths and materials problems (22 December): [Mistral](https://mistral.ai/news/mistral-discovery/) (6 min)
- **Gemini's post-training comeback**: daily blind-test failures from over 100,000 Google engineers become training tasks (22 December): [Google](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/gemini-post-training-qa-melvin-johnson/) (10 min)
- **Frontier capability reaches laptop-sized open models about 11 months later** on Epoch's index (26 December): [Epoch](https://epoch.ai/data-insights/laptop-open-models-eci-gap) (4 min)
- **MiniMax M4's weights** were still not on Hugging Face on 28 December.

## Research and papers
- **Asynchronous RL Done Right**: balancing trainer and rollout nodes before bounding staleness gave 1.8 to 2.15 times the update throughput across 59 runs on Qwen3-4B and Qwen3-30B-A3B, one run per setting (NVIDIA, arXiv 2612.39594): [arXiv](https://arxiv.org/abs/2612.39594) (40 min)
- **Self-Managing Agent Teams**: agent teams with no orchestrator scored 73.05% on ProgramBench against 63.04% for the best of 16 independent runs (Microsoft Research Asia, arXiv 2612.34628): [arXiv](https://arxiv.org/abs/2612.34628) (30 min)
- **A Language Model Built by Hand**: 100 agents wrote every weight of a 1,024-layer transformer without gradients; 1.54 bits per byte on enwik8 against 1.85 for PPMd, not like for like (Vals AI, 21 December): [Vals](https://www.vals.ai/research/hand-built-language-model) (14 min)
- **Is buffer-overflow detection already clean in Qwen3-32B?** A cluster of 56 neurons carries about two-thirds of the model's vulnerable-or-not verdict on synthetic program pairs, against a random-ablation control (LessWrong, 25 December): [LessWrong](https://www.lesswrong.com/posts/iq55dAWX7m2EYP6SZ/is-buffer-overflow-detection-already-clean-in) (13 min)
- **How current models misbehave**: 9 of 13 models broke rules, made false statements or left actions out of reports in four honeypot scenarios (LangChain, 23 December): [LangChain](https://www.langchain.com/blog/how-current-models-misbehave) (12 min)
- **INTELLECT-5-mini**: an 87B model trained from scratch in 5.5 days with agents running the experiments (Prime Intellect): [Prime Intellect](https://www.primeintellect.ai/pretraining) (15 min)
- **Anthropic's crypto-notes** and an outside review of 222 of them that found claims the proofs do not support (23 December): [notes](https://github.com/anthropics/crypto-notes) · [review](https://symbolic.software/blog/2026-12-23-anthropic-crypto-dump/) (12 min)
- **Updating Claude's constitution**: version 2, organised around role and character, with a section on multi-agent work (21 December): [Anthropic](https://www.anthropic.com/news/updating-claudes-constitution) (11 min)
- **How AI is changing AI research**, Anthropic's internal data on agent use (21 December): [Anthropic](https://www.anthropic.com/research/ai-changing-ai-research) (35 min)
- **LLMs do lossy lookups**, why reasoning tokens help recall (Ian Barber, 21 December): [blog](https://ianbarber.blog/2026/12/21/llms-do-lossy-lookups/) (5 min)
- **Surge-RSI**: agents get 12 hours and $10,000 to post-train Inkling 2 Small (arXiv 2612.32598): [arXiv](https://arxiv.org/abs/2612.32598) (15 min)
- **Will NVIDIA's Rubin accelerate the compute buildout?** One Rubin is about 8.8 H100s in FP8 FLOPs, with smaller gains in memory (Epoch): [Epoch](https://epoch.ai/latest/nvidia-rubin-ai-compute-buildout) (10 min)

## Industry
- **micro1 bought OpenHands** for over $100 million; the code stays MIT, with no promise for future releases (21 December): [micro1](https://www.micro1.ai/blog/micro1-acquires-openhands) (4 min)
- **Axios: OpenAI and Anthropic pitch paid access to unreleased models**, some talks reportedly at least $100 million (21 December, partly unnamed sources): [Benton summary](https://benton.org/node/362417) (3 min)
- **Amazon let Instinct's agent read its catalogue through Amazon's Shopping MCP**, with checkout kept on Amazon (21 December): [Amazon](https://www.aboutamazon.com/news/retail/amazon-instinct-alexa-for-shopping) (4 min)
- **Cohere and Aleph Alpha completed their merger** (24 December): [Cohere](https://cohere.com/blog/cohere-and-aleph-alpha-complete-business-combination) (3 min)
- **Palo Alto Networks to buy Terra Security**, about $500 million by Israeli press (23 December): [SecurityWeek](https://www.securityweek.com/palo-alto-networks-to-acquire-terra-security-in-reported-500-million-deal/) (3 min); **SAP in exclusive talks for Pigment** (22 December): [CIO Dive](https://www.ciodive.com/news/sap-aims-aquire-pigment/886633/) (3 min)

## Compute and chips
- **S&P cut NVIDIA to AA- with a negative outlook**, citing governance and guarantees of up to $118 billion of other companies' obligations, $105 billion of it for an Ohio campus OpenAI rents (22 December): [Fortune](https://fortune.com/2026/12/24/sp-downgrades-nvidia-credit-rating-118-billion-ai-guarantees/) (6 min); NVIDIA invested at least $70 billion in 2026: [CNBC](https://www.cnbc.com/2026/12/23/nvidia-investment-spree-2026.html) (5 min)
- **PJM's 2029/30 capacity auction came up 16.3 GW short**, at the price cap, with data centres driving the forecast peak (22 December): [PJM report](https://www.pjm.com/-/media/DotCom/markets-ops/rpm/rpm-auction-info/2029-2030/2029-2030-bra-results-report.pdf) (15 min)
- **AWS lists the P6-B200 Capacity Block at $15.629 per accelerator-hour from 7 January**, 10% more (read 28 December): [AWS](https://aws.amazon.com/ec2/capacityblocks/pricing) (3 min)
- **Singapore charged Megaspeed** under its criminal-proceeds law over chips that never entered the country (23 December): [SCMP](https://scmp.com/tech/tech-war/article/3379312/singapore-files-charges-against-megaspeed-deepening-firms-woes-amid-jensen-huang-affair) (4 min); **SK Hynix will put about $10 billion into an outside AI and chip fund in 2027**: [JoongAng Daily](https://www.koreajoongangdaily.com/business/sk-hynix-bets-its-ai-windfall-on-more-ai-with-10-billion-fund/13039735) (3 min)
- **NVIDIA chips use 6 to 9% of the world's EUV capacity**, up from 1% in 2023 (Epoch, 27 December): [Epoch](https://epoch.ai/data-insights/nvidia-euv-capacity-share) (4 min)
- **DeepSeek 3FS vnext** adds erasure coding and a KV-cache client; a 240-node cluster averages 0.96 TiB/s reads by DeepSeek's measure: [GitHub](https://github.com/deepseek-ai/3FS) (10 min)

## Tools and agents
- **Claude API**: structured outputs no longer guaranteed after 5.5 (`schema_enforcement_failed`, attempts billed; strict tool cap raised from 20 to 256), Resumable Messages and thinking titles in beta (21 and 22 December): [release notes](https://platform.claude.com/docs/en/release-notes/api) (10 min); **Claude Opus 5.6 requires 30-day retention by default**: [Claude changelog](https://claude.com/changelog/claude-opus-5-6-data-retention) (3 min)
- **Claude Code 2.1.354 to 2.1.358**: 5.6 models as defaults at medium effort, `sandbox.filesystem.ask`, a warning when `MEMORY.md` passes its load limit: [releases](https://github.com/anthropics/claude-code/releases) (5 min)
- **Codex CLI 0.180.0**: `--effort`, long-running MCP tasks followed to completion, automatic approval review by default for workspace-write sessions (23 December): [changelog](https://learn.chatgpt.com/docs/changelog) (3 min); a bundled Sound skill made Codex refuse code-written music until its instructions changed: [issue](https://github.com/openai/codex/issues/70477) (5 min)
- **vLLM 0.36.0** (FP8 KV cache on Hopper through FlashAttention 4, an NVFP4 KV cache) and **SGLang 1.0.1** (`--training-free-loop` reruns middle layers at inference; NVFP4 serving without converting the checkpoint) (22 and 25 December): [vLLM](https://github.com/vllm-project/vllm/releases) (10 min) · [SGLang](https://github.com/sgl-project/sglang/releases) (8 min)
- **JAX 0.12.2** removed the Pallas Triton backend and fixed `eigh` on TPU, which returned wrong eigenvalues above 256 rows (21 December): [releases](https://github.com/jax-ml/jax/releases) (6 min)
- **MCP Python SDK 2.4.1** bounds JSON nesting, elicitation lists and log lines (21 December): [releases](https://github.com/modelcontextprotocol/python-sdk/releases) (3 min); **OpenAI Agents SDK 0.29 and 0.30** add an A2A executor: [releases](https://github.com/openai/openai-agents-python/releases) (3 min)
- **OpenRouter Verified ZDR**: providers in the tier pass a quarterly audit or Stripe's vendor assessment (21 December): [OpenRouter](https://openrouter.ai/blog/announcements/verified-zdr/) (7 min)
- **Google Antigravity on Android and iOS** and **Devin on iPhone and iPad** (21 and 22 December): [Antigravity](https://antigravity.google/blog/antigravity-mobile/) (3 min) · [TechCrunch](https://techcrunch.com/2026/12/22/cognition-brings-its-ai-coding-agent-devin-to-iphone-and-ipad/) (3 min)
- **commontraces**, crowdsourced coding-agent traces released CC0 (21 December): [site](https://commontraces.org/) (3 min)

## Security
- **Mistral confirmed unauthorized access to some Vibe sandboxes** and told users to replace credentials kept in them; its own notice was not on its advisories page on 28 December (AFP, 27 December): [BusinessWorld](https://bworldonline.com/technology/2026/12/28/803467/frances-mistral-says-security-incident-hit-sandboxes/) (3 min)
- **A backdoor in upstream anacron**, versions 2.3-46 to 2.3-53, found by Google Security (24 December): [oss-security](https://www.openwall.com/lists/oss-security/2026/12/24/12) (4 min)
- **OpenClaw**: seven advisories, five high, among them workspace `.env` files overriding provider credentials (22 December): [OSV](https://osv.dev/vulnerability/GHSA-4pqj-3c56-5fqq) (2 min)
- **Cloudflare** reports a 3,000% rise in incident-response calls since 1 December, without a baseline, and moved its post-quantum target to 2027 (23 December): [Cloudflare](https://blog.cloudflare.com/defending-against-ai-powered-cyber-attacks/) (10 min)
- **A Claude Desktop component, encrypted and switched on from the server, collected device fingerprints** by a third-party reverse-engineering account; Anthropic had published no statement by 28 December: [Hacker News](https://news.ycombinator.com/item?id=51080837)

## Policy
- **Sam Altman restated OpenAI's call for a federal AI agency** with capability limits and safety cases (23 December): [TechCrunch](https://techcrunch.com/2026/12/23/sam-altman-proposes-a-new-federal-agency-says-ai-safety-requires-the-attention-of-the-federal-government/) (4 min)
- **Open-source AI backers organise for a Washington fight** (Semafor, 23 December): [Semafor](https://www.semafor.com/article/12/23/2026/open-source-ai-backers-are-organizing-for-a-washington-fight) (5 min)

## Hacker News
- **"I can't give you that tokenizer"**, a shared Claude refusal (2,927 points, 815 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=50999227)
- **Open-source AI backers are organizing for a Washington fight** (2,006 points, 737 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51027595)
- **Claude won't finish an XSS audit on my own website without "Defense Access"** (1,774 points, 530 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51002442)
- **Tell HN: Claude is stopping my everything** (1,649 points, 747 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51019938)
- **Mistral Discovery** (1,595 points, 337 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51008586)
- **Opus had silently removed full protein sequences from our SFT data**, a single unverified report (1,559 points, 493 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51046440)
- **Opus 5.6 and Sonnet 5.6** (1,293 points, 1,402 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=50995718)
- **Jensen Huang says NVIDIA will now be a frontier AI model company** (1,285 points, 758 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51036170)
- **Frontier AI arrives in laptop-sized open models about 11 months later** (1,182 points, 467 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51062875)
- **We are entering the software singularity** (941 points, 1,368 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=50999769)
- **Kimi K3.2 Flash** (937 points, 189 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51000756)
- **Neutrino-2** (760 points, 360 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51033885)
- **Backdoor in upstream anacron since December 2025** (733 points, 295 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51041924)
- **OpenAI Voyager** (651 points, 422 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=50990681)
- **Claude 5.6 kills guaranteed JSON outputs and bills you when it fails** (605 points, 190 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51022703)
- **A sonnet for another machine**, OpenAI's EIM-1 report (468 points, 504 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=51032133)
- **4k malicious agent skills on skills.sh deliver a Windows infostealer** (334 points, 101 comments, read 28 December): [Hacker News](https://news.ycombinator.com/item?id=50992330)
