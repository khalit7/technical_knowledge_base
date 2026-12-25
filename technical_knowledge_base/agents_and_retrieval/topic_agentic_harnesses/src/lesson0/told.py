"""What the model is told about the tools, word for word: the tool descriptions of the tiny run, laid out by the model's own chat template. Writes out/told.txt. No model, only its tokenizer.
usage: <a Python with transformers> -B src/lesson0/told.py"""
import json, pathlib, sys
from transformers import AutoTokenizer
H = pathlib.Path(__file__).resolve().parent; start = json.loads(open(pathlib.Path.home() / "kb_data/agents/world/records/loop_small/five-cents_1.jsonl").readline())
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a", local_files_only=True)
text = tok.apply_chat_template(start["messages"], tools=start["tools"], add_generation_prompt=True, tokenize=False, enable_thinking=False)
n = len(tok(text, add_special_tokens=False)["input_ids"]); assert n == 595, n
(H / "out/told.txt").write_text(text[text.index("# Tools"):text.index(start["messages"][0]["content"])].strip() + "\n"); print("ok,", n, "tokens in the whole first message list")
