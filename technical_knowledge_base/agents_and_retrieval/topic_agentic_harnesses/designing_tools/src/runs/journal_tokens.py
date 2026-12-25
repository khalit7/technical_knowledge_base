"""Why are 20,000 characters of the shop's journal 16,300 tokens? usage: python3 -B journal_tokens.py <tokenizer.json of Qwen3.5-4B, revision 851bf6e8> <record of the task written-twice, plain finch, first run>   No model. Writes journal_tokens.json."""
import collections, json, pathlib, sys
from tokenizers import Tokenizer
t = Tokenizer.from_file(sys.argv[1]); text = next(e["result"] for e in map(json.loads, open(sys.argv[2])) if e["kind"] == "tool")
enc = t.encode(text, add_special_tokens=False); parts = [text[a:b] for a, b in enc.offsets]; one = [p for p in parts if len(p) == 1]
line = text.split("\n")[3]
out = {"characters": len(text), "tokens": len(parts), "tokens of one character": len(one), "of these digits": sum(p.isdigit() for p in one), "a line": line, "its tokens": [line[a:b] for a, b in t.encode(line, add_special_tokens=False).offsets]}
(pathlib.Path(__file__).parent / "journal_tokens.json").write_text(json.dumps(out, indent=1)); print(out)
