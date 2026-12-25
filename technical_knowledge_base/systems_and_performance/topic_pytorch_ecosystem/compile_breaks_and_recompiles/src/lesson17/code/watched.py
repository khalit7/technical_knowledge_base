from model import Block

def forward(self, x):
    x = x + self.fade * self.attn(self.ln1(x))  # a number that changes
    if x.isnan().any():                         # an alarm
        print("a number is broken")
    return x + self.mlp(self.ln2(x))

Block.forward = forward        # for every block of the GPT
Block.fade = 1.0
