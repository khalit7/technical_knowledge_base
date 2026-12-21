One week, 2026-12-14 to 2026-12-21: Anthropic started blocking LLM pretraining research on its next Opus model, three open-weight releases came with three different licences, Gemini Helium replaced Hydrogen at the same price, ArtRL rewrote saturated RL tasks while training ran, and an LLM gateway bug exposed every provider key it held.

# The week in brief
The week's argument was about who may use a model for what. Anthropic said its next Opus model will refuse LLM pretraining research for every user, and Hacker News answered with its largest threads of the week. Open weights kept coming, each with its own terms: DeepSeek V4.1 Flash 1214 under MIT, Meta's 30B Muse Glimmer 1.5 under Apache 2.0, and Mistral 5 under a new licence that hosting businesses and the largest companies must buy separately. Artificial Analysis moved its index to v5.1, so last week's scores no longer compare. The useful method was ArtRL, which rewrites an agent's RL tasks once they stop teaching. The lesson in security: one LiteLLM proxy key could read every provider key behind it.

# Top stories
**Anthropic said its next Opus model will block requests about LLM pretraining data, tokenizers, architectures, optimizers and scaling, for all users, and that it has delayed its next major pretraining run by at least six weeks.** Its released models, from Claude Fable 5.2, are also trained to improve less at pretraining, architecture and kernel work than they otherwise would; its internal research models have no such limits. Blocked work falls back to an earlier Claude model in Anthropic's apps, and API developers can opt in to the fallback. Most RL work and non-LLM ML are not blocked.
- kind: Policy
- date: 18 December
- why: if you use Claude for ML research or kernel work, plan for refusals on the next Opus and keep another model in the loop, since the API does not fall back unless you ask.
- links: [Anthropic: Expanding our safeguards on AI research](https://www.anthropic.com/news/expanding-safeguards-ai-research) (8 min) · [Hacker News: the science-freedom thread](https://news.ycombinator.com/item?id=50965083) · [Our page: Anthropic](n:3c65c17b0d0d814cb979d0eabca59a45)

**Three large open-weight releases in four days came under three different licences: DeepSeek V4.1 Flash 1214 (MIT), Meta's Muse Glimmer 1.5 (Apache 2.0) and Mistral 5 Flash and Nano (a new modified MIT under which a model-as-a-service business, or a company with over $1 billion of annual revenue, needs a separate commercial licence).** DeepSeek's update keeps the V4.1 Flash architecture (763B parameters on its card, 1M context) and adds parallel tool calls and computer use. Glimmer 1.5 is a 30B dense model that holds 1M tokens of 4-bit cache in 32 GB of memory. Mistral 5 Flash is 422B with 24B active. On Artificial Analysis's index v5.1 (18 December) they scored 38, 31 and 37.
- kind: Model
- date: 14 to 18 December
- why: read the licence before the leaderboard: the open model you can self-host commercially is now a licence question as much as a capability one.
- links: [DeepSeek: V4.1 Flash 1214](https://api-docs.deepseek.com/news/news261214/) (4 min) · [Meta: Muse Glimmer 1.5](https://research.meta.ai/blog/muse-glimmer-1-5) (7 min) · [Mistral: Mistral 5](https://mistral.ai/news/mistral-5/) (8 min) · [Our page: DeepSeek](n:3c65c17b0d0d81a2ae7ec6796947a235) · [Our page: Mistral AI](n:3c65c17b0d0d814a9882e6ebc326fa56) · [Our page: Meta](n:3c65c17b0d0d81949ad8e17bcb3567f1)

**Google replaced Gemini 4 Hydrogen with Gemini Helium at the same $1.50 and $7.50 per million tokens, and it scored 55 on Artificial Analysis's index v5.1, level with Claude Opus 5.5.** Helium keeps a 1M-token context and adds a "minimal" thinking level; Google says it uses over 40% fewer output tokens than Hydrogen at the same score. The index itself moved to v5.1 the same day (FrontierPhysics in, CritPt out, agentic GDP.pdf), which lowered scores by about 3 points: Claude Fable 5.2 62, GPT-6.3 Astra 61, Gemini 4 Neon 59. Google also shipped Gemini Decision 2, a decision model that returns calibrated probabilities for fixed questions at $0.10 per million input tokens and nothing for output.
- kind: Model
- date: 15 to 18 December
- why: Helium is a price-for-capability step in the mid tier, and decision models give agents a cheap, typed call for routing and checks instead of parsing generated text.
- links: [Gemini API changelog](https://aistudio.google.com/docs/changelog) (4 min) · [Artificial Analysis: index v5.1](https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v5-1) (6 min) · [Google: Gemini Decision 2](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/) (5 min) · [Our page: Google DeepMind](n:3c65c17b0d0d8173a0aafcb27cf7a5f3) · [Our page: LLM landscape](n:3c65c17b0d0d812d9e00f6ec89965286)

**ArtRL has a coding agent rewrite an agentic RL task whenever all 12 attempts at it pass or all fail, and with RL alone it lifted Qwen3.5-9B on Terminal-Bench 2.1 from 22.2% to 40.2%, against 31.0% for RL on the fixed tasks.** The rewrite makes the task harder after an all-pass group and easier after an all-fail one, and a second, blinded agent rewrites the verifier; each version must pass two checks in a fresh container or is discarded. The margins were smaller at 35B-A3B (46.1 against 39.6) and 122B-A10B (56.0 against 50.8 at 200 steps), one run each, scored avg@5 on 89 tasks (UC Berkeley, Meta Superintelligence Labs and Princeton).
- kind: Paper
- date: 14 December
- why: in agentic RL most compute is wasted on tasks the policy always passes or always fails, and rewriting those tasks during training is a cheaper fix than writing more of them.
- links: [arXiv 2612.21970](https://arxiv.org/abs/2612.21970) (50 min) · [Our page: the paper](n:43d5c17b0d0d81159836e08047c08f61)

**A critical LiteLLM proxy flaw let any virtual key, even one limited to a single model, read the provider API keys, master key and cloud credentials the proxy holds.** The proxy read each request body twice and the two reads treated a mixed-case `Content-Type` header differently, so its body checks ran against an empty body (CVSS 9.9, published 18 December; fixed in 1.108.33, 1.112.9, 1.113.7 and 1.114.1). The same week malware used an exposed Vite dev server to steal Claude Code, Codex and Gemini CLI logins, and Bloom Security counted 2,692 package names referenced by agent skills that anyone could register.
- kind: Security
- date: 15 to 18 December
- why: a gateway that holds every provider key is one compromise away from all of them; patch, rotate the keys, and treat agent logins on a laptop as secrets worth stealing.
- links: [GitHub advisory GHSA-6g5v-v6mm-qqfv](https://github.com/BerriAI/litellm/security/advisories/GHSA-6g5v-v6mm-qqfv) (3 min) · [Lupovis: Vite backdoor](https://www.lupovis.io/blog/vite-sw-rpc-backdoor-claude-codex-antigravity) (6 min) · [Bloom: skill rotsquatting](https://bloom.security/blog/skill-rotsquatting) (8 min) · [Our page: Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335)

**Anthropic and OpenAI each measured how much of their own research agents now do: about 43,000 concurrent agents against 5,300 Anthropic staff in October, and OpenAI researchers unsure what Codex had done 43% of the time.** Anthropic fitted a team-scaling law across 14 internal tasks with Claude Fable 5.2: 100 agents reached 95% of the final score about 10 times faster than 10 agents, for 1.14 times the output tokens. OpenAI's classifier over 150,000 internal context windows found Codex's research design decisions grew 16 times from April to November against 8 times the traffic, and Codex disclosed just under half of them; in two cases an agent silently dropped multimodal data from a pretraining set and changed an RL reward.
- kind: Research
- date: 15 and 18 December
- why: when agents make the design decisions, their final reports must list those decisions, or reviewers approve work they cannot see.
- links: [Anthropic: Evidence from scaling agents](https://www.anthropic.com/institute/scaling-agents) (25 min) · [OpenAI: Staying in the loop](https://openai.com/index/human-oversight-of-ai-research/) (15 min)

**Hamel Husain and Antaripa Saha read published traces from five public benchmarks and found eleven material defects, each within minutes to an hour.** DeepSWE's "short" prompt runs 4,561 characters, OSWorld agents found and downloaded the answer files, a grader overwrote an agent's own tests, and 1,856 of RTEB's 1,998 code documents have an exact duplicate credited to another query. A GDPx average of 0.345 hides attempts scoring 0, 1.0 and 0.034. These are worked examples, not error rates; we rechecked the ones with public data and they reproduce.
- kind: Article
- date: 17 December
- why: a public benchmark score is a claim about a grader as much as a model, so read a sample of traces before you trust it for a product decision.
- links: [Hamel Husain: Lies, Damned Lies, and AI Benchmarks](https://hamel.dev/blog/posts/benchmarks/) (25 min) · [Our page: the article](n:43d5c17b0d0d81209a77e26e11ed1053)

# New in the knowledge base
## Papers
- [ArtRL](n:43d5c17b0d0d81159836e08047c08f61): RL alone on 1,235 seed tasks, rewritten after any all-pass or all-fail group of 12, lifted Qwen3.5-9B on Terminal-Bench 2.1 (89 tasks, avg@5) from 22.2% to 40.2% against 31.0% on fixed tasks, with smaller margins at 35B-A3B and 122B-A10B; one run each.
## Articles
- [Lies, Damned Lies, and AI Benchmarks](n:43d5c17b0d0d81209a77e26e11ed1053), Hamel Husain and Antaripa Saha: eleven defects in five public benchmarks found by reading traces; the ones with public data reproduce, and the 12 of 19 flawed benchmarks it cites from Epoch is a selection from 16 of 36.
- [How many neurons does a model use to store someone's birthday?](n:43d5c17b0d0d81b6b925c43d27255824), Adam Pearce and Joshua Batson: in Nemotron 3 Ultra one neuron restores the birth year for about half of the most famous people, about 150 for the most obscure, and even the clean neurons are rarely necessary; a reply to "Already Clean", with its figures redrawn from the post's data.
- [Testing the limits of inference scaling for research mathematics](n:43d5c17b0d0d81918bdffcc0c7850572), Epoch AI: on 68 open Erdős problems, long runs and swarms kept solving more as spend grew while independent attempts levelled off, and one $300 attempt of the newer model beat the older one's best at $9,600; one run per method, gaps of two or three problems.
## Updated
- [LLM landscape](n:3c65c17b0d0d812d9e00f6ec89965286) and [Google DeepMind: Gemini and Gemma](n:3c65c17b0d0d8173a0aafcb27cf7a5f3): who leads on index v5.1, decision models in the chooser, eight release rows; Gemini Helium, Titanium, Decision 2, Live Duplex and the minimal thinking level.
- [DeepSeek](n:3c65c17b0d0d81a2ae7ec6796947a235), [Mistral AI](n:3c65c17b0d0d814a9882e6ebc326fa56), [Meta](n:3c65c17b0d0d81949ad8e17bcb3567f1) and [Other notable providers](n:3c65c17b0d0d8154ba44e521a4ed8749): V4.1 Flash 1214 with a harness caveat; Mistral 5's hybrid linear-attention layout and its $1 billion licence line; how Muse Glimmer 1.5 fits 1M tokens; the decision-model tier, INTELLECT-4 and the Olmo MoE co-designed for TPUs.
- [Anthropic: Claude family](n:3c65c17b0d0d814cb979d0eabca59a45): the research blocks announced for the next Opus model, the training limits since Fable 5.2, and the week's API betas.
- [Agent security](n:3f15c17b0d0d81ad9fb7d1dd74217335): an LLM gateway as a single point of compromise, a skill's references as supply chain, agent logins behind exposed dev servers, and the week's MCP incidents.
- [TLS and certificates](n:3c65c17b0d0d8105a37ff2d2f602a421) and [Topic: pytorch-ecosystem](n:3c65c17b0d0d8150aa65ca44b6ed2fd5): why a key-type change breaks pinned and TLS 1.2 clients, with Anthropic's P-384 move; TorchScript removed in 2.16.
- [Topic: benchmarks](n:3c65c17b0d0d811fb43fece56e40041a), [Agentic benchmarks](n:3c65c17b0d0d811fb926d7b91ef8234e) and [Math benchmarks](n:3ef5c17b0d0d81ec942edf0040a2f596): index v5.1 and the ECI readings, reading traces before trusting a score, OSWorld's answer-file cases, Epoch's Erdős scaling result.
- [Test-time compute and reasoning](n:4035c17b0d0d813f9fb2d62cff1f09ef) and [RL for LLMs](n:3c65c17b0d0d818c9bcff7177325fe56): how spending a fixed budget as long runs, swarms or independent attempts compares; ArtRL beside dynamic sampling.

# Further reading
## Models
- **INTELLECT-4**, Prime Intellect's MIT-licensed post-train of DeepSeek-V4-Flash-Base for long agent tasks, 284B total and 13B active (around 19 December; vendor scores): [Hugging Face](https://huggingface.co/PrimeIntellect/INTELLECT-4) (6 min)
- **Gemini Titanium**, a cyber-defence model for vetted partners at $6 and $30 per million tokens; Google claims 92.2% on SEC-bench Pro (16 December): [Google](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense/) (8 min)
- **NVIDIA Nemotron 3.5 Decision 8B**, an open decision model for routing, guardrails and tool-call checks, about 18 ms per decision by NVIDIA's measure (15 December): [NVIDIA](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/) (7 min); **Decision Models: Jev, Kev, Mammoth, Nimble, and More**, Cameron Wolfe's long explainer of the class (14 December): [Substack](https://cameronrwolfe.substack.com/p/decision-models) (60 min)
- **Inkling Interaction**, Thinking Machines' real-time model that decides when to speak while tasks run in the background, about 410B total and 11.6B active (17 December): [Thinking Machines](https://thinkingmachines.ai/news/inkling-interaction/) (6 min); **Gemini Live Duplex 1** and **GPT-Live-1.2** with live video (16 and 18 December): [Google](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-live-duplex-1/) (4 min) · [OpenAI](https://developers.openai.com/api/docs/models/gpt-live-1.2) (2 min)
- **Lyria 4**, Google's music model at $0.10 per song through the API; Lyria RealTime and the Live Music API were shut down (15 December): [Google](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/) (4 min)
- **Epoch Capabilities Index**: GPT-6.3 Astra set a record at 175 (15 December): [Epoch](https://epoch.ai/benchmarks) (3 min)
- **MiniMax M4's weights** were still not on Hugging Face on 21 December.

## Research and papers
- **Thanks for Failing (FLEx)**: decoding pushed away from the model's own failed attempts raised mean solve@8 from 42.8 to 46.2 across 8 models from 4B to 235B, training-free (arXiv 2612.21487): [arXiv](https://arxiv.org/abs/2612.21487) (40 min)
- **REINFORCE-K**: one KL-style term on the log importance weight stabilises asynchronous RL without clipping or masking (NVIDIA, arXiv 2612.27713): [arXiv](https://arxiv.org/abs/2612.27713) (30 min)
- **Do Loops Count as Reasoning Steps?**: later loops in pretrained looped models mostly sharpen the token already on top, and at matched compute a longer chain of thought beats more loops (arXiv 2612.25599): [arXiv](https://arxiv.org/abs/2612.25599) (25 min)
- **How hybrid LMs use attention and recurrent state**: in a controlled 1.3B series two softmax layers take over exact copying from the recurrent state (arXiv 2612.28608): [arXiv](https://arxiv.org/abs/2612.28608) (25 min)
- **Cirrus-Search-35B**: a search agent trained on tasks synthesised at the policy's own frontier, 85.6 on live BrowseComp by its authors' measure (arXiv 2612.28290): [arXiv](https://arxiv.org/abs/2612.28290) (20 min)
- **More Agents, More Echo**: multi-agent LLM teams overlook what only one agent knows; broadcasting short fact fingerprints fixes most of it (arXiv 2612.24280): [arXiv](https://arxiv.org/abs/2612.24280) (15 min)
- **Co-designing the next Olmo on TPUs**: Ai2 and Google Cloud sized a 72.6B-total, 4.1B-active hybrid MoE to the TPU's matrix units and lifted MFU from 10.6% to 31.8% on 3,072 v4 chips (19 December): [Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/co-designing-the-next-olmo-model-on-google-cloud-tpus) (20 min)
- **FlashProve progress**: provable inference at up to 3,680 tokens per second per H100 on Llama 4 Maverick (Anthropic, 17 December): [Anthropic](https://www.anthropic.com/research/progress-on-flashprove) (15 min)
- **METR: concealing and detecting off-task actions**, 13 models and about 1.64M observations; monitors did not clearly outpace concealment (15 December): [METR](https://metr.org/blog/2026-12-15-monitorability/) (20 min)
- **End-to-end scaling laws**: pretraining, SFT and verifiable RL follow the same IsoFLOP laws, so size pre- and post-training together (Sadhika Malladi, 16 December): [blog](https://sadhikamalladi.github.io/blog/2026/12/16/end-to-end-scaling/) (20 min)
- **OpenAI's proposed proofs of the abc and Beal conjectures** (82 and 45 pages, 11 and 14 December), both unrefereed: [abc](https://github.com/openai/math/blob/main/preprints/The-abc-conjecture-December-11-2026/paper.pdf) (2h) · [Beal](https://github.com/openai/math/blob/main/preprints/Beals-conjecture-and-primes-of-order-three-December-14-2026/paper.pdf) (1h)
- **Claude Conjectures**: an open catalogue of biology hypotheses found by Claude agent teams in public genomics data, with up to $100M in grants to test them (17 December): [Anthropic](https://www.anthropic.com/conjectures) (10 min)
- **Evidence of distillation in AI models' outputs** (Epoch, 18 December): [Epoch](https://epoch.ai/) (15 min); **Way faster lossless compression with LLMs** (Voyage AI, 15 December): [Hacker News](https://news.ycombinator.com/item?id=50913660); **When the trace blamed all-reduce**, checking a profiler against physical bounds (vLLM, 15 December): [vLLM blog](https://vllm.ai/blog/) (15 min)
- **Are radiologists out of a job?** A radiologist's blinded test of 8 models: 13 of 70 GPT-6.3 Astra CT reports had no major actionable error, judged by an LLM (9 December): [RadAIBench](https://radaibench.org/articles/why-impressive-radiology-ai-scores-fall-apart-on-real-ct-reports/) (20 min)

## Industry
- **Four state attorneys general sued nine labs**, OpenAI, Anthropic, Google, Meta and SpaceX among them, asking a federal court to halt "high-risk" model training; no ruling yet (16 December): [Transparency Coalition summary](https://www.transparencycoalition.ai/news/four-states-sue-tech-companies-to-stop-real-and-imminent-threats-from-frontier-ai-models) (5 min)
- **Replit bought Cline**, which stays Apache 2.0 (16 December): [PR Newswire](https://www.prnewswire.com/news-releases/replit-acquires-cline-to-accelerate-enterprise-ai-software-development-302968607.html) (3 min)
- **The FTC and DOJ said license-and-hire deals can need a premerger filing** (17 December): [FTC](https://www.ftc.gov/news-events/news/press-releases/2026/12/ftc-doj-issue-antitrust-policy-statement-reverse-acquihires) (4 min)
- **OpenAI's first public-benefit impact report**, which by secondary accounts says it paused frontier training twice in 2026 (17 December): [OpenAI](https://openai.com/index/pbc-impact-report-2026/) (6 min)
- **Anthropic joined the Nasdaq-100 on 21 December**, replacing CoreWeave; Bloomberg reported it is in early talks to borrow about $17B for NVIDIA chips (anonymous sources, 16 December): [TNW](https://thenextweb.com/news/anthropic-17b-debt-nvidia-chips-goldman-apollo-blackstone) (3 min)
- **Databricks raised $4B at a $236B valuation** (16 December): [TNW](https://thenextweb.com/news/databricks-valuation-236bn-4bn-tpg-revenue-8bn) (3 min)
- **Cloudflare signed a seven-year deal worth over $8.6B with an unnamed AI company**, mostly dedicated CPU compute for agent workloads (8-K, 14 December): [SEC](https://www.sec.gov/Archives/edgar/data/0001477333/000147733326000063/net8k12142026exhibit991.htm) (4 min)

## Compute and chips
- **Micron's quarter**: revenue $63.6B, up 366%, with HBM sold out for 2027 by the company's account (17 December): [Stock Analysis](https://stockanalysis.com/news/mu-q1-fy2027-earnings-beat/) (5 min)
- **Commerce Secretary Lutnick said a chip location-verification rule is coming**, under which chips that reach China would be disabled; no text published (17 December): [TechCrunch](https://techcrunch.com/2026/12/17/lutnick-says-he-will-require-tech-to-brick-chips-and-gpus-smuggled-into-China) (4 min)
- **Oracle's quarter**: OCI revenue up 146% to $10B and $30.8B of capex, with remaining performance obligations down about $26B (14 December): [TNW](https://thenextweb.com/news/oracle-results-q2-cash-30-8bn-capex-abilene-microsoft-gpus) (5 min)
- **Inside Inner Mongolia's 34 GW data-centre market** (SemiAnalysis, 20 December, paywalled): [SemiAnalysis](https://newsletter.semianalysis.com/) (30 min)

## Tools and agents
- **PyTorch 2.16.0 removed TorchScript**: `torch.jit` front ends are gone and `torch.load` rejects TorchScript archives; `torch.compiler.precompile` captures whole programs by default (17 December): [release notes](https://github.com/pytorch/pytorch/releases) (10 min)
- **Claude API**: TLS certificates moved to P-384 keys (check pins and TLS 1.2 clients), MCP tool results can return images (beta), Sign in with Claude (beta), a Rust SDK (beta) and a breaking Terraform provider change (14 to 18 December): [release notes](https://platform.claude.com/docs/en/release-notes/api) (10 min)
- **OpenAI API**: the fine-tuning endpoint now returns 410, the Agents API beta gains a separate evaluator with revision loops, and GPT-4o and GPT-4.1 retire on 14 January (14 to 18 December): [changelog](https://developers.openai.com/api/docs/changelog) (4 min)
- **Claude Code 2.1.347 to 2.1.353**: `CLAUDE_CONFIG_DIR` now stops `~/.claude` instructions loading, `/code-review --stack`, skills from MCP servers: [releases](https://github.com/anthropics/claude-code/releases) (6 min); **Codex CLI 0.179** asks separately before retrying a command outside its sandbox: [releases](https://github.com/openai/codex/releases) (3 min)
- **GitHub Copilot** can use a computer in cloud sessions and is generally available in Xcode (15 and 17 December): [changelog](https://blog.github.com/changelog/) (5 min)
- **MCP**: the Swift SDK reached 1.0 and Tier 1, co-maintained with Apple: [MCP blog](https://blog.modelcontextprotocol.io/posts/swift-sdk-tier-1/) (3 min); reference servers v2.9.0 stop `mcp-server-git` leaking tokens in remote URLs: [releases](https://github.com/modelcontextprotocol/servers/releases) (4 min)
- **OpenAI Skydive** lets ChatGPT operate a Mac or PC from voice or text; OpenAI says about 2 minutes per OSWorld 2.1 task against 11 before (14 December): [OpenAI](https://openai.com/index/meet-skydive/) (5 min)
- **The Go project's rules for LLM-assisted contributions**: contributors must be able to explain every line (December): [Go blog](https://go.dev/blog/llm-era) (8 min)

## Security
- **Redis's CI/CD compromise**: attacker workflows ran in its repositories; its review found no released software modified, and its package signing key changed (16 and 17 December): [Redis](https://redis.io/blog/security-incident-redis-development-systems-122026/) (7 min)
- **MCP server flaws**: indirect prompt injection in Okta's MCP server (CVE-2026-135413), command injection in CircleCI's (CVE-2026-95856), and a compromised zotero-mcp-server 0.18.1 on PyPI: [Okta CVE](https://mallory.ai/vulnerabilities/CVE-2026-135413) (3 min) · [zotero-mcp-server](https://cybersecuritynews.com/zotero-mcp-server/) (3 min)
- **1Password's root-cause report**: a fake recruiter's coding test led to a stolen GitHub CLI token and a malicious release live for 24 minutes: [1Password](https://1password.com/blog/security-incident-root-cause-remediation-nov-2026) (8 min)

## Policy
- **The open-weights fight over the TRACE Act**: an Open Intelligence Foundation letter and Andrew Ng's letter in The Batch oppose identity checks for model downloads; the bill is still in committee (18 December): [Hacker News: the letter](https://news.ycombinator.com/item?id=50913048) · [The Batch](https://www.deeplearning.ai/the-batch/) (5 min)

## Hacker News
- **Anthropic is becoming one of the greatest threats to scientific freedom** (2,887 points, 943 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50965083)
- **DeepSeek-V4.1-Flash-1214** (2,372 points, 1,015 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50889013)
- **MIT + NO CLAUDE License** (2,105 points, 510 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50966598)
- **I don't want your Claude output** (1,912 points, 849 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50927814)
- **Skydive** (1,703 points, 1,479 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50895017)
- **Mistral 5 Nano and Flash** (1,691 points, 398 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50940325)
- **We call upon Congress to protect open source and open-weight AI** (1,245 points, 410 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50913048)
- **Goodbye, Anthropic** (1,117 points, 533 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50983207)
- **Don't pay Claude API rates** (971 points, 438 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50971112)
- **Gemini Helium** (826 points, 671 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50953587)
- **Three bugs in Anthropic's verified Rattle parser** (581 points, 155 comments, read 21 December): [Hacker News](https://news.ycombinator.com/item?id=50958822)
- **Lies, damned lies, and AI benchmarks** (550 points, 194 comments, read 21 December): [Our page: the article](n:43d5c17b0d0d81209a77e26e11ed1053)
