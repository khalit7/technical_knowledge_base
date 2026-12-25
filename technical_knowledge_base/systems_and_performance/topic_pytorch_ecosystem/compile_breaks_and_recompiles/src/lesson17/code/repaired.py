from model import Block

def forward(self, x):
    x = x + self.fade * self.attn(self.ln1(x))  # fade is a tensor now
    return x + self.mlp(self.ln2(x))

Block.forward = forward
