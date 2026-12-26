#!/bin/sh
# Two public test servers, made for trying such errors (badssl.com), asked from this computer; then the missing certificates, each fetched from the address that the one below it names, until an issuer is on this system's list.
# Writes out/real.json (public data only). Not part of run.sh, which has no network.   sh lesson7/real.sh
cd "$(dirname "$0")" && python3 -B - <<'PY'
import datetime, json, re, subprocess
sh = lambda c: subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()
out = {'read': datetime.date.today().isoformat(), 'openssl': sh('openssl version').split(' (')[0]}
for name in ('incomplete-chain', 'untrusted-root'):
    h = name + '.badssl.com'; s = subprocess.run(['openssl', 's_client', '-connect', h + ':443', '-servername', h], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30).stdout
    out[name] = dict(chain=[l for l in s.split('\n') if re.match(r' \d s:|   i:', l)], verify=re.search(r'Verify return code: .*', s)[0])
    x = subprocess.run('openssl x509 -noout -ext authorityInfoAccess', shell=True, input=s, capture_output=True, text=True); m = re.search(r'CA Issuers - URI:(\S+)', x.stdout); out[name]['issuer lies at'] = m and m[1]; out[name]['says'] = x.stdout.strip()
h = 'incomplete-chain.badssl.com'; out['curl says'] = subprocess.run(['curl', '-sS', f'https://{h}/'], capture_output=True, text=True).stderr.split('\n')[0]
look = lambda n: f'openssl storeutl -noout -text -certs /etc/ssl/certs/ca-certificates.crt | grep "Subject:.*= *{n}$"'      # the page's command for this system's list; no output means: not on it
out['looked up'] = {n: dict(cmd=look(n), out=sh(look(n))) for n in ('YR2', 'Root YR', 'ISRG Root X1')}; names = [n for n, v in out['looked up'].items() if v['out']]
out['leaf.pem'] = sh(f'openssl s_client -connect {h}:443 -servername {h} </dev/null 2>/dev/null | openssl x509'); out['middle.pem'] = ''      # for the proof, which measure.py names makes with certifi's list
u, up = out['incomplete-chain']['issuer lies at'], []
while u and len(up) < 4:
    c = f"curl -sS {u} | openssl x509 -inform DER -noout -subject -issuer -ext authorityInfoAccess"; o = sh(c); n = {k: re.search(k + r'=.*CN = (.*)', o)[1] for k in ('subject', 'issuer')}; m = re.search(r'CA Issuers - URI:(\S+)', o)
    out['middle.pem'] += sh(f'curl -sS {u} | openssl x509 -inform DER') + '\n'; up.append(dict(cmd=c, out=o, **n, issuer_on_list=n['issuer'] in names)); u = m and m[1]
    if up[-1]['issuer_on_list'] or n['subject'] == n['issuer']: break
out['upwards'] = up; out['YR2 on the list'] = up[0]['subject'] in names
json.dump(out, open('out/real.json', 'w'), indent=1); print(json.dumps(out, indent=1))
PY
