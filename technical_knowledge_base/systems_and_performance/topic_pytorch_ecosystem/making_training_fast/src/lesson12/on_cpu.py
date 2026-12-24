"""What parts.py says without a card: three runs with 4 threads into cpu.json. PYTHONPATH as for on_card.py; CUDA_VISIBLE_DEVICES is emptied here."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); env = {**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '4'}
out = [subprocess.run([sys.executable, '-B', 'parts.py'], cwd=H + '/code', env=env, capture_output=True, text=True, check=True).stdout.rstrip('\n') for _ in range(3)]
json.dump({'threads': 4, 'parts': out}, open(H + '/cpu.json', 'w'), indent=1); print('\n--\n'.join(out))
