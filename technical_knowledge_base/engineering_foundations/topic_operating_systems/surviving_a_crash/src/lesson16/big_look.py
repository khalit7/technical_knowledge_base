data = open('ckpt', 'rb').read(); runs = []
for i in range(0, len(data), 4096):
    k = data[i:i + 4]; k = 'zeros' if k == b'\0' * 4 else k.decode('latin1')
    if runs and runs[-1][0] == k: runs[-1][1] += 1
    else: runs.append([k, 1])
print('FOUND', f'{len(data):,} bytes, in pages:', ', '.join(f'{n:,} {k}' for k, n in runs))
