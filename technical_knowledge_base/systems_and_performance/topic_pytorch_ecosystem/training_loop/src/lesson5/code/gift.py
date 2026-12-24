import torch


class Gift:
    def __reduce__(self):                      # "to rebuild me, call this"
        return print, ("This line ran while the file was being read.",)


torch.save({"model": torch.zeros(2), "extra": Gift()}, "gift.pt")
torch.load("gift.pt", weights_only=False)      # only because we wrote the file
torch.load("gift.pt")
