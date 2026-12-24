from transformers import GPT2Config, GPT2LMHeadModel


def empty_gpt2(V):
    config = GPT2Config(
        vocab_size=V, n_positions=64, n_embd=256,  # our sizes
        n_layer=4, n_head=4,
        activation_function="gelu",      # ours; GPT-2 has "gelu_new"
        attn_implementation="eager",     # attention written out
        bos_token_id=0, eos_token_id=0)  # not used here
    return GPT2LMHeadModel(config).eval()          # dropout off
