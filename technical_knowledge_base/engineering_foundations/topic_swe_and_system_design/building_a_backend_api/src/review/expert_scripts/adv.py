import re,sys,html
s=open(sys.argv[1]).read()
i=s.find('id="t-adv"'); j=s.find('id="t-more"',i)
t=s[i:j if j>0 else None]
t=re.sub(r'<script.*?</script>','',t,flags=re.S); t=re.sub(r'<style.*?</style>','',t,flags=re.S)
t=re.sub(r'<svg.*?</svg>','',t,flags=re.S)
t=re.sub(r'<(br|/p|/li|/tr|/h\d|/pre|/div|/summary)[^>]*>','\n',t)
t=re.sub(r'<[^>]+>',' ',t); t=html.unescape(t); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
open('adv.txt','w').write(t); print(len(t))
