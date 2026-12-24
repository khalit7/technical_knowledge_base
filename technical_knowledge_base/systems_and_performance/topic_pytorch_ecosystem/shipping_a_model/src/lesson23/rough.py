"""The rough times: code/speed.py and pieces.py, each run once; writes rough.json with how busy the machine was. usage: python -B rough.py <folder of the packages>"""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); load = os.getloadavg()[0]; env = {**os.environ, 'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '4', 'PYTHONPATH': f'{H}/code:{H}/../../../a_small_gpt/src/lesson7/code'}
def run(f, *a, **kw): r = subprocess.run([sys.executable, '-B', f'{H}/{f}', *a], capture_output=True, text=True, cwd=sys.argv[1], env={**env, **kw}); assert r.returncode == 0, r.stderr; return r.stdout.rstrip('\n')
R = {'speed': run('code/speed.py'), 'pieces': json.loads(run('pieces.py', 'layer'))}
for k in range(3):   # the check off and on, in turns
    for c in '01': R.setdefault('one call, check ' + ('off', 'on')[int(c)], []).append(json.loads(run('pieces.py', 'calls', AOTI_RUNTIME_CHECK_INPUTS=c)))
R.update({'load before': round(load, 1), 'processor': next(l.split(': ')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name'))}); json.dump(R, open(H + '/rough.json', 'w'), indent=1); print(json.dumps(R, indent=1))
