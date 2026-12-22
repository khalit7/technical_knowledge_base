from sklearn.linear_model import LogisticRegression

x = [[9, 2], [7, 1], [5, 3], [4, 0], [2, 2], [1, 1], [3, 1], [8, 1]]
y = [1, 1, 1, 0, 0, 0, 0, 0]

model = LogisticRegression(alpha=0)       # alpha=0: only the loss of section 3
model.fit(x, y)                           # training
print("weights", model.coef_[0].round(2), " base", model.intercept_[0].round(2))
print("Maya", model.predict([[6, 3]])[0], model.predict_proba([[6, 3]])[0, 1].round(2))
