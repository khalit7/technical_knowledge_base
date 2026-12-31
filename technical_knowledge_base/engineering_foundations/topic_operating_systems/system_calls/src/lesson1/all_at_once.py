data = b'x' * 100_000
with open('all.bin', 'wb', buffering=0) as f:
    f.write(data)
