from hand import x, y, new_table

table = new_table()
table.requires_grad = True
guess = table[x].argmax(dim=-1)       # number of the highest score
right = (guess == y).float().mean()   # how many guesses are right?
print(guess.dtype, guess.requires_grad)
print(right)
right.backward()
