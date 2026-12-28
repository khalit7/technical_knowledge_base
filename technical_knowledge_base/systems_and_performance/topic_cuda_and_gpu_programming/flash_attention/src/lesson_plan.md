# Plan of lesson 16

Question: how does attention run without its large table? Slogan: keep the running sum, not the table.
Puzzle: 4,096 places need 16,777,216 scores for each head, 67 MB, for 4,096 rows of result; PyTorch's one call reserves only the result.
Path: 1 the bill of the table; 2 a share needs the whole row; 3 online softmax by hand, then in Python; 4 why exact; 5 the kernel (one thread, one turn, then the code in pieces); 6 right, bytes, time, short texts; 7 a rule against a table; 8 two changes to our kernel (dealing, order of the thread blocks), PyTorch's kernel, versions.
Boundary: which kernel PyTorch chooses is the PyTorch course's lesson Fast attention; the instruction and the dealing of numbers are lesson 15's.
Interview: online softmax in one minute; does it approximate; calculations or bytes; why a custom mask is slower; where to look when yours is slower.
