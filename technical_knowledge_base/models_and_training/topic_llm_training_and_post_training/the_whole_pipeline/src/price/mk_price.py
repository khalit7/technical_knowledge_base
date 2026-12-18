"""Price list of disclosed training runs: the single source for data/price.json and parts/33_js_price0_data.js.

Every figure carries:
  unit  usd | gpuh | flop          (never converted into one another unless the source gives the rate)
  kind  pub (the team published it) | rep (reported: press, an executive quote) |
        est (a third party's estimate: Epoch AI, Karpathy) | der (this page's arithmetic on published numbers)
  inc   what the figure includes: run (final run compute), prior (earlier stages / the base model),
        exp (experiments, ablations, failed runs), data (paid data creation: API calls, annotation),
        staff, hw (buying hardware). y / n / u (unstated).
  cost  how a dollar figure was made: rate (GPU-hours at an assumed rental rate), bill (an actual rental or API bill),
        amort (amortised hardware and energy, an estimate), cloud (cloud list price, an estimate), unstated.
Sources were read on 2026-10-03 unless a note says otherwise (see notes.md).
Run: python3 mk_price.py   (then python3 check_price.py)
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)

S = {  # sources: title, url, date of the source
 'qorl': ('Rohan Bansal, "qorl" write-up', 'https://rohanbansal.com/qorl', '2026-09-16'),
 'mimo': ('Xiaomi MiMo-V2.6 release post', 'https://mimo.mi.com/docs/en-US/news/latest/v2-6', '2026-09-22'),
 'mimo_px': ('MiMo-V2.6 paper (alphaXiv)', 'https://www.alphaxiv.org/abs/2609.mimo-scaling-reinforcement-learning', '2026-09-21'),
 'tr_ln': ('LawNext, launch report (CTO Joel Hron)', 'https://www.lawnext.com/2026/08/thomson-reuters-launches-thomson-its-own-proprietary-llm-trained-on-westlaw-and-practical-law-content.html', '2026-08-24'),
 'tr_dec': ('The Decoder', 'https://the-decoder.com/thomson-reuters-bets-40m-on-owning-its-ai-instead-of-renting-from-openai-or-anthropic/', '2026-08'),
 'tr_batch': ('The Batch', 'https://www.deeplearning.ai/the-batch/custom-models-for-law-news-and-finance', '2026-09-04'),
 'tr_ax': ('Thomson technical report, arXiv 2608.27147', 'https://arxiv.org/abs/2608.27147', '2026-08-27'),
 'v3': ('DeepSeek-V3 Technical Report, Table 1', 'https://arxiv.org/html/2412.19437v2', '2024-12-27'),
 'r1': ('DeepSeek-R1 (Nature version, arXiv v2), Supplementary B.4.4, Table 7', 'https://arxiv.org/abs/2501.12948', '2025-09'),
 'semi': ('SemiAnalysis, DeepSeek Debates', 'https://newsletter.semianalysis.com/p/deepseek-debates', '2025-01-31'),
 'llama': ('Llama 3.1 model card', 'https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md', '2024-07-23'),
 'olmo2': ('OLMo 2 paper, Tables 6 and 19', 'https://arxiv.org/html/2501.00656v3', '2025'),
 'gpt3': ('GPT-3 paper, Table D.1', 'https://arxiv.org/abs/2005.14165', '2020-05-28'),
 'chin': ('Chinchilla paper, Table 3', 'https://arxiv.org/abs/2203.15556', '2022-03-29'),
 'alpaca': ('Stanford CRFM, Alpaca', 'https://crfm.stanford.edu/2023/03/13/alpaca.html', '2023-03-13'),
 'vicuna': ('LMSYS, Vicuna', 'https://lmsys.org/blog/2023-03-30-vicuna/', '2023-03-30'),
 's1': ('s1 paper, arXiv 2501.19393', 'https://arxiv.org/html/2501.19393', '2025-01-31'),
 's1_tc': ('TechCrunch', 'https://techcrunch.com/2025/02/05/researchers-created-an-open-rival-to-openais-o1-reasoning-model-for-under-50/', '2025-02-05'),
 'sky': ('NovaSky, Sky-T1', 'https://novasky-ai.github.io/posts/sky-t1/', '2025-01-10'),
 'llmc124': ('llm.c discussion 481', 'https://github.com/karpathy/llm.c/discussions/481', '2024-05-28'),
 'llmc16': ('llm.c discussion 677', 'https://github.com/karpathy/llm.c/discussions/677', '2024-07-11'),
 'nanochat': ('nanochat README and leaderboard', 'https://github.com/karpathy/nanochat', '2026-03-14'),
 'speed': ('modded-nanogpt record table', 'https://github.com/KellerJordan/modded-nanogpt', '2026-08-30'),
 'magic': ('Magic, >10x More Efficient Pretraining', 'https://magic.dev/blog/pretraining', '2026-09-08'),
 'epoch_db': ('Epoch AI, notable models database', 'https://epoch.ai/data/ai-models', '2026-10-03'),
 'epoch_paper': ('Cottier et al., The rising costs of training frontier AI models', 'https://arxiv.org/abs/2405.21015', '2024-05-31'),
 'aiindex': ('Stanford AI Index 2024', 'https://hai.stanford.edu/ai-index/2024-ai-index-report', '2024-04'),
 'periodic': ('Periodic Labs, Neon', 'https://periodic.com/news/nature-is-our-learning-environment', '2026-09-15'),
 'mercor': ('Mercor, 397B RL training guide with SkyRL', 'https://www.mercor.com/blog/training-frontier-knowledge-work-agents-a-397b-rl-training-guide-with-skyrl/', '2026-09-01'),
}

STAGES = [
 ['pre', 'Pretraining', '--c1'],
 ['mid', 'Mid-training', '--c5'],
 ['rl', 'Post-training (RL, often after SFT)', '--c2'],
 ['sft', 'Fine-tuning (SFT only)', '--c3'],
 ['multi', 'Several stages or a whole programme', '--c4'],
]
INC_ITEMS = [
 ['run', 'Final run compute'],
 ['prior', 'Earlier stages or the base model'],
 ['exp', 'Experiments, ablations, failed runs'],
 ['data', 'Paid data creation (API calls, annotation)'],
 ['staff', 'Staff'],
 ['hw', 'Buying the hardware'],
]
COST = {'rate': 'GPU-hours at an assumed rental rate', 'bill': 'an actual rental and API bill',
        'amort': 'amortised hardware and energy (an estimate)', 'cloud': 'cloud list prices (an estimate)',
        'unstated': 'method not stated'}
KIND = {'pub': 'published by the team', 'rep': 'reported (press or an executive)', 'est': 'third-party estimate', 'der': 'derived on this page'}


def inc(s):
    """'run prior exp data staff hw' as a 6-letter string of y/n/u."""
    return dict(zip([k for k, _ in INC_ITEMS], s))


RUN_ONLY = inc('ynnnnn')
RUN_ONLY_U = inc('ynuuun')

R = []


def run(**k):
    R.append(k)
    return k


# ------------------------------------------------------------------ 2026 runs from the current Notion page
run(id='qorl', name='Postgres query planner (4B)', org='Rohan Bansal', stage='rl', date='2026-09-16',
    bought='Qwen 3.8 4B (Empero distil) with a 21.2M-parameter LoRA: SFT on 400 GPT-6 Astra trajectories, then RL with an anchored GRPO variant. 1.81x geometric-mean speedup on the 113 Join Order Benchmark queries (the best of up to 15 candidate plans per query; a single rollout gives 1.41x).',
    figs=[
      dict(unit='usd', v=1200, kind='pub', what='whole project bill', calc='~$800 renting a 2x H100 SXM node from Lambda for ~95 hours, plus ~$400 of OpenAI API fees for the Astra trajectories', inc=inc('yyyynn'), cost='bill',
           excl='The author\'s own two RTX 3090s (the SFT ran on them) and their electricity (about $9 a day) are not counted; no staff cost.'),
      dict(unit='gpuh', v=190, kind='der', what='rented H100-hours', calc='2 GPUs x ~95 hours', inc=inc('yyuynn'), gpu='H100',
           excl='Local RTX 3090 hours not counted.'),
    ], src=['qorl'],
    notes=['The old page said "hundreds of dollars"; the write-up says $1,200 in all ($800 rented compute, $400 API).',
           'SFT used 400 trajectories (100 + 300), not 420; 440 were generated, 40 kept for validation.'])

run(id='mimo_pro', name='MiMo-V2.6-Pro, final RL stage', org='Xiaomi', stage='rl', date='2026-09-22',
    bought='Final reinforcement-learning stage of a 1.02T-total, 42B-active MoE (MIT licence): 30 steps in under six days, with the MoE router frozen for stability.',
    figs=[dict(unit='usd', v=2.62e6, kind='pub', what='final RL stage', calc='stated as "around 2.62 million US dollars"; no GPU count, GPU-hours or rate given', inc=inc('ynnnnn'), cost='unstated',
               excl='Pretraining, mid-training, earlier RL, building the RL tasks (about 7K in four families, which the release post calls "7,000+ environments") and staff are outside the figure. Whether sandboxes and rollout inference are inside it is not stated.')],
    src=['mimo', 'mimo_px'],
    notes=['Flash and Pro together ran about 750,000 trajectories in the six days.',
           'The old page said the 7,000 environments were "the expensive part rather than the GPU time". Xiaomi gives no breakdown, so that is unconfirmed. The "7,000+ environments" of the release post are about 7K tasks in four families (code, cyber, general, visual) in the model card and report.'])

run(id='mimo_flash', name='MiMo-V2.6-Flash, final RL stage', org='Xiaomi', stage='rl', date='2026-09-22',
    bought='The same final RL stage on the 309B-total, 15B-active sibling: 30 steps, under six days.',
    figs=[dict(unit='usd', v=9e5, kind='pub', what='final RL stage', calc='about $0.9M in the report (alphaXiv); the release post says "around 850,000" US dollars; method not given', inc=inc('ynnnnn'), cost='unstated',
               excl='As for Pro: earlier stages, environments and staff are outside it.')],
    src=['mimo'])

run(id='thomson', name='Thomson-1.0-Large', org='Thomson Reuters', stage='mid', date='2026-08-24',
    bought='Continual training of Qwen3.5-397B-A17B on 200B tokens curated from a 19T-token pool (proprietary legal, tax and news content), DPO against a constitution, GSPO for context compaction. Narrowly beats general frontier models on Thomson Reuters\' own legal, tax and news tasks.',
    figs=[
      dict(unit='usd', v=4.5e5, kind='rep', what='final training run', calc='CTO Joel Hron at a media briefing: "the final training run for the version launching today cost just $450,000"', inc=inc('ynnnnn'), cost='unstated',
           excl='Everything before the final run: data curation, experiments, staff.'),
      dict(unit='usd', v=4.0e7, kind='rep', what='two-year programme, talent and compute', calc='the company: "some $40 million ... over the past two years, covering both talent and compute"', inc=inc('yyyuyu'), cost='unstated',
           excl='The content itself (decades of Westlaw, Practical Law, Checkpoint and Reuters) and the domain experts\' hours, per The Decoder.'),
    ], src=['tr_ln', 'tr_dec', 'tr_batch', 'tr_ax'],
    notes=['The old page called the $40M a mid-training run "in three months". The launch coverage says it covers talent and compute over about two years; The Batch\'s "three months" is the outlier. The run itself cost $450,000.',
           'The technical report\'s abstract claims "compute and personnel budgets substantially lower than commonly thought" without a number.',
           'It shares its base model with the Mercor and SkyRL run (Qwen3.5-397B-A17B), (listed under prices that are not there), so the matching parameter count is not a coincidence.'])

# ------------------------------------------------------------------ DeepSeek
run(id='dsv3', name='DeepSeek-V3', org='DeepSeek', stage='multi', date='2024-12-27',
    bought='671B-total, 37B-active MoE trained on 14.8T tokens, then extended to 128K context and post-trained (SFT and RL); matched GPT-4o-class models at release.',
    figs=[
      dict(unit='usd', v=5.576e6, kind='pub', what='official run, all three stages', calc='2,788K H800 GPU-hours x an assumed $2 per GPU-hour', inc=inc('yynnnn'), cost='rate',
           excl='The paper: "excluding the costs associated with prior research and ablation experiments on architectures, algorithms, or data". Hardware, staff, and the R1-series models that generated its reasoning data are not counted either.'),
      dict(unit='gpuh', v=2.788e6, kind='pub', what='official run, all three stages', calc='2,664K + 119K + 5K H800 GPU-hours', inc=inc('yynnnn'), gpu='H800'),
      dict(unit='flop', v=3.3e24, kind='est', what='pretraining, 6ND', calc='Epoch AI: 6 x 37B x 14.8T = 3.29e24 (the paper gives no FLOP total)', inc=inc('ynnnnn')),
    ],
    parts=[dict(name='DeepSeek-V3 pretraining', stage='pre', usd=5.328e6, gpuh=2.664e6),
           dict(name='DeepSeek-V3 context extension', stage='mid', usd=0.238e6, gpuh=0.119e6),
           dict(name='DeepSeek-V3 post-training', stage='rl', usd=0.01e6, gpuh=0.005e6)],
    src=['v3', 'semi'],
    notes=['Epoch AI lists DeepSeek-V3 at $5.39M in 2023 dollars: that is the paper\'s own figure converted, not an independent estimate.',
           'SemiAnalysis estimate DeepSeek\'s fleet at about 50,000 Hopper GPUs and $1.6B of server capex: an outside estimate of what the company owns, not the cost of this run.'],
    page='3c65c17b0d0d815fb8dac9ba1e35ab81')

run(id='dsr1', name='DeepSeek-R1 (RL on V3-Base)', org='DeepSeek', stage='rl', date='2025-09',
    bought='R1-Zero (pure RL with GRPO on V3-Base) and R1 (cold-start SFT, then RL); o1-level maths and code at release.',
    figs=[
      dict(unit='usd', v=2.94e5, kind='pub', what='R1-Zero, SFT data, R1', calc='147K H800 GPU-hours x $2 (101K + 5K + 41K)', inc=inc('ynnnnn'), cost='rate',
           excl='V3-Base itself ($5.576M above), experiments and staff.'),
      dict(unit='gpuh', v=1.47e5, kind='pub', what='R1-Zero, SFT data, R1', calc='101K + 5K + 41K H800 GPU-hours', inc=inc('ynnnnn'), gpu='H800'),
    ],
    parts=[dict(name='DeepSeek-R1-Zero RL', stage='rl', usd=2.02e5, gpuh=1.01e5),
           dict(name='DeepSeek-R1 SFT data creation', stage='sft', usd=0.10e5, gpuh=0.05e5),
           dict(name='DeepSeek-R1 RL', stage='rl', usd=0.82e5, gpuh=0.41e5)],
    src=['r1'], notes=['R1-Zero: 64 x 8 H800s for about 198 hours. R1: the same 512 GPUs for "about 4 days, or roughly 80 hours" (the text disagrees with itself; 80 hours reproduces 41K).',
                       'The whole R1 bill is 5.3% of V3\'s whole run\'s GPU-hours (2.788M), 5.5% of its 2.664M pretraining hours (derived).'],
    page='3c65c17b0d0d813faca4f7a51eaa0c65')

# ------------------------------------------------------------------ Meta, AI2, OpenAI, DeepMind: published compute
run(id='llama405', name='Llama 3.1 405B', org='Meta', stage='multi', date='2024-07-23',
    bought='Dense 405B model on 15.6T tokens, then post-trained; the largest open dense model of its time.',
    figs=[
      dict(unit='gpuh', v=30.84e6, kind='pub', what='"total GPU time required for training"', calc='model card table; H100-80GB', inc=inc('yuuunn'), gpu='H100'),
      dict(unit='flop', v=3.8e25, kind='pub', what='pretraining', calc='stated in the paper; 6 x 405B x 15.6T = 3.8e25', inc=inc('ynnnnn')),
      dict(unit='usd', v=52.9e6, kind='est', what='final run, amortised hardware and energy', calc='Epoch AI database, 2023 dollars', inc=inc('ynnnnn'), cost='amort'),
      dict(unit='usd', v=176.0e6, kind='est', what='final run at cloud prices', calc='Epoch AI database, 2023 dollars', inc=inc('ynnnnn'), cost='cloud'),
    ], src=['llama', 'epoch_db'], notes=['The card\'s 39.3M GPU-hours is 8B + 70B + 405B together (1.46M + 7.0M + 30.84M). Whether post-training and failed runs are inside "total GPU time" is not stated.'],
    page='3c65c17b0d0d81aca58ccb9d720b474e')
run(id='llama70', name='Llama 3.1 70B', org='Meta', stage='multi', date='2024-07-23',
    bought='Dense 70B sibling of the 405B.', figs=[dict(unit='gpuh', v=7.0e6, kind='pub', what='"total GPU time required for training"', calc='model card table; H100-80GB', inc=inc('yuuunn'), gpu='H100')], src=['llama'])
run(id='llama8', name='Llama 3.1 8B', org='Meta', stage='multi', date='2024-07-23',
    bought='Dense 8B sibling of the 405B.', figs=[dict(unit='gpuh', v=1.46e6, kind='pub', what='"total GPU time required for training"', calc='model card table; H100-80GB', inc=inc('yuuunn'), gpu='H100')], src=['llama'])

run(id='olmo2_7', name='OLMo 2 7B', org='Ai2', stage='pre', date='2024-12-31',
    bought='Fully open 7B (weights, data, code, logs) trained on about 4T tokens with a mid-training anneal.',
    figs=[dict(unit='flop', v=1.8e23, kind='pub', what='pretraining', calc='Table 6, 1.8 x 10^23', inc=inc('ynnnnn'))], src=['olmo2'],
    notes=['Ai2 publish energy, not GPU-hours or dollars: 131 MWh of GPU power for the 7B pretraining (Table 19).'], page='3c65c17b0d0d81fb9857fb956165ae1c')
run(id='olmo2_13', name='OLMo 2 13B', org='Ai2', stage='pre', date='2024-12-31',
    bought='Fully open 13B, same recipe.', figs=[dict(unit='flop', v=4.6e23, kind='pub', what='pretraining', calc='Table 6, 4.6 x 10^23', inc=inc('ynnnnn'))], src=['olmo2'],
    notes=['257 MWh of GPU power (Table 19). The text\'s "about 391 MWh" for 7B and 13B together matches neither the column sum (388) nor the sum with data-centre overhead.'], page='3c65c17b0d0d81fb9857fb956165ae1c')
run(id='olmo2_32', name='OLMo 2 32B', org='Ai2', stage='pre', date='2025-03',
    bought='Fully open 32B, same recipe.', figs=[dict(unit='flop', v=1.3e24, kind='pub', what='pretraining', calc='Table 6, 13.0 x 10^23', inc=inc('ynnnnn'))], src=['olmo2'], page='3c65c17b0d0d81fb9857fb956165ae1c')

run(id='gpt3', name='GPT-3 175B', org='OpenAI', stage='pre', date='2020-05-28',
    bought='The 175B model behind in-context learning.',
    figs=[dict(unit='flop', v=3.14e23, kind='pub', what='pretraining', calc='Table D.1: 3,640 petaflop/s-days', inc=inc('ynnnnn')),
          dict(unit='usd', v=2.12e6, kind='est', what='final run, amortised hardware and energy', calc='Epoch AI database, 2023 dollars', inc=inc('ynnnnn'), cost='amort'),
          dict(unit='usd', v=4.49e6, kind='est', what='final run at cloud prices', calc='Epoch AI database, 2023 dollars', inc=inc('ynnnnn'), cost='cloud')],
    src=['gpt3', 'epoch_db'], page='3c65c17b0d0d8193ac92c7648cfaca12')
run(id='chin', name='Chinchilla 70B', org='DeepMind', stage='pre', date='2022-03-29',
    bought='70B on 1.4T tokens: Gopher\'s compute, allocated compute-optimally.',
    figs=[dict(unit='flop', v=5.76e23, kind='pub', what='pretraining', calc='Table 3; the same budget as Gopher 280B', inc=inc('ynnnnn'))], src=['chin'], page='3c65c17b0d0d8116b7ddffba5c599f3f')

# ------------------------------------------------------------------ Epoch AI estimates for frontier runs (no lab figure exists)
run(id='gpt4', name='GPT-4', org='OpenAI', stage='pre', date='2023-03-15',
    bought='OpenAI\'s 2023 frontier model.',
    figs=[dict(unit='usd', v=37.3e6, kind='est', what='final run, amortised hardware and energy', calc='Epoch AI database, 2023 dollars (the 2024 paper rounds it to $40M)', inc=inc('ynnnnn'), cost='amort'),
          dict(unit='usd', v=81.4e6, kind='est', what='final run at cloud prices', calc='Epoch AI database, 2023 dollars (the AI Index 2024 printed $78M)', inc=inc('ynnnnn'), cost='cloud'),
          dict(unit='usd', v=90e6, kind='est', what='hardware over the whole development', calc='Epoch paper: amortised hardware for all of development, final run plus experiments; staff not included', inc=inc('yyynnn'), cost='amort'),
          dict(unit='flop', v=2.1e25, lo=8.2e24, hi=4.4e25, kind='est', what='pretraining', calc='Epoch AI, "likely"; 90% interval 8.2e24 to 4.4e25', inc=inc('ynnnnn'))],
    src=['epoch_db', 'epoch_paper', 'aiindex'],
    notes=['Epoch put the hardware used at about $806M to buy: a different kind of number (capital, reused for other work), kept off the chart.'])
run(id='gemini_ultra', name='Gemini 1.0 Ultra', org='Google DeepMind', stage='pre', date='2023-12-06',
    bought='Google\'s 2023 frontier model.',
    figs=[dict(unit='usd', v=30.7e6, kind='est', what='final run, amortised hardware and energy', calc='Epoch AI database, 2023 dollars', inc=inc('ynnnnn'), cost='amort'),
          dict(unit='usd', v=206e6, kind='est', what='final run at cloud prices', calc='Epoch AI database, 2023 dollars (the AI Index 2024 printed $191M)', inc=inc('ynnnnn'), cost='cloud'),
          dict(unit='flop', v=5.0e25, kind='est', what='pretraining', calc='Epoch AI, "speculative"', inc=inc('ynnnnn'))],
    src=['epoch_db', 'aiindex'], notes=['The two Epoch methods differ by 6.7x here against 2.2x for GPT-4: how a run is priced moves the figure more than which run it is.'])
run(id='gpt45', name='GPT-4.5', org='OpenAI', stage='pre', date='2025-02-27',
    bought='OpenAI\'s largest pretraining run to its release.',
    figs=[dict(unit='usd', v=366e6, kind='est', what='final run, amortised hardware and energy', calc='Epoch AI database, 2023 dollars', inc=inc('ynnnnn'), cost='amort'),
          dict(unit='flop', v=3.8e26, kind='est', what='pretraining', calc='Epoch AI, "likely": a median 187M H100-hours at 20 to 40% utilisation', inc=inc('ynnnnn'))],
    src=['epoch_db'])
run(id='grok4', name='Grok 4', org='xAI', stage='multi', date='2025-07-09',
    bought='xAI\'s 2025 model, with RL compute said to approach pretraining compute.',
    figs=[dict(unit='usd', v=388e6, kind='est', what='final run incl. RL, amortised hardware and energy', calc='Epoch AI database, 2023 dollars', inc=inc('yynnnn'), cost='amort'),
          dict(unit='flop', v=5.0e26, kind='est', what='pretraining plus RL', calc='Epoch AI, "speculative": Grok 3\'s pretraining plus an assumed RL share', inc=inc('yynnnn'))],
    src=['epoch_db'])

# ------------------------------------------------------------------ the cheap end
run(id='alpaca', name='Alpaca 7B', org='Stanford CRFM', stage='sft', date='2023-03-13',
    bought='LLaMA 7B fine-tuned on 52K instruction demonstrations generated with OpenAI\'s text-davinci-003.',
    figs=[dict(unit='usd', v=600, kind='pub', what='data plus fine-tuning, upper bound', calc='under $500 of OpenAI API calls for the data plus under $100 for 3 hours on 8 A100-80GB', inc=inc('ynnynn'), cost='bill',
               excl='LLaMA 7B\'s pretraining (Meta\'s), experiments and staff.'),
          dict(unit='gpuh', v=24, kind='der', what='fine-tuning', calc='8 A100s x 3 hours', inc=inc('ynnnnn'), gpu='A100')],
    src=['alpaca'])
run(id='vicuna', name='Vicuna-13B', org='LMSYS', stage='sft', date='2023-03-30',
    bought='LLaMA 13B fine-tuned on 70K ChatGPT conversations shared on ShareGPT.',
    figs=[dict(unit='usd', v=300, kind='pub', what='fine-tuning, spot instances', calc='"around $300" on 8 A100s for one day, using SkyPilot managed spot instances', inc=inc('ynnnnn'), cost='bill',
               excl='The base model, data collection, experiments and staff. Vicuna-7B: $140.'),
          dict(unit='gpuh', v=192, kind='der', what='fine-tuning', calc='8 A100s x 24 hours ("one day")', inc=inc('ynnnnn'), gpu='A100')],
    src=['vicuna'])
run(id='s1', name='s1-32B', org='Stanford, U. Washington', stage='sft', date='2025-01-31',
    bought='Qwen2.5-32B-Instruct fine-tuned on 1,000 reasoning traces from Gemini 2.0 Flash Thinking, plus budget forcing ("Wait") at test time.',
    figs=[dict(unit='usd', v=50, kind='rep', what='fine-tuning compute, upper bound', calc='TechCrunch: "under $50 in cloud compute credits"; a co-author told TechCrunch about $20 at current prices', inc=inc('ynnnnn'), cost='unstated',
               excl='Data generation (Gemini API calls), selecting the 1,000 examples from 59K, the base model, staff.'),
          dict(unit='gpuh', v=16 * 26 / 60, kind='der', what='fine-tuning', calc='16 H100s x 26 minutes (the paper)', inc=inc('ynnnnn'), gpu='H100')],
    src=['s1', 's1_tc'], notes=['The paper gives only the time and the GPUs; the dollar figure comes from press coverage. $50 implies about $7.2 per H100-hour, $20 about $2.9 (derived).'])
run(id='skyt1', name='Sky-T1-32B-Preview', org='NovaSky (UC Berkeley)', stage='sft', date='2025-01-10',
    bought='Qwen2.5-32B-Instruct fine-tuned on 17K reasoning traces generated with QwQ-32B-Preview; o1-preview-level maths.',
    figs=[dict(unit='usd', v=450, kind='pub', what='fine-tuning', calc='8 H100s for 19 hours "according to Lambda Cloud pricing"', inc=inc('ynnnnn'), cost='rate',
               excl='Generating the traces with QwQ, rejection sampling, the base model, staff.'),
          dict(unit='gpuh', v=152, kind='der', what='fine-tuning', calc='8 H100s x 19 hours', inc=inc('ynnnnn'), gpu='H100')],
    src=['sky'])
run(id='llmc124', name='GPT-2 124M in llm.c', org='Andrej Karpathy', stage='pre', date='2024-05-28',
    bought='A GPT-2 small reproduction on 10B FineWeb tokens: HellaSwag 29.9 against the original\'s 29.4.',
    figs=[dict(unit='usd', v=20, kind='pub', what='pretraining', calc='~90 minutes on one 8x A100-80GB node at ~$14 an hour (Lambda)', inc=inc('ynnnnn'), cost='rate'),
          dict(unit='gpuh', v=12, kind='der', what='pretraining', calc='8 A100s x 1.5 hours', inc=inc('ynnnnn'), gpu='A100')],
    src=['llmc124'])
run(id='llmc16', name='GPT-2 1.6B in llm.c', org='Andrej Karpathy', stage='pre', date='2024-07-11',
    bought='A GPT-2 XL reproduction on about 33.6B FineWeb-Edu tokens: HellaSwag about 51%, past the original.',
    figs=[dict(unit='usd', v=672, kind='pub', what='pretraining', calc='one 8x H100 node for 24 hours ($28 an hour, $3.50 per GPU-hour, derived)', inc=inc('ynnnnn'), cost='rate'),
          dict(unit='gpuh', v=192, kind='der', what='pretraining', calc='8 H100s x 24 hours', inc=inc('ynnnnn'), gpu='H100')],
    src=['llmc16'])
run(id='gpt2_2019', name='GPT-2 1.5B (2019)', org='OpenAI', stage='pre', date='2019-02-14',
    bought='The original GPT-2, the target the two reproductions above beat.',
    figs=[dict(unit='usd', v=43000, kind='est', what='pretraining', calc='Karpathy\'s estimate, "approximately $43,000", in the nanochat README; OpenAI never published one', inc=inc('ynnnnn'), cost='unstated')],
    src=['nanochat'])
run(id='nanochat', name='nanochat, time to GPT-2', org='Andrej Karpathy and contributors', stage='pre', date='2026-03-14',
    bought='A model past GPT-2\'s DCLM CORE score (0.2565) trained from scratch on one 8x H100 node.',
    figs=[dict(unit='usd', v=48, kind='pub', what='pretraining', calc='"~2 hours of 8XH100 GPU node" at ~$3 per GPU-hour ($24 an hour); "closer to ~$15" on spot', inc=inc('ynnnnn'), cost='rate'),
          dict(unit='gpuh', v=8 * 1.65, kind='der', what='pretraining, leaderboard record', calc='8 H100s x 1.65 hours (record 6, 14 March 2026)', inc=inc('ynnnnn'), gpu='H100')],
    src=['nanochat'], notes=['At the README\'s own $24 an hour, the 1.65-hour record costs about $40 (derived).'])
run(id='speed1', name='NanoGPT speedrun, record 1', org='llm.c baseline', stage='pre', date='2024-05-28',
    bought='124M model to 3.28 validation loss on FineWeb.',
    figs=[dict(unit='gpuh', v=8 * 45 / 60, kind='der', what='pretraining to the target', calc='8 H100s x 45 minutes', inc=inc('ynnnnn'), gpu='H100')], src=['speed'])
run(id='speed92', name='NanoGPT speedrun, record 92', org='@DevenPzak and contributors', stage='pre', date='2026-08-30',
    bought='The same 3.28 loss, now with Muon, FP8, sampled softmax and an n-gram table, on under 330M tokens.',
    figs=[dict(unit='gpuh', v=8 * 0.665 / 60, kind='der', what='pretraining to the target', calc='8 H100s x 0.665 minutes', inc=inc('ynnnnn'), gpu='H100')], src=['speed'],
    notes=['45 / 0.665 = 68x faster than record 1 on the same hardware (derived). Records time the final run only; the search that found each trick is not counted.'])

run(id='magic23', name='Magic V5, e23 run', org='Magic', stage='pre', date='2026-09-08',
    bought='A base model Magic says matches DeepSeek V4 Pro Base on held-out bits-per-byte.',
    figs=[dict(unit='flop', v=1.58e23, kind='pub', what='pretraining, 6ND', calc='Magic\'s footnote table', inc=inc('ynnnnn')),
          dict(unit='usd', v=5e5, kind='pub', what='pretraining, Magic\'s conversion', calc='"~$0.5M on GB200"; rate not stated', inc=inc('ynnnnn'), cost='rate')],
    src=['magic'], times=True)
run(id='magic24', name='Magic V5, e24 run', org='Magic', stage='pre', date='2026-09-08',
    bought='"Meaningfully outperformed all publicly available open base models on perplexity evals" (Magic).',
    figs=[dict(unit='flop', v=1.63e24, kind='pub', what='pretraining, 6ND', calc='Magic\'s footnote table', inc=inc('ynnnnn')),
          dict(unit='usd', v=4e6, kind='pub', what='pretraining, Magic\'s conversion', calc='"We continued scaling 10x (~$4M)"; rate not stated', inc=inc('ynnnnn'), cost='rate')],
    src=['magic'], notes=['The FLOPs grew 10.3x but the dollars 8x; Magic gives no rate, so the two cannot be reconciled.'])
run(id='dsv4pro', name='DeepSeek V4 Pro Base (Magic\'s count)', org='DeepSeek', stage='pre', date='2026',
    bought='The open base model Magic compares itself against.',
    figs=[dict(unit='flop', v=9.67e24, kind='est', what='pretraining, 6ND', calc='Magic: 6 x 48.85B active (without embeddings and MTP) x 33T tokens', inc=inc('ynnnnn'))],
    src=['magic'])
run(id='opt175', name='OPT-175B', org='Meta', stage='pre', date='2022-05-03',
    bought='Meta\'s open GPT-3-sized model, with its training logbook published.',
    figs=[dict(unit='usd', v=1.98e6, kind='der', what='final run, from the logbook', calc='Epoch: 793.5 hours at the logbook\'s $2,500 an hour', inc=inc('ynnnnn'), cost='bill',
               excl='Meta\'s own estimate of the whole project was roughly twice this (Epoch).')],
    src=['epoch_paper'])

UNPRICED = [
 dict(name='Mercor with SkyRL: RL of Qwen3.5-397B-A17B', d='2026-09-01', src='mercor',
      txt='1,928 expert-made tasks; APEX-Agents Pass@1 from 16.11% to 27.29% (+69% relative). The guide gives node ratios (12 inference to 8 training nodes for the 397B run) but no dollars, GPU-hours or duration.'),
 dict(name='Periodic Neon', d='2026-09-15', src='periodic',
      txt='Mid-training and RL of Kimi K2.6 (1T) on laboratory data; 55.3% on FrontierXRD. "Our final training run used 1,300 H200 GPUs", with no duration. At the $2.5 per H200-hour Periodic uses for inference costing, that fleet costs $3,250 an hour, so the old page\'s "three orders of magnitude" above $1,200 (about $1.2M) would be about 15 days: neither confirmed nor ruled out.'),
 dict(name='MiMo-V2.6 GPU-hours', d='2026-09-22', src='mimo',
      txt='Xiaomi give dollars for the final RL stage but no GPU type, count, GPU-hours or rate, so the $2.62M cannot be checked against compute.'),
]


def out():
    data = dict(asof='2026-10-03', stages=STAGES, inc_items=INC_ITEMS, cost=COST, kind=KIND,
                sources={k: dict(t=v[0], u=v[1], d=v[2]) for k, v in S.items()}, runs=R, unpriced=UNPRICED)
    os.makedirs(os.path.join(SRC, 'data'), exist_ok=True)
    with open(os.path.join(SRC, 'data', 'price.json'), 'w') as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    with open(os.path.join(SRC, 'parts', '33_js_price0_data.js'), 'w') as f:
        f.write('// Generated by src/price/mk_price.py from the sources in src/price/notes.md. Do not edit by hand.\n')
        f.write('window.PRICE=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    n = sum(len(r['figs']) for r in R)
    print('runs', len(R), 'figures', n, 'unpriced', len(UNPRICED))


if __name__ == '__main__':
    out()
