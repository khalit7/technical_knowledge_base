def fields(event):
    """the lines of one event, as a dictionary"""
    found = {}
    for line in event.split("\n"):
        name, _, value = line.partition(":")
        value = value.removeprefix(" ")      # one space may stand there
        if name == "":                       # ": ..." is a comment
            continue
        if name == "data" and "data" in found:
            value = found["data"] + "\n" + value     # data on two lines
        found[name] = value
    return found
