"""Lesson 5, opening: word counts of the captcha page (doc 8569) and the bot-check screen as lesson 4's Gopher word rule
counts them (datatrove's splitter, punctuation-only tokens dropped), on the raw WET text the rule reads.
Writes lesson/out/l5_captcha_words.json. usage (world venv): python l5_captcha_words.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../../src/world"))
import pandas as pd
from datatrove.utils.text import PUNCTUATION_SET, split_into_words
W = os.path.expanduser("~/kb_data/data/world")
wet = pd.read_parquet(f"{W}/pool/wet/000.parquet", columns=["doc", "text"]).set_index("doc").text
edited = pd.read_parquet(f"{W}/texts/first_wet/000.parquet").set_index("doc").text
real = lambda t: sum(1 for w in split_into_words(t) if any(c not in PUNCTUATION_SET for c in w))
out = {"captcha_raw": real(wet[8569]), "captcha_after_edits": real(edited[8569]), "captcha_after_edits_ws": len(edited[8569].split()),
       "botcheck": real("One moment, please...\nPlease wait while your request is being verified...\n")}
json.dump(out, open(os.path.join(HERE, "out", "l5_captcha_words.json"), "w")); print(out)
