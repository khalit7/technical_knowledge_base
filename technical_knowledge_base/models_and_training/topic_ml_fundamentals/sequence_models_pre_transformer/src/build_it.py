# The code printed in the section "Build it". Its real output is out/blocks.json (written by: compute.py blocks); check_numbers.py compares both with the page.
# --- 1
import numpy as np
import torch
from torch import nn

numbers = {"urgent": 1.0, "question": -1.0}          # every other word is 0
w = 2.0                                              # weight of the old state, the same at every word

def read(text):
    state, states = 0.0, []
    for word in text.split():
        state = np.tanh(w * state + numbers.get(word, 0.0))
        states.append(state)
    return np.array(states)

rnn = nn.RNN(input_size=1, hidden_size=1, batch_first=True, dtype=torch.float64)
with torch.no_grad():                                # our weights: word 1, state 2, bases 0
    for weight, value in zip(rnn.parameters(), (1.0, w, 0.0, 0.0)):
        weight.fill_(value)

for text in ("it is urgent , not a question", "it is a question , not urgent"):
    x = torch.tensor([[[numbers.get(word, 0.0)] for word in text.split()]], dtype=torch.float64)
    theirs = rnn(x)[0][0, :, 0].detach().numpy()
    print(read(text).round(3), "same as nn.RNN:", np.allclose(read(text), theirs))
# --- 2
from words import make_messages, vocabulary, encode   # the course's simulated messages

train, new = make_messages(4000, seed=0), make_messages(2000, seed=1000)
vocab = vocabulary()
words, words_new = (torch.tensor(encode([m["text"] for m in part], vocab)) for part in (train, new))
urgent, urgent_new = (torch.tensor([m["urgent"] for m in part]).float() for part in (train, new))

class Reader(nn.Module):
    def __init__(self):
        super().__init__()
        self.lists = nn.Embedding(len(vocab), 16, padding_idx=0)      # one list of 16 numbers per word
        self.lstm = nn.LSTM(16, 32, batch_first=True)                 # a state of 32 numbers
        self.score = nn.Linear(32, 1)
        with torch.no_grad():                                         # keep gate: sigmoid(1) = 0.73
            self.lstm.bias_ih_l0[32:64] = 0.0
            self.lstm.bias_hh_l0[32:64] = 1.0

    def forward(self, words):
        states, _ = self.lstm(self.lists(words))                      # the state after every word
        last = (words > 0).sum(1) - 1                                 # place of the last real word
        return self.score(states[torch.arange(len(words)), last])[:, 0]

torch.manual_seed(0)
model = Reader()
optimiser = torch.optim.Adam(model.parameters(), lr=0.005)
for step in range(12):                                                # twelve passes
    for rows in torch.randperm(len(words)).split(64):
        optimiser.zero_grad()
        nn.functional.binary_cross_entropy_with_logits(model(words[rows]), urgent[rows]).backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)             # slopes never longer than 1
        optimiser.step()
with torch.no_grad():
    print("right on new messages:", ((model(words_new) > 0) == (urgent_new > 0)).float().mean().item())
    twins = ["it is urgent , not a question", "it is a question , not urgent"]
    scores = model(torch.tensor(encode(twins, vocab)))
    print("the two of the puzzle:", torch.sigmoid(scores).round(decimals=3).tolist())
# --- 3
def look_back(question, states):                     # states: one row per word
    scores = states @ question                       # 1. how well does each state answer the question?
    shares = torch.softmax(scores, dim=0)            # 2. scores to shares that add up to 1
    return shares, shares @ states                   # 3. average, weighted by the shares

states = torch.tensor([[1., 0.], [-1., 1.], [0., 1.]])     # urgent, the, shop
shares, read_out = look_back(torch.tensor([2., 1.]), states)
print("shares:  ", shares.numpy().round(3))
print("read out:", read_out.numpy().round(3))
