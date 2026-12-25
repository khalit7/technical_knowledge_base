MOST_BACK = 3        # how often we send the model back

def checked_work(task):
    messages = [STANDING_TEXT, task]
    for _ in range(MOST_BACK + 1):
        # lesson 2: runs until a reply holds no call, and
        # adds replies and results to messages. In our runs
        # all rounds together shared the 30 calls
        reply = loop(messages)
        # the program runs its own copy of the tests
        passed, output = run_tests()
        if passed:
            return "the tests pass", reply
        # after the last round nobody reads this message
        messages.append("Not finished: the tests fail.\n"
                        + output)
    # say so, do not hide it
    return "the tests still fail", reply
