"""Run 8: "How many of the contradicted claims are about cancer?" wren reads the 64 claims one by one; the hand labels are in cancer_hand.json (made before)."""
from common import *
if __name__ == '__main__':
    C = run_sql('wren', "SELECT DISTINCT c.claim_id, c.claim FROM claims c JOIN verdicts v ON v.claim_id=c.claim_id WHERE verdict='CONTRADICT' ORDER BY 1")[0]; assert len(C) == 64
    r = ask_all([f'Claim: "{t}"\n\nIs this claim about cancer? Answer yes or no.' for _, t in C]); save('cancer', [[i, t, y['text']] for (i, t), y in zip(C, r)])
