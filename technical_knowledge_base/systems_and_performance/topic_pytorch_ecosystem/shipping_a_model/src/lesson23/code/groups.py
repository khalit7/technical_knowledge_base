import torch

row = torch.tensor([.06, -.15, .084, .034, -1.5, .46, .94, -.22])


def four_bits(numbers):                       # whole numbers from -8 to 7
    scale = numbers.abs().max() / 7.5
    stored = (numbers / scale).round().clamp(-8, 7)
    print(f"scale {scale:.2f}", stored.int().tolist())
    return stored * scale


one = four_bits(row)
two = torch.cat([four_bits(row[:4]), four_bits(row[4:])])
for back in (one, two):
    print([round(v, 2) for v in back.tolist()])
