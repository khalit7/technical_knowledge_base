"""What are the two kinds of story that EM finds in Build it? The top ten words suggest "told in the present tense"; this counts it.
Present and past forms of 21 verbs are counted outside quotation marks; a story is in the present tense if it has more present forms than past ones.
compute.py calls look() and stores the result in out/numbers.json ("kinds")."""
import sys
import numpy as np
sys.dont_write_bytecode = True
from stories import words, prepare
PAIRS = ('is was, are were, has had, says said, sees saw, likes liked, goes went, does did, wants wanted, looks looked, feels felt, runs ran, '
         'asks asked, smiles smiled, thinks thought, takes took, makes made, gives gave, loves loved, knows knew, comes came')
ix = {w: i for i, w in enumerate(words)}
PRESENT, PAST = ([ix[p.split()[k]] for p in PAIRS.split(', ') if p.split()[k] in ix] for k in (0, 1))


def look(small):
    """small: for each training story, does it belong to the smaller kind?"""
    _, word, story = prepare.load()['train']
    quote = word == ix['"']; first = np.concatenate([[True], story[1:] != story[:-1]])
    seen = np.cumsum(quote) - quote; start = np.maximum.accumulate(np.where(first, np.arange(len(word)), 0))
    outside = (seen - seen[start]) % 2 == 0                      # an even number of marks so far in this story
    n = lambda mask: np.bincount(story[mask], minlength=len(small))
    present = n(outside & np.isin(word, PRESENT)) > n(outside & np.isin(word, PAST))
    length, marks, upon = np.bincount(story), n(quote), n(word == ix['upon']) > 0
    both = lambda v: [float(v[small].mean()), float(v[~small].mean())]
    return {'stories': len(small), 'small': int(small.sum()), 'present': int(present.sum()), 'present_in_small': int((present & small).sum()), 'present_share': both(present),
            'words_per_story': both(length), 'marks_per_story': both(marks), 'upon': both(upon), 'verbs': [len(PRESENT), len(PAST)]}


if __name__ == '__main__':
    import json, os
    from stories import story_counts
    import contextlib, io, re
    here = os.path.dirname(os.path.abspath(__file__)); space = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for code in re.split(r'# --- \d+\n', open(os.path.join(here, 'build_it.py')).read())[2:4]: exec('import numpy as np\n' + code, space)
    guess = space['em_round'](space['counts'], space['tables'], space['share'], .1)[1]
    print(json.dumps(look(guess.argmax(1) == int(np.argmin(space['share']))), indent=1))
