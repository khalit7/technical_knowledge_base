// Open Meta models from config.json (Unsloth mirrors for Meta's gated repos; meta-models for Glimmer).
// h width, L layers, nh query heads, kv key-value heads, hd head size, ff dense FFN width, V vocabulary,
// moe: {E experts, fe expert width, every: MoE layer interval}, glob layers with full context, win local window (0 = none)
const MODELS={
 l8:{n:'Llama 3.1 8B',h:4096,L:32,nh:32,kv:8,hd:128,ff:14336,V:128256,glob:32,win:0,ctx:131072,pub:8e9,pubs:'8B (model name)',cfg:'https://huggingface.co/unsloth/Meta-Llama-3.1-8B/blob/main/config.json'},
 l70:{n:'Llama 3.1 70B',h:8192,L:80,nh:64,kv:8,hd:128,ff:28672,V:128256,glob:80,win:0,ctx:131072,pub:70e9,pubs:'70B (model name)',cfg:'https://huggingface.co/unsloth/Meta-Llama-3.1-70B/blob/main/config.json'},
 l33:{n:'Llama 3.3 70B',h:8192,L:80,nh:64,kv:8,hd:128,ff:28672,V:128256,glob:80,win:0,ctx:131072,pub:70e9,pubs:'70B (model name; same shape as 3.1 70B)',cfg:'https://huggingface.co/unsloth/Llama-3.3-70B-Instruct/blob/main/config.json'},
 l405:{n:'Llama 3.1 405B',h:16384,L:126,nh:128,kv:8,hd:128,ff:53248,V:128256,glob:126,win:0,ctx:131072,pub:405e9,pubs:'405B (model name)',cfg:'https://huggingface.co/unsloth/Meta-Llama-3.1-405B-Instruct-bnb-4bit/blob/main/config.json'},
 sco:{n:'Llama 4 Scout',h:5120,L:48,nh:40,kv:8,hd:128,ff:16384,V:202048,moe:{E:16,fe:8192,every:1},glob:12,win:8192,ctx:10485760,pub:109e9,pubs:'109B total, 17B active (model card)',vis:true,cfg:'https://huggingface.co/unsloth/Llama-4-Scout-17B-16E-Instruct/blob/main/config.json'},
 mav:{n:'Llama 4 Maverick',h:5120,L:48,nh:40,kv:8,hd:128,ff:16384,V:202048,moe:{E:128,fe:8192,every:2},glob:12,win:8192,ctx:1048576,pub:400e9,pubs:'400B total, 17B active (model card)',vis:true,cfg:'https://huggingface.co/unsloth/Llama-4-Maverick-17B-128E-Instruct/blob/main/config.json'},
 gli:{n:'Muse Glimmer 30B',h:6656,L:52,nh:32,kv:2,hd:128,ff:19968,V:202048,gate:true,visP:1.8e9,glob:13,win:2048,ctx:131072,pub:29.6e9,pubs:'29.6B including the vision encoder (model card)',cfg:'https://huggingface.co/meta-models/Muse-Glimmer-30B/blob/main/config.json'}
};
function params(m){
  const att=m.h*m.nh*m.hd*2+m.h*m.kv*m.hd*2, gate=m.gate?m.h*m.nh*m.hd:0, emb=2*m.V*m.h;
  let ffT=0,ffA=0,nMoE=0,router=0,exp=0;
  if(m.moe){exp=3*m.h*m.moe.fe;for(let i=0;i<m.L;i++){const isM=m.moe.every===1||((i+1)%m.moe.every===0);
      if(isM){nMoE++;ffT+=m.moe.E*exp+exp+m.h*m.moe.E;ffA+=2*exp+m.h*m.moe.E;router+=m.h*m.moe.E}else{ffT+=3*m.h*m.ff;ffA+=3*m.h*m.ff}}}
  else{ffT=ffA=m.L*3*m.h*m.ff}
  const attT=m.L*(att+gate),vis=m.visP||0;
  return {att:attT,ff:ffT,ffA,emb,vis,router,nMoE,exp,total:attT+ffT+emb+vis,active:attT+ffA+emb+vis,text:attT+ffT+emb};
}
const kvTok=m=>2*m.kv*m.hd*2; // bytes per token per layer, BF16
function kvBytes(m,ctx){const loc=m.L-m.glob;return m.glob*kvTok(m)*ctx+loc*kvTok(m)*Math.min(ctx,m.win||ctx)}
// Lineage: [date, lane (o open weights, c closed, g organisation), open 1/0, title, text, source url, source label]
const LINE=[
['2023-02-24','o',1,'LLaMA (Llama 1)','7B, 13B, 33B and 65B, trained only on public data: 1.0T tokens for the 7B and 13B, 1.4T for the 33B and 65B; 2,048-token context. Research licence; the weights leaked, and llama.cpp followed. The 13B beat GPT-3 (175B) on most benchmarks.','https://arxiv.org/abs/2302.13971','LLaMA paper'],
['2023-07-18','o',1,'Llama 2','7B, 13B and 70B on 2T tokens, 4,096-token context; grouped-query attention in the 70B; chat models tuned with rejection sampling and PPO. The first Llama licence allowing commercial use, with the 700-million-user clause.','https://arxiv.org/abs/2307.09288','Llama 2 paper'],
['2024-04-18','o',1,'Llama 3','8B and 70B dense on about 15T tokens, 128K-token vocabulary, 8K context, grouped-query attention at every size.','https://arxiv.org/abs/2407.21783','Llama 3 paper'],
['2024-07-23','o',1,'Llama 3.1 (405B)','The 405B dense flagship on 15.6T tokens and 3.8×10²⁵ FLOPs, with updated 8B and 70B; 128K context; post-training by rejection sampling, SFT and DPO.','https://arxiv.org/abs/2407.21783','Llama 3 paper'],
['2024-09-25','o',1,'Llama 3.2','11B and 90B vision models; 1B and 3B text models for devices, 128K context.','https://ai.meta.com/blog/llama-3-2-connect-2024-vision-edge-mobile-devices/','Meta'],
['2024-12-06','o',1,'Llama 3.3 70B','Near-405B quality through post-training with over 25M synthetic examples: MATH 77.0 against the 405B\'s 73.8.','https://huggingface.co/meta-llama/Llama-3.3-70B-Instruct','model card'],
['2025-04-05','o',1,'Llama 4 Scout and Maverick','Meta\'s first MoE models: Scout 109B total and 17B active, 16 experts, 10M claimed context; Maverick 400B and 17B, 128 experts, 1M context. Early fusion, FP8 training, iRoPE. Behemoth (about 2T total, 288B active) previewed, never shipped.','https://ai.meta.com/blog/llama-4-multimodal-intelligence/','Meta'],
['2025-04-08','g',0,'The LMArena episode','The 1417 score came from an unreleased experimental chat checkpoint; LMArena changed its policies.','https://www.theregister.com/2025/04/08/meta_llama4_cheating/','The Register'],
['2025-06-30','g',0,'Meta Superintelligence Labs formed','Under Alexandr Wang, after Meta took a 49% non-voting stake in Scale AI for more than $14 billion.','https://en.wikipedia.org/wiki/Meta_Superintelligence_Labs','Wikipedia'],
['2025-08-15','g',0,'MSL restructured into four groups','TBD Lab, FAIR, Products and Applied Research, MSL Infra. (Month only in the source; drawn mid-month.)','https://en.wikipedia.org/wiki/Meta_Superintelligence_Labs','Wikipedia'],
['2025-10-15','g',0,'600 jobs cut at MSL','(Month only in the source; drawn mid-month.)','https://en.wikipedia.org/wiki/Meta_Superintelligence_Labs','Wikipedia'],
['2025-11-20','g',0,'Yann LeCun leaves','FAIR\'s founding director leaves to found Advanced Machine Intelligence Labs.','https://en.wikipedia.org/wiki/Meta_Superintelligence_Labs','Wikipedia'],
['2026-04-08','c',0,'Muse Spark','First MSL frontier model (code name Avocado), on a stack rebuilt from scratch; closed weights, no public API at launch; 52 on the Intelligence Index of the time against Llama 4 Maverick\'s 18.','https://venturebeat.com/technology/goodbye-llama-meta-launches-new-proprietary-ai-model-muse-spark-first-since','VentureBeat'],
['2026-07-05','c',0,'Muse Image','The image model code-named Mango, shipped quietly in early July. (Early July in the source; drawn on the 5th.)','https://the-agent-report.com/2026/07/meta-ai-mango-avocado-open-source-retreat-2026/','The Agent Report'],
['2026-07-09','c',0,'Muse Spark 1.1','Meta\'s first paid, OpenAI-compatible API.','https://codersera.com/blog/muse-spark-complete-guide-2026/','Codersera'],
['2026-08-05','c',0,'Muse Spark 1.2 and Muse Code','$1.25 and $4.25 per million tokens; Muse Code, a terminal and CI coding agent; about 57 on the index of the time.','https://en.wikipedia.org/wiki/Muse_Spark','Wikipedia'],
['2026-08-10','o',1,'Muse Glimmer 30B','29.6B dense multimodal, 131K context, Apache 2.0; distilled from Muse Spark; 17 GB 4-bit build for 24 GB GPUs; 17.5 on Intelligence Index v4.3.','https://huggingface.co/meta-models/Muse-Glimmer-30B','model card'],
['2026-09-01','c',0,'Muse Voice Transcribe','Streaming speech recognition with speaker identification, more than 70 languages.','https://9to5mac.com/2026/09/01/meta-launches-muse-voice-transcribe-for-real-time-voice-dictation-on-mac/','9to5Mac'],
['2026-09-02','c',0,'Muse Spark 1.3','61 (xhigh) and 62 (max) on the index at release; 45.1 and 48.1 on v4.3. About 20% fewer tool calls and 25% fewer tokens than 1.2. 1M context.','https://research.meta.ai/blog/introducing-muse-spark-1-3','Meta'],
['2026-09-08','c',0,'The Meta Muse agent','Personal agent in a per-user cloud VM with surrogate credentials and Sentinel egress control; US, iOS, Android, web and WhatsApp.','https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/','Meta'],
['2026-09-22','g',0,'Mac client flaw disclosed','Local malware could redirect the Mac client\'s dictation traffic and capture its authentication data.','https://cybersecuritynews.com/metas-muse-ai-agent-0-day-vulnerability/','Cybersecurity News'],
['2026-10-12','c',0,'Muse Wonder and Wonder Full','Meta\'s first frontier model: Wonder on the API at $4 / $20 (52 on Intelligence Index v4.3); Wonder Full, 56, only in Muse Code subscriptions. Closed weights.','https://research.meta.ai/blog/muse-wonder','Meta'],
['2026-10-15','o',1,'Muse Spark Open','816B total, 42B active MoE, 1M context, Muse Model License; 39 on Intelligence Index v4.3; first large open Meta model since Llama 4.','https://huggingface.co/meta-models/Muse-Spark-Open-816B-A42B','model card'],
['2026-11-09','c',0,'Muse Ember','The smallest Muse model, for high-volume agent work; 1M context, closed weights, size undisclosed; "first model trained using Muse Wonder Full".','https://research.meta.ai/blog/muse-ember','Meta'],
['2026-12-16','c',0,'Muse Video 2 and Image 2','Video clips up to 30 s with image, video or audio references, $0.08 per second; images at $0.01 each. Closed.','https://research.meta.ai/blog/muse-video2-and-image2','Meta'],
['2026-12-18','o',1,'Muse Glimmer 1.5','Same dense 30B architecture, Apache 2.0; image and video input, 1M context with a 4-bit KV cache (32 GB of RAM for 1M); INT4 and NVFP4 builds, DFlash-2 drafters, open muse-inference engine; 31 on Intelligence Index v5.1.','https://research.meta.ai/blog/muse-glimmer-1-5','Meta']
];
// Training tokens per parameter for each Llama generation (Fig. 2, the overtraining stage): [generation, year, tokens note, source, models]
// each model [name, parameters N (active per token for an MoE model), training tokens D, total stored parameters for an MoE model].
// Tokens: LLaMA paper (1.0T for 7B and 13B, 1.4T for 33B and 65B), Llama 2 paper (2T), Llama 3 paper (about 15T; 15.6T for the 405B), Llama 4 model card (about 40T Scout, 22T Maverick).
const OT=[
 ['Llama 1','2023','1.0T and 1.4T tokens','LLaMA paper',[['7B',7e9,1e12],['13B',13e9,1e12],['33B',33e9,1.4e12],['65B',65e9,1.4e12]]],
 ['Llama 2','2023','2T tokens','Llama 2 paper',[['7B',7e9,2e12],['13B',13e9,2e12],['70B',70e9,2e12]]],
 ['Llama 3 and 3.1','2024','about 15T tokens','Llama 3 paper',[['8B',8e9,15e12],['70B',70e9,15e12],['405B',405e9,15.6e12]]],
 ['Llama 4','2025','about 40T and 22T tokens','model card',[['Scout',17e9,40e12,109e9],['Maverick',17e9,22e12,400e9]]]
];
const CHIN=20; // compute-optimal tokens per parameter (Hoffmann et al.)
