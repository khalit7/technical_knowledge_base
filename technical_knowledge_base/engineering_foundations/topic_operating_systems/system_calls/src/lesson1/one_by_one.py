data = b'x' * 100_000
with open('one.bin', 'wb', buffering=0) as f:
    for i in range(100_000):
        f.write(data[i:i+1])
