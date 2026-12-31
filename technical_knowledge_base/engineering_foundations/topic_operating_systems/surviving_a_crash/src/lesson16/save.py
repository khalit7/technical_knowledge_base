# the checkpoint: 1,000,000 bytes
new = b'new!' * 250_000

with open('ckpt', 'wb') as f:
    f.write(new)
print('saved', flush=True)
