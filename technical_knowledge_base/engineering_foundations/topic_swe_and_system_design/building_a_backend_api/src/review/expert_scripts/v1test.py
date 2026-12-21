import httpx,json,time
c=httpx.Client(base_url='http://127.0.0.1:18312',timeout=60)
def show(lbl,r): print(lbl, r.status_code, r.text[:220])
r=c.post('/v1/users',json={'name':'Khalid'}); show('user',r); tok=r.json()['token']; H={'Authorization':'Bearer '+tok}
show('conv',c.post('/v1/conversations',json={'title':'Trip to Lisbon'},headers=H))
show('read',c.get('/v1/conversations/1/messages',headers=H))
show('empty',c.post('/v1/users',json={'name':''}))
show('wrongtype',c.post('/v1/conversations/1/messages',json={'content':'hi','max_tokens':'lots'},headers=H))
show('notjson',c.post('/v1/users',content=b'{name: Khalid',headers={'content-type':'application/json'}))
show('notoken',c.get('/v1/conversations/1/messages'))
show('route',c.get('/v1/conversation',headers=H)); show('method',c.delete('/v1/conversations/1/messages',headers=H))
# stream 5 tokens
with c.stream('POST','/v1/conversations/1/messages',json={'content':'x','max_tokens':5},headers=H) as s:
    print('stream', repr(s.read().decode()[:400]))
for i in range(3): 
    with c.stream('POST','/v1/conversations/1/messages',json={'content':'m%d'%i,'max_tokens':1},headers=H) as s: s.read()
for lim in (2,0,-1):
    r=c.get('/v1/conversations/1/messages',params={'limit':lim},headers=H); print('limit',lim,'->',len(r.json()['messages']),'messages')
r=c.get('/v1/conversations/1/messages',headers={'Authorization':'Bearer \u0661.abc'}); show('arabic-digit token',r)
print('token_for(1) from page', tok)
