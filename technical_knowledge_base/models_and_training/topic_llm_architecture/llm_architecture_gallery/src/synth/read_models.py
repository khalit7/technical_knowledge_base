"""Six released models read from their config.json: parameters, active parameters, KV cache per token (synthesis page, 2026-12-23).

Counts by hand from the config (formulas below, one per part, the way the course's lessons count them), then, when
transformers is importable, builds each model on the meta device (no memory, no weights) and counts its parameters
again, so every figure is computed twice. Configs: ../inputs/configs/ (re-fetched 2026-12-23 by recheck/refetch.py:
unchanged). Output: ../out/models6.json.
Run: ~/kb_data/llm_training/venv/bin/python3 synth/read_models.py   (CPU, a few seconds; plain python3 skips the meta check)
"""
import json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(HERE, 'inputs', 'configs')
MODELS = [  # name, file, released (the gallery's date), the report's own parameter line, where it is from
    ('Llama 3.1 8B', 'unsloth__Meta-Llama-3.1-8B', '2024-07-23', '8B', 'Meta, Llama 3 Herd of Models (arXiv 2407.21783)'),
    ('Gemma 3 27B', 'unsloth__gemma-3-27b-it', '2025-03-12', '27B (text 27.0B + vision 0.4B)', 'Gemma 3 technical report (arXiv 2503.19786), Table 1'),
    ('Qwen3 235B-A22B', 'Qwen__Qwen3-235B-A22B', '2025-04-29', '235B total, 22B active', 'Qwen3 model card and technical report (arXiv 2505.09388)'),
    ('DeepSeek-V3', 'deepseek-ai__DeepSeek-V3', '2024-12-26', '671B total, 37B active (plus 14B in the MTP module)', 'DeepSeek-V3 technical report (arXiv 2412.19437)'),
    ('gpt-oss-120b', 'openai__gpt-oss-120b', '2025-08-05', '116.83B total, 5.13B active', 'gpt-oss model card (arXiv 2508.10925), Table 1'),
    ('Qwen3-Next 80B-A3B', 'Qwen__Qwen3-Next-80B-A3B-Instruct', '2025-09-10', '80B total, 3B active', 'Qwen3-Next model card'),
]
KI = 1024


def text(j):
    return j.get('text_config') or j


def count(name, t):
    """Hand count. Returns dict of parts (total) and the active count, plus cache facts."""
    D, L, V = t['hidden_size'], t['num_hidden_layers'], t['vocab_size']
    tied = t.get('tie_word_embeddings', name.startswith('Gemma'))
    P = {'embedding': V * D, 'output layer': 0 if tied else V * D}
    att = ffn_tot = ffn_act = norms = mixer_lin = 0
    lt = t.get('layer_types')
    if name.startswith('Gemma 3'):
        n = t['sliding_window_pattern']
        lt = ['full_attention' if (i + 1) % n == 0 else 'sliding_attention' for i in range(L)]
    if name.startswith('Qwen3-Next'):
        k = t['full_attention_interval']
        lt = ['full_attention' if (i + 1) % k == 0 else 'linear_attention' for i in range(L)]
    lt = lt or ['full_attention'] * L
    H, Hk = t['num_attention_heads'], t['num_key_value_heads']
    hd = t.get('head_dim') or D // H
    kv_layer_bytes = []  # bytes one token adds in each layer (bf16), None for a fixed-state layer
    for i in range(L):
        kind = lt[i]
        if name == 'DeepSeek-V3':
            ql, kl, nope, rope, vd = t['q_lora_rank'], t['kv_lora_rank'], t['qk_nope_head_dim'], t['qk_rope_head_dim'], t['v_head_dim']
            a = D * ql + ql + ql * H * (nope + rope)            # q down, its norm, q up
            a += D * (kl + rope) + kl + kl * H * (nope + vd)     # kv down (latent + shared rope key), its norm, kv up
            a += H * vd * D                                      # output
            att += a
            kv_layer_bytes.append((kl + rope) * 2)
        elif kind == 'linear_attention':                         # Qwen3-Next's Gated DeltaNet
            nk, nv, dk, dv, ck = t['linear_num_key_heads'], t['linear_num_value_heads'], t['linear_key_head_dim'], t['linear_value_head_dim'], t['linear_conv_kernel_dim']
            kd, vd = nk * dk, nv * dv
            a = D * (2 * kd + 2 * vd) + D * 2 * nv + (2 * kd + vd) * ck + 2 * nv + dv + vd * D
            mixer_lin += a
            kv_layer_bytes.append(None)
        else:
            gate = 2 if name.startswith('Qwen3-Next') else 1     # Qwen3-Next's gated attention: q_proj also makes the output gate
            a = D * H * hd * gate + 2 * D * Hk * hd + H * hd * D
            if t.get('attention_bias'):
                a += H * hd + 2 * Hk * hd + D
            if name == 'gpt-oss-120b':
                a += H                                           # one learned sink logit per head
            if name.startswith(('Gemma 3', 'Qwen3')):
                a += 2 * hd                                      # QK-norm: one RMSNorm gain on q, one on k
            att += a
            kv_layer_bytes.append(2 * Hk * hd * 2)
        # feed-forward
        if name == 'DeepSeek-V3':
            if i < t['first_k_dense_replace']:
                f = 3 * D * t['intermediate_size']; ffn_tot += f; ffn_act += f
            else:
                E, k, Fe, S = t['n_routed_experts'], t['num_experts_per_tok'], t['moe_intermediate_size'], t['n_shared_experts']
                # experts, shared expert, router; the router's balancing bias (e_score_correction_bias, lesson 8's bias
                # balancing) is nudged by a rule, not learned by gradient, and transformers keeps it as a buffer: not counted
                ffn_tot += E * 3 * D * Fe + S * 3 * D * Fe + D * E
                ffn_act += k * 3 * D * Fe + S * 3 * D * Fe + D * E
        elif name == 'gpt-oss-120b':
            E, k, F = t['num_local_experts'], t['num_experts_per_tok'], t['intermediate_size']
            per = D * 2 * F + 2 * F + F * D + D                  # gate_up (with bias), down (with bias)
            ffn_tot += E * per + D * E + E; ffn_act += k * per + D * E + E
        elif name.startswith('Qwen3 235B'):
            E, k, Fe = t['num_experts'], t['num_experts_per_tok'], t['moe_intermediate_size']
            ffn_tot += E * 3 * D * Fe + D * E; ffn_act += k * 3 * D * Fe + D * E
        elif name.startswith('Qwen3-Next'):
            E, k, Fe, Fs = t['num_experts'], t['num_experts_per_tok'], t['moe_intermediate_size'], t['shared_expert_intermediate_size']
            ffn_tot += E * 3 * D * Fe + 3 * D * Fs + D + D * E; ffn_act += k * 3 * D * Fe + 3 * D * Fs + D + D * E
        else:
            f = 3 * D * t['intermediate_size']; ffn_tot += f; ffn_act += f
        norms += (4 if name.startswith('Gemma 3') else 2) * D   # Gemma 3: a norm before and after each sublayer
    norms += D  # final norm
    P.update({'attention': att, 'fixed-size layers': mixer_lin, 'feed-forward (all experts)': ffn_tot, 'norms': norms})
    total = sum(P.values())
    active = total - ffn_tot + ffn_act
    # active without the embedding table: a lookup, not arithmetic (gpt-oss's card counts this way: 5.13B). The output layer
    # is arithmetic and stays counted; with tied embeddings (Gemma 3) it is the same matrix, so the table is not subtracted
    # (fixed 2026-12-23: the first version subtracted it and dropped Gemma's 1.41B output layer)
    active_noemb = active - (0 if tied else P['embedding'])
    win = t.get('sliding_window')
    out = dict(total=total, active=active, active_noemb=active_noemb, parts=P, ffn_active=ffn_act,
               layers=L, width=D, vocab=V, heads=H, kv_heads=Hk, head_dim=hd, tied=tied,
               layer_kinds={k: lt.count(k) for k in sorted(set(lt))}, window=win if any('sliding' in x for x in lt) else None,
               kv_per_token=sum(b for b in kv_layer_bytes if b))
    out['kv_per_token_KiB'] = round(out['kv_per_token'] / KI, 2)
    # what one request of T tokens holds, windows credited (a windowed layer keeps at most `win` tokens)
    def held(T):
        s = 0
        for b, kind in zip(kv_layer_bytes, lt):
            if b is None:
                continue
            s += b * (min(T, win) if 'sliding' in kind else T)
        return s
    out['held_131072_GiB'] = round(held(131072) / 2**30, 3)
    out['held_8192_GiB'] = round(held(8192) / 2**30, 3)
    if name.startswith('Qwen3-Next'):
        nv, dk, dv = t['linear_num_value_heads'], t['linear_key_head_dim'], t['linear_value_head_dim']
        n_lin = lt.count('linear_attention')
        out['state_fp32_MiB'] = round(n_lin * nv * dk * dv * 4 / 2**20, 2)   # matrix state per sequence, fp32 (conv state left out)
    return out


def meta_count(name, j):
    """transformers' own count, model built on the meta device (language model only: the vision tower and the MTP module are not built)."""
    import torch, transformers
    from transformers import AutoConfig, AutoModelForCausalLM
    t = dict(text(j))
    if name.startswith('Gemma 3'):
        t['model_type'] = 'gemma3_text'
    for k in ('quantization_config', 'auto_map'):
        t.pop(k, None)
    cfg = AutoConfig.for_model(t.pop('model_type'), **{k: v for k, v in t.items() if k not in ('transformers_version', 'architectures')})
    with torch.device('meta'):
        m = AutoModelForCausalLM.from_config(cfg)
    n = sum(p.numel() for p in m.parameters())
    return n, transformers.__version__


res = []
for name, stem, date, rep, src in MODELS:
    j = json.load(open(os.path.join(CFG, stem + '.json')))
    t = text(j)
    r = dict(name=name, file=stem + '.json', released=date, report=rep, report_source=src, **count(name, t))
    try:
        r['meta_total'], r['transformers'] = meta_count(name, j)
        r['meta_agrees'] = r['meta_total'] == r['total']
    except Exception as e:  # no transformers here, or a config its class refuses
        r['meta_error'] = repr(e)[:200]
    res.append(r)
    print('%-20s total %15s (%.2fB)  active %14s (%.2fB) no-emb %.2fB  KV %8.2f KiB  held@131072 %.2f GiB  meta %s' % (
        name, f"{r['total']:,}", r['total'] / 1e9, f"{r['active']:,}", r['active'] / 1e9, r['active_noemb'] / 1e9, r['kv_per_token_KiB'], r['held_131072_GiB'],
        r.get('meta_total', r.get('meta_error'))))
json.dump(res, open(os.path.join(HERE, 'out', 'models6.json'), 'w'), indent=1)
