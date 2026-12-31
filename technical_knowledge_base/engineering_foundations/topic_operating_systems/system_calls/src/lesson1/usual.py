data = b'x' * 100_000
with open('usual.bin', 'wb') as f:
    for i in range(100_000):
        f.write(data[i:i+1])
