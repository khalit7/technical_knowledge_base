import torch
torch.save({'weights': torch.ones(250_000)}, 'a.pt'); d = bytearray(open('a.pt', 'rb').read()); print(len(d), 'bytes')
d[500_000] ^= 1; open('b.pt', 'wb').write(d)
try: print('one bit changed in the middle: loads,', (torch.load('b.pt')['weights'] != 1).sum().item(), 'number differs')
except Exception as e: print('one bit changed in the middle:', str(e)[:90])
import subprocess
r = subprocess.run(['python3', '-m', 'zipfile', '-t', 'b.pt'], capture_output=True, text=True); print('python3 -m zipfile -t:', (r.stdout + r.stderr).strip().split('\n')[0])
