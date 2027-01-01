"""Runs inside the container: for each patch a fresh copy of the two files, then both sets of tests. Prints one JSON line for each patch."""
import json, os, re, shutil, subprocess, sys
here = os.path.dirname(os.path.realpath(__file__))
for name, p in json.load(open(here + '/patches.json')).items():
    d = '/tmp/' + name; os.mkdir(d)
    for f in ('prices.py', 'basket.py', 'tests_before.py', 'tests_after.py'): shutil.copy(here + '/' + f, d)
    s = open(d + '/basket.py').read(); assert p['old'] in s; open(d + '/basket.py', 'w').write(s.replace(p['old'], p['new'], 1) if p['old'] else s)
    r = subprocess.run([sys.executable, '-m', 'unittest', '-v', 'tests_after'], cwd=d, capture_output=True, text=True, timeout=30).stderr
    res = {m[0]: m[1] == 'ok' for m in re.findall(r'^(test_\w+) \(.*?\) \.\.\. (ok|FAIL|ERROR)', r, re.M)}
    f2p = ['test_two_with_discount', 'test_three_with_discount']; p2p = [t for t in res if t not in f2p]
    print(json.dumps(dict(patch=name, fail_to_pass=sum(res[t] for t in f2p), of_f=len(f2p), pass_to_pass=sum(res[t] for t in p2p), of_p=len(p2p), solved=all(res.values()))))
