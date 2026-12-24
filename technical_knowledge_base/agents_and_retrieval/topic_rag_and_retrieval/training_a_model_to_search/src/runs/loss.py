"""The printed code of section 3. Run: python3 loss.py (any PyTorch); its output is loss_out.txt."""
# --- shown on the page
import torch

def grpo_loss(log_chance, by_model, reward):
    # log_chance: one row per try at the same question,
    #             the log of each token's chance
    # by_model:   1 where the model wrote the token, else 0
    # reward:     one number per try
    advantage = (reward - reward.mean()) / (reward.std() + 1e-4)
    kept = log_chance * by_model            # this is the mask
    return -(advantage[:, None] * kept).sum() / by_model.sum()

# two tries of five tokens; the third and fourth came
# from the search
log_chance = torch.tensor([[-0.2, -0.5, -2.1, -1.8, -0.4],
                           [-0.3, -0.4, -2.1, -1.8, -0.9]],
                          requires_grad=True)
by_model = torch.tensor([[1, 1, 0, 0, 1],
                         [1, 1, 0, 0, 1]])
reward = torch.tensor([1.1, 0.1])

grpo_loss(log_chance, by_model, reward).backward()
print(log_chance.grad)
# --- end of what is shown
