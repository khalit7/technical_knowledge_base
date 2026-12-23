import re

def any_word(question):   # "Who is Emma?" -> "Who or is or Emma"
    return " or ".join(re.findall(r"\w+", question))
