"""The printed program, taken from the built page: section 2's two texts pasted at the comment of loop.py, then demo.py, run with a stand-in for the model and the search (no server). Usage: python3 -B check_code.py  (needs the package openai)"""
import html, io, os, re, sys, types, contextlib, json
H = os.path.dirname(os.path.abspath(__file__)); s = open(H + '/../index.html').read(); s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
P = [html.unescape(re.sub(r'<[^>]+>', '', p)) for p in re.findall(r'<pre class="tl-code[^"]*">(.*?)</pre>', s, re.S)]; one = lambda t: next(p for p in P if p.startswith(t))
rules, tools, loop, demo = one('RULES = '), one('TOOLS = '), one('# loop.py'), one('from loop import'); mark = '# paste RULES and TOOLS, the two texts of section 2, here'; assert loop.count(mark) == 1
text = loop.replace(mark, rules + '\n' + tools); asked = []; lib = types.ModuleType('library'); lib.search = lambda query: asked.append(query) or '[1] New Scotland, New York: The population was 8,648 at the 2010 census.'; sys.modules['library'] = lib
m = types.ModuleType('loop'); sys.modules['loop'] = m; exec(compile(text, 'loop.py', 'exec'), m.__dict__)
real = {}; src = open(H + '/runs/loop.py').read(); exec(src[src.index('RULES ='):src.index('# paste RULES')], real); assert m.RULES == real['RULES'] and m.TOOLS == real['TOOLS'], 'the pasted texts are not those of the runs'
class Msg:
    def __init__(s, content, q=None): s.content = content; s.tool_calls = [types.SimpleNamespace(id='c1', function=types.SimpleNamespace(name='search', arguments=json.dumps(q)))] if q else None
    def model_dump(s, exclude_none=True): return {'role': 'assistant', 'content': s.content} | ({'tool_calls': [{'id': 'c1', 'type': 'function', 'function': {'name': 'search', 'arguments': s.tool_calls[0].function.arguments}}]} if s.tool_calls else {})
turns = iter([Msg('First.', {'query': 'New Scotland 2010 population'}), Msg('Wrong name.', {'q': 'x'}), Msg('<answer>8,648</answer>')]); seen = []
m.client = types.SimpleNamespace(chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=lambda **k: seen.append((k['tool_choice'], len(k['messages']))) or types.SimpleNamespace(choices=[types.SimpleNamespace(message=next(turns))]))))
f = io.StringIO()
with contextlib.redirect_stdout(f): exec(compile(demo, 'demo.py', 'exec'), {})
o = f.getvalue(); assert asked == ['New Scotland 2010 population'] and 'tool | Error:' in o and o.rstrip().endswith('<answer>8,648</answer>') and seen == [('auto', 1), ('auto', 3), ('auto', 5)], o
print('ok: the printed program imports, parses and runs with a stand-in model')
