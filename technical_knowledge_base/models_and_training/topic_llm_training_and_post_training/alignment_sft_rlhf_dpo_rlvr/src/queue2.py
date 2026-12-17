"""queue2.py: the second GPU queue (SCRIPT=queue2.py sh run.sh): the reward model, the plain-story loss, the extras."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dpo_runs, plain_story, extras  # noqa: E402
dpo_runs.rm(); plain_story.main(); extras.main()
