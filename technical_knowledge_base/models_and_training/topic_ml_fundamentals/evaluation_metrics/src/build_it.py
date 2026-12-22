# The code printed on the page. Its real output is out/blocks.json (made by compute.py); check_numbers.py compares both with the page.
# --- b1
import numpy as np

z = np.array([5., 1, 3, -4, -2, -5, -3, 2])   # the hand-made model's scores
y = np.array([1, 1, 1, 0, 0, 0, 0, 0])        # Nadia, Omar and Lena are urgent

def report(act, y):                           # act: True where we call "urgent"
    tp, fp = (act & (y == 1)).sum(), (act & (y == 0)).sum()
    fn, tn = (~act & (y == 1)).sum(), (~act & (y == 0)).sum()
    # if nothing is called urgent, precision is 0 / 0: NumPy warns and gives nan
    precision, recall = tp / (tp + fp), tp / (tp + fn)
    f1 = tp / (tp + (fp + fn) / 2)
    return (f"TP {tp} FP {fp} FN {fn} TN {tn}  "
            f"precision {precision:.3f}  recall {recall:.3f}  F1 {f1:.3f}")

print("score > 0  ", report(z > 0, y))
print("score > 2.5", report(z > 2.5, y))
# --- b2
from sklearn import metrics as M

act = z > 0
print("counts   ", M.confusion_matrix(y, act).tolist())   # [[TN, FP], [FN, TP]]
print("precision", M.precision_score(y, act), " recall", M.recall_score(y, act),
      " F1", round(M.f1_score(y, act), 3))
print("ROC area ", round(M.roc_auc_score(y, z), 3), " 14/15 =", round(14 / 15, 3))
print("average precision", round(M.average_precision_score(y, z), 3), " 2.75/3 =", round(2.75 / 3, 3))
# grades in the order shown; the scores 3, 2, 1 only say "first, second, third"
print("nDCG     ", round(M.ndcg_score([[0, 2, 1]], [[3, 2, 1]]), 3))
real, guess = [24, 22, 54, 60], [19, 33, 47, 61]
print("MAE", M.mean_absolute_error(real, guess), " RMSE",
      M.root_mean_squared_error(real, guess), " R2", round(M.r2_score(real, guess), 3))
silent = np.zeros(8, int)                     # "not urgent", whatever comes in
print("F1 of the silent program:", {a: round(M.f1_score(y, silent, average=a), 3)
                                    for a in ("macro", "weighted", "micro")})
