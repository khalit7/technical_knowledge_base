"""The same question for every attention kernel that PyTorch can choose, in two number types, and with q, k, v cut out of one tensor as in the GPT. Also the time of the copy."""
import os, sys, torch, torch.nn.functional as F, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)) + '/../../../src/world'); from kit import card_ms
from torch.nn.attention import sdpa_kernel, SDPBackend as S
torch.manual_seed(0); B, T, C, H = 8, 64, 256, 4
for dt in (torch.float32, torch.bfloat16):
    q, k, v = (z.view(B, T, H, C // H).transpose(1, 2) for z in torch.randn(B, T, 3 * C, device='cuda', dtype=dt).split(C, 2))
    for b in (None, S.FLASH_ATTENTION, S.EFFICIENT_ATTENTION, S.MATH):
        try:
            with sdpa_kernel(b or [S.FLASH_ATTENTION, S.EFFICIENT_ATTENTION, S.MATH]): y = F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2)
        except RuntimeError as e: print(f'{str(dt)[6:]} | {b.name} | refused'); continue
        print(f"{str(dt)[6:]} | {b.name if b else 'PyTorch chooses'} | steps {tuple(y.stride())} | .contiguous() copies: {'no' if y.contiguous().data_ptr() == y.data_ptr() else 'yes, %.1f us' % (card_ms(lambda: y.contiguous()) * 1e3)}")
