"""How often each story of the course's running world uses each of its 2,000 words: one row per story, one column per word."""
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
WORLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/world'); sys.path.insert(0, WORLD)
import prepare
words = json.load(open(os.path.join(WORLD, 'runs/vocab.json')))


def story_counts(part):
    """part: 'train' (19,791 stories) or 'held' (2,199 stories that no model was trained on)."""
    _, word, story = prepare.load()[part]
    row = np.unique(story, return_inverse=True)[1]
    counts = np.zeros((row.max() + 1, len(words))); np.add.at(counts, (row, word), 1)
    return counts
