"""Every number that the lesson's text states in words, against the runs in out/. python3 lesson13/check_numbers.py (after build.sh; fill.py has asserts of its own for the outputs)."""
import html, json, os, re, statistics
H = os.path.dirname(os.path.realpath(__file__)); D = {n[:-5]: json.load(open(f'{H}/out/{n}')) for n in os.listdir(H + '/out') if n.endswith('.json')}
t = open(H + '/../../index.html').read(); t = t[t.index('<div class="tab" id="t-read"'):t.index('<div class="tab" id="t-adv"')]; t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t)))
bad = 0
def says(*phrases, true=True):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not true: bad += 1; print('NOT TRUE', phrases)
words = lambda o: [int(l.split()[0]) for l in o['out'].split('\n') if '"text"' in l]; close = lambda a, b, d=2: abs(a - b) <= d
P, B, S, E, L, Q, R, T, X, N = (D[k] for k in 'puzzle bytes split ends hold quiet resume stop box newer'.split())
says('first word is there after 440 ms: 80 for the name, 80 for the connection, 40 for the way there, 200 until the model has its first word, 40 for the way back', true=80 + 80 + 40 + 200 + 40 == 440 and close(words(P['before'][0])[0], 440))
says('All five words come at 640 ms', true=set(words(P['after'][0])) == {640})
says('The status is 200 both times', true=all(P[k]['out'].startswith('HTTP/1.1 200') for k in ('before head', 'after head')))
part = B['runs'][0][1][2]; c = part.split('\r\n', 1)[1][:-2]; ln = [len(l) + 1 for l in c.split('\n')[:-1]]
says('12 + 13 + 22 + 1 = 48', '2 + 2 + 48 + 2 = 54', true=ln == [12, 13, 22, 1] and len(c) == 48 == int('30', 16) and len(part) == 54)
says('2 × 16 + 14 = 46', true=B['runs'][0][5][2].startswith('2e\r\n') and int('2e', 16) == 46)
says('The first word needs 40 + 200 + 40 = 280 ms', true=all(close(r[1][0], 280, 3) for r in B['runs']))
says('75 words, then a crash, in five of five runs', 'in ten of ten runs', '113 words')
says('131 bytes', '130 cuts', 'at all 130', true=len(X['text']) == 131 and X['cuts'] == 130 == sum(X['count'].values()))
says("curl's error 18", 'nginx 1.26.3 as it comes', true=N['app dies']['code'] == 18 and 'nginx/1.26.3' in B['runs'][0][0][2])
says('came at 440, 490, 540, 590 and 640 ms again, in five of five runs', true=all(all(close(a, b) for a, b in zip(words(o), [440, 490, 540, 590, 640])) for o in L['cure off']))
says('the words now came nearly one by one', true=all(all(close(a, b) for a, b in zip(words(o), [440, 520, 600, 600, 640])) for o in N['words']))
one = lambda o: max(words(o)) - min(words(o)) <= 1
says('Plain, the words came as before; with encryption, over HTTP/1.1, it held all of them until the end', true=all(one(o) for o in N['front, TLS and HTTP/1.1']) and not any(one(o) for o in N['front, HTTP/2']))
cuts = S['new']['parts'][0]; body = sum(r[1] for r in cuts[:1]); says('The buffer holds 4,096 bytes here', true=218 - len('Transfer-Encoding') < body and close(body, 4136, 8))
says('five events, 181 bytes, went in', true=sum(len(f'event: piece\ndata: {{"text": "{w}"}}\n\n') for w in ('The', ' sky', ' is', ' blue', '.')) == 181)
says('By then only 2 bytes had come out; the other 64 came at the end', true=L['zip']['out'].startswith('[2, 0, 0, 0, 0] and at the end 64'))
says('comments arrived at 15, 30, 45, 60 and 75 s, the first word at 90.1 s', true=[round(r[0] / 1000) for r in Q['signs'][1:6]] == [15, 30, 45, 60, 75] and round(Q['signs'][6][0] / 1000, 1) == 90.1)
says('The model was asked only once', true=R['model after both'] == 1)
says('11 words reach her', 'The model has written 14 words', '26 words more', true=all(r['read'] == 11 and r['pieces_then'] == 14 for k in ('writing, works on', 'writing, stops') for r in T[k]) and 40 - 14 == 26 and 40 + 200 + 40 + 10 * 50 == 780)
says('between about 540 and 640 ms', 'by up to 101 ms', true=all(538 <= r['noticed'] <= 645 for r in T['thinking, looks']) and max(r['noticed'] for r in T['thinking, looks']) - min(r['noticed'] for r in T['thinking, looks']) == 101)
says('all its times are 160 ms smaller', '640 there is 480 here', true=640 - 80 - 80 == 480)
says('about 890 ms', true=all(close(r['noticed'], 890, 6) for r in T['writing, stops']))
c = [words(o) for o in D['clumps']['runs']]; says('nothing came for 4.3 s, then 77 words at once', 'came as 77 and then 36', 'Its first word had come after 0.4 s', true=all(round(min(x) / 1000, 1) == 4.3 and x.count(min(x)) == 77 and len(x) == 113 for x in c))
z = sorted(o['code'] for o in D['silent_new']['runs']); says('Twice it was case C', 'Once curl did report error 18', true=z == [0, 0, 18])
says('ten legal forms', true=len(D['legal']['forms']) == 10 and not D['legal']['wrong'])
says('At this moment the service sends word 13', 'to send word 14', true=40 + 200 + 12 * 50 == 840 and 40 + 200 + 13 * 50 == 890)
start = statistics.median(o[0][0] for o in L['ask_right.py']) - 440; says('about 55 ms for starting Python', true=close(start, 55, 6)); print('Python starts in', start, 'ms')
print('problems', bad); raise SystemExit(bad > 0)
