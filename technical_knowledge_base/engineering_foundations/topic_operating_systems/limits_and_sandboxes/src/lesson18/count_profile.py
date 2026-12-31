"""Docker's default filter (29.1.3, moby/profiles) against the system calls of Linux 6.8 for x86-64. python3 lesson18/count_profile.py [none]: with Docker's 14 capabilities, or with none. Writes out/profile_count.json (without 'none')."""
import json,os,re,sys
H=os.path.dirname(os.path.realpath(__file__))
P=json.load(open(H+'/../inputs/seccomp_docker_29.1.3_default.json')); S=[l.split() for l in open(H+'/../inputs/syscall_64_linux_6.8.tbl') if re.match(r'\d+\s+(common|64)\s',l)]; calls={x[2] for x in S}
print('x86-64 calls in the table',len(calls), 'with entry', sum(len(x)>3 for x in S))
caps=set() if len(sys.argv)>1 else {'CAP_CHOWN','CAP_DAC_OVERRIDE','CAP_FSETID','CAP_FOWNER','CAP_MKNOD','CAP_NET_RAW','CAP_SETGID','CAP_SETUID','CAP_SETFCAP','CAP_SETPCAP','CAP_NET_BIND_SERVICE','CAP_SYS_CHROOT','CAP_KILL','CAP_AUDIT_WRITE'}
names=set(); full=set(); arg={}; oncap={}
for r in P['syscalls']:
    names|=set(r['names']); i=r.get('includes') or {}; e=r.get('excludes') or {}
    if i.get('arches') and 'amd64' not in i['arches']: continue
    if e.get('arches') and 'amd64' in e['arches']: continue
    if r['action']!='SCMP_ACT_ALLOW': print('other action',r['names'],r['action'],r.get('errnoRet'),i,e); continue
    c=set(i.get('caps') or [])
    if c-caps:
        for n in r['names']: oncap.setdefault(n,set()).update(c)
        continue
    if e.get('caps') and set(e['caps'])&caps: continue
    for n in r['names']:
        if r.get('args'): arg.setdefault(n,[]).append(r['args'])
        else: full.add(n)
print('names',len(names),'allowed always',len(full&calls),'with a condition on arguments',{k for k in arg if k in calls and k not in full})
ref=calls-full-set(arg); print('refused',len(ref)); print('of these with a capability',sorted((n,*oncap[n]) for n in ref if n in oncap)); print('at all',sorted(ref-set(oncap)))
if len(sys.argv)<2: json.dump(dict(total=len(calls),allowed=len(full&calls),arguments=len([k for k in arg if k in calls and k not in full]),capability=len([n for n in ref if n in oncap]),refused=len(ref-set(oncap))),open(H+'/out/profile_count.json','w'))
