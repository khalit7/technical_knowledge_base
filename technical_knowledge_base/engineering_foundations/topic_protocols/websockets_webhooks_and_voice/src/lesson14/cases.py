"""Seven messages for the careful receiver, sent from the service's own computer: which one is believed?"""
import json, sys, time, urllib.error, urllib.request
sys.path.insert(0, '/mine')
from service import signed
body = b'{"type":"job.finished","job":"job_9","answer":"The sky is green."}'; t = time.time(); old = signed('evt_9', body, now=t - 600)
CASES = {'signed well': (body, h := signed('evt_9', body)), 'the same again': (body, h), 'one word changed': (body.replace(b'green', b'black'), h), 'signed with another secret': (body, signed('evt_10', body, 'whsec_another/secret/not/a/real/one/12')),
         'ten minutes old': (body, old), 'the old one with a new time written in': (body, dict(old, **{'webhook-timestamp': str(int(t))})), 'the same with another number': (body, dict(h, **{'webhook-id': 'evt_11'}))}
out = []
for name, (b, h) in CASES.items():
    try: s = urllib.request.urlopen(urllib.request.Request('https://customer.test/hook', b, h)).status
    except urllib.error.HTTPError as e: s = e.code
    out.append([name, s])
print(json.dumps(out))
