"""The text that has nothing to do with the tasks: files of Python's own library (PSF licence), about 12,000 tokens. Writes pad.txt and pad.json."""
import json, pathlib, sys, textwrap, colorsys, bisect, heapq, shlex, string, fnmatch, sched, queue
from transformers import AutoTokenizer
T = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True)
text = "\n\nBelow are some files of another project. They have nothing to do with your task.\n"; used = []
for m in (textwrap, shlex, string, sched, colorsys, fnmatch, queue, bisect, heapq):
    p = pathlib.Path(m.__file__); add = f"\nFILE other_project/{p.name}\n{p.read_text()}"
    if len(T.encode(text + add)) > 12600: continue
    text += add; used.append(p.name)
assert "\u2014" not in text
pathlib.Path("pad.txt").write_text(text); info = {"files": used, "tokens": len(T.encode(text)), "characters": len(text), "python": sys.version.split()[0]}; pathlib.Path("pad.json").write_text(json.dumps(info)); print(info)
