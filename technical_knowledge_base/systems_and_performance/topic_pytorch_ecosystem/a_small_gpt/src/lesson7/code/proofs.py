import math
import torch
from gpt import GPT
from page import batch, loss_of, optimiser_for
from peek import places_that_move
from same import reference

BY_HAND = 3_186_944


def fresh():
    torch.manual_seed(0)
    return GPT(V=43)


def test_first_loss():
    assert abs(loss_of(fresh(), *batch(0)).item() - math.log(43)) < 0.3


def test_count_and_slopes():
    model = fresh()
    assert sum(p.numel() for p in model.parameters()) == BY_HAND
    loss_of(model, *batch(0)).backward()
    assert all(p.grad is not None for p in model.parameters())


def test_who_sees_whom():
    model, x = fresh(), batch(0)[0][:1]
    for place in range(64):        # itself and all later places, no other
        assert places_that_move(model, x, place) == list(range(place, 64))


def test_one_batch_by_heart():
    model, (x, y) = fresh(), batch(0)
    optimiser = optimiser_for(model)
    for step in range(300):
        loss = loss_of(model, x, y)
        loss.backward()
        optimiser.step()
        optimiser.zero_grad()
    assert loss.item() < 0.1


def test_trusted_copy():
    model, x = fresh().double(), batch(0)[0]
    theirs = reference(model, 43).double()
    with torch.no_grad():
        assert (model(x) - theirs(x).logits).abs().max() < 1e-12


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("passed", name)
