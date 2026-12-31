import os
found = []
for name in ('ckpt', 'ckpt.tmp'):
    if os.path.exists(name):
        data = open(name, 'rb').read()
        kinds = sorted({data[i:i + 4].decode('latin1') for i in range(0, len(data), 4)})
        kinds = ['zeros' if k == '\0' * 4 else k for k in kinds]
        found.append(f'{name}: {len(data):,} bytes {" ".join(kinds)}'.strip())
print('FOUND', '; '.join(found) or 'nothing')
