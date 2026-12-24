import io
import torch

def saved_bytes(t):
    file = io.BytesIO()      # a file in memory, not on the disk
    torch.save(t, file)
    return file.getbuffer().nbytes

a = torch.arange(1_000_000.).reshape(1000, 1000)
row = a[0]                           # 1,000 numbers
del a                                # we no longer need the rest
print(row.nbytes, row.untyped_storage().nbytes())
print(saved_bytes(row))
print(saved_bytes(row.clone()))
