# Expert review, lesson 19, final

**No MUST left.** I found nothing false or misleading in the new or changed sentences.

- My eight replacements are in, with their meaning unchanged. The switch now agrees in the step list, "The repair" and the summary: both passes run until the old table is deleted.
- Checked against the saved outputs: 0.10, 0.56 and 0.02 (mix.json); 0.189; 5 ms; 35 of 40; 11 of 60; 70 of 120; the race and crash results.
- The new reason in §4 holds: 0.189 for the right pair across the models lies far below 0.56, the middle value within bge-small.
- The short rule and Ada's rule are quoted as they were run (prompts.py). The printed code is the same as sync.py.
- "Six hold the name as text", plus one word and one vector, matches the deletion run.
- The shortened sentences claim no more than before.

**MAY, §3, "under the same lock: read it, compare the hash, write or delete its row."** With one lock for a whole pass, an edit in the queue waits until that pass ends. The 0.013 s was measured with no pass running and without this lock. Add after the sentence: "While a pass holds the lock, the queue waits." This matters only when passes are long.
