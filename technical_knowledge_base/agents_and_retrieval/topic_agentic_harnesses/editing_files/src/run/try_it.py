from edit_core import edit_file, read_file

M, S = "kiosk/money.py", "kiosk/stock.py"
WRONG = 'return f"{sign}{euros}.{rest}"'
RIGHT = 'return f"{sign}{euros}.{rest:02d}"'
TWICE = "for code, n in counts.items():"

print("a", edit_file(M, WRONG, RIGHT))
read_file(M)
# b: one space too many
print("b", edit_file(M, WRONG.replace("return f", "return  f"), RIGHT))
# c: the last quotation mark is missing
print("c", edit_file(M, WRONG, RIGHT[:-1]))
print("d", edit_file(M, RIGHT[:-1], RIGHT))
read_file(S)
print("e", edit_file(S, TWICE,
                     TWICE.replace("counts.items()", "sorted(counts.items())")))
open(S, "a").write("\n# a note from somebody else\n")
print("f", edit_file(S, "self.levels[code] -= n",
                     "self.levels[code] = self.levels[code] - n"))
