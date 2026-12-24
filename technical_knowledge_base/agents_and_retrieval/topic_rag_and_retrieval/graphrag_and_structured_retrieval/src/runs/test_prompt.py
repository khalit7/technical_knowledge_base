"""The prompt on 14 texts, to read (before the full run)."""
import graph as G
for name,ids in (('scifact',['36474','409280','70490','7912','27123743','37480103','25973484','13900610']),('hotpot',['Kansas Song','David Beckham Academy','Clinton, Minnesota','Esma Sultan','Ed Wood','Bennett Hill Farm','New Scotland, New York','Marcella (TV series)','Blue Origin','Italo Balbo'])):
    D=G.texts(name); ids=[i for i in ids if i in D]; r=G.many([(i,G.PROMPT.format(n=G.LIMIT[name],text=D[i])) for i in ids],400)
    for i in ids: print('##',i,'\n'+r[i]['text'],r[i]['finish'],len(G.parse(r[i]['text'])),'\n',flush=True)
