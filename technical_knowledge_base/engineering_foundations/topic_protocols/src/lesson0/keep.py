"""Writes what l0_runs.py measured (l0_raw.json) into the files the page uses: ask.out, curl.out and l0.json.
usage: python3 lesson0/keep.py <l0_raw.json>   (from src/)"""
import json, sys
from pathlib import Path
here = Path(__file__).resolve().parent; d = json.load(open(sys.argv[1]))
(here / 'ask.out').write_text(d['ask'].rstrip() + '\n')
curl = sorted(d['curl'], key=lambda s: float(s.split('\n')[0].split()[-1]))[2]          # the run with the median first byte
(here / 'curl.out').write_text(curl + '\n')
d['the shown run'] = [l.strip() for l in d['ask'].splitlines() if l.strip()]
(here / 'l0.json').write_text(json.dumps(d, indent=1) + '\n')
