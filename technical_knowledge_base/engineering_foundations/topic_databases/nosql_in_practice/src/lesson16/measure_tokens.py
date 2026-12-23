"""How Cassandra would spread the sample over four machines: the token of every chat (its own hash, from the driver), cut into four equal ranges. Two seconds, no server."""
from common16 import *
import collections, struct
from cassandra.murmur3 import murmur3
D = json.load(open(H + '/l16.json')); tok = lambda c: murmur3(struct.pack('>i', c))
assert [[c, tok(c)] for c, _ in D['cass']['hand']['token of each chat']] == D['cass']['hand']['token of each chat']
quarter = lambda c: (tok(c) + 2**63) // 2**62 + 1
chats, msgs = collections.Counter(), collections.Counter()
for m in sample(): msgs[quarter(m[1])] += 1; chats[quarter(m[1])] += 0
seen = {m[1] for m in sample()}; chats = collections.Counter(map(quarter, seen))
save('tokens', {'small chats': {c: quarter(c) for c in (1, 2, 3, 4)}, 'long chat': quarter(CHAT), 'chats': sorted(chats.items()), 'messages': sorted(msgs.items())})
