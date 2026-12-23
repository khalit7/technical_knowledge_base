from mini_lsm import *
events = [(52, 6), (17, 18), (80, 5),
          (35, 12), (64, 14), (17, 20),
          (91, 4), (52, 9), (64, 15)]
for key, tokens in events: put(key, tokens)
for f in files: print('file ', f)
print('17 is', get(17), '| 58 is', get(58))
compact()
print('merged', files[0])
delete(35)
print('35 is', get(35), '| in memory:', len(memtable), 'marker')
