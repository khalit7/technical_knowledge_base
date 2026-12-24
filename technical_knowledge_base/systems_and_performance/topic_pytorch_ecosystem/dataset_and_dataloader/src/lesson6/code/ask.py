from windows import data

print(len(data))
for i in range(len(data)):
    x, y = data[i]
    print(i, x.tolist(), y.tolist())
