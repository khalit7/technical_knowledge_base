x = [1.5, -2, 3, 0.5, -4, 5, 2.5, -1, 6, -3.5]
y = [None] * 10

def square(i, x, y, n):         # what ONE thread does; i is its number
    if i < n:
        y[i] = x[i] * x[i]

for i in range(12):             # Python has to call them one after the other
    square(i, x, y, 10)
print(y)
