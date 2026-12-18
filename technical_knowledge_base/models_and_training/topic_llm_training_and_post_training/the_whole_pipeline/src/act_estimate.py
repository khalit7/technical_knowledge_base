"""Section 5's worked memory estimate for one 24 GiB GPU and a 7B model (an estimate, no run).

Shape assumed: Llama-2-7B-like, 32 layers, width 4,096, gated MLP 11,008 wide, vocabulary 32,000;
one window of 2,048 tokens (batch 1), bf16 activations, FlashAttention (no score term).
Activations: c x B x T x d bytes per layer. c = 34 is Korthikanti et al. (2022)'s count for a GPT
block with dropout (a lower bound here: a gated MLP stores more); a Llama-shaped count is about 37.5;
lesson 3 measured about 40 on the course's models; c = 50 is a stress case. Results in GiB (2^30 bytes),
the unit a "24 GB" card's memory is sold in. Weights counted as 7 billion.
"""
L, d, ff, V, T, B, N = 32, 4096, 11008, 32000, 2048, 1, 7e9
GiB = 2 ** 30
r = 16
adapter = L * (4 * r * (d + d) + 3 * r * (d + ff))        # rank 16 on every matrix
adapter_states = adapter * 16
base_bf16 = 2 * N
emb_head = 2 * V * d
qlora_base = (N - emb_head) * 4.127 / 8 + emb_head * 2      # NF4 + double quantization: 4 + 8/64 + 32/16384 bits
logits = B * T * V * 4
full_states = 16 * N

def act(c):  return c * B * T * d * L
def ckpt(c): return 2 * B * T * d * L + c * B * T * d     # block inputs kept + one block recomputed

def rows(c):
    return {
        "full": (full_states + act(c) + logits) / GiB,
        "lora": (base_bf16 + adapter_states + act(c) + logits) / GiB,
        "lora_ckpt": (base_bf16 + adapter_states + ckpt(c) + logits) / GiB,
        "qlora": (qlora_base + adapter_states + act(c) + logits) / GiB,
        "act": act(c) / GiB, "ckpt": ckpt(c) / GiB,
    }

if __name__ == "__main__":
    print(f"adapter {adapter/1e6:.2f}M, states {adapter_states/GiB:.3f} GiB; base bf16 {base_bf16/GiB:.3f} GiB;"
          f" QLoRA base {qlora_base/GiB:.3f} GiB ({qlora_base/1e9:.3f} GB); logits {logits/GiB:.3f} GiB;"
          f" full states {full_states/GiB:.2f} GiB; ckpt inputs {2*B*T*d*L/GiB:.3f} GiB")
    for c in (34, 37.5, 40, 50):
        print(c, {k: round(v, 2) for k, v in rows(c).items()})
