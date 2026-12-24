"""Reading times of the lesson and the Advanced tab at 230 words a minute (tables, captions and step lists counted, drawings not): writes reading_time.json. Build again afterwards."""
import json, os, re, html; H = os.path.dirname(os.path.abspath(__file__)); s = open(H + '/../index.html').read(); s = re.sub(r'<(script|style|svg|nav)\b.*?</\1>', ' ', s, flags=re.S)
def tab(i): a = s.index(f'id="{i}"'); b = s.find('<div class="tab"', a); return s[a:b]
def words(t): return len(html.unescape(re.sub(r'<[^>]+>', ' ', t)).split())
def split(t):
    out, d, last, inn = [], 0, 0, []
    for m in re.finditer(r'<details\b|</details>', t):
        if m[0] != '</details>': d += 1; (d == 1) and out.append(t[last:m.start()]); last = m.start() if d == 1 else last
        else:
            d -= 1
            if d == 0: inn.append(t[last:m.end()]); last = m.end()
    return words(' '.join(out) + t[last:]), words(' '.join(inn))
o = {}
for k, i in (('read', 't-read'), ('adv', 't-adv')): a, b = split(tab(i)); o[k] = f'{round(a / 230)} min, plus {round(b / 230)} in closed boxes'; print(i, a, b)
json.dump(o, open(H + '/reading_time.json', 'w')); print(o)
