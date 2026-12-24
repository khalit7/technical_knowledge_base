answers = {}                                   # question -> answer: the shortcut in front of the search

def ask(question, reader, search_and_answer):
    key = question                             # the mistake: the key does not say who asks
    if key not in answers:
        answers[key] = search_and_answer(question, reader)
    return answers[key]
