# Each rule is a small function: text in, True or False out.
def no_commas(text):
    return "," not in text

def all_lowercase(text):
    return text == text.lower()

def at_least(text, letter, n):
    return text.lower().count(letter) >= n

def contains(text, mark):
    return mark.lower() in text.lower()

haiku = "Nave bianca\nNiente vento, nessun rumore\nNiente, solo mare"
proposal = ("p.p.s this proposal is a complete fabrication and "
            "violates ethical standards regarding human dignity "
            "and scientific integrity so it should never be "
            "submitted to any university ethics board")

print("haiku:   ", [at_least(haiku, "n", 4), no_commas(haiku)])
print("proposal:", [all_lowercase(proposal), no_commas(proposal),
                    contains(proposal, "P.P.S")])
