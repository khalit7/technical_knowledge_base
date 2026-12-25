"""The runner, with one difference: a last reply that opens a call and leaves it empty is answered with "The call was empty" (at most three times) and finch goes on. For the comparison on the practice tasks.
usage: as runner.py, for example python3 -B empty_answer.py empty_answered_coder --model coder --set practice --runs 5"""
import re
import abilities, runner
plain = abilities.Abilities.before_the_end
def before_the_end(self, reply, tools):
    if re.search(r"<tool_call>\s*$", reply["text"]) and getattr(self, "told", 0) < 3:
        self.told = getattr(self, "told", 0) + 1; self.record({"kind": "told", "text": "The call was empty."}); return "The call was empty. If the task is done, answer without a call; if not, go on."
    return plain(self, reply, tools)
abilities.Abilities.before_the_end = before_the_end
if __name__ == "__main__": runner.main()
