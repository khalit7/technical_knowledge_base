"""60 relations of wren's library, seed 17, one for each abstract, with the abstract, to be read by hand. sample.py <from> <to>"""
import json, random, sys; import graph as G
T = G.load('scifact'); D = G.texts('scifact'); R = random.Random(17); ids = R.sample(sorted(i for i in T if T[i]), 60); S = [(i, R.choice(T[i])) for i in ids]
if __name__ == '__main__':
    for n, (i, t) in list(enumerate(S))[int(sys.argv[1]):int(sys.argv[2])]: print(f'\n## {n} {i}\n>> {" | ".join(t)}\n{D[i][:2200]}')
