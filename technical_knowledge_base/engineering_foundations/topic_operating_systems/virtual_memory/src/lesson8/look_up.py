trainer = {0: 5, 1: 6, 2: 4}            # page: frame
evaluator = {0: 3, 1: 0}

def physical(table, address):
    page, place = divmod(address, 100)
    return table[page] * 100 + place

print(physical(trainer, 134), physical(evaluator, 134))
