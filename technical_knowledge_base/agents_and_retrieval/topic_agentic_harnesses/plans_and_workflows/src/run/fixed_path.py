def fixed_path(task):
    messages = [STANDING_TEXT, task + LIST_OF_FILES + STEP_1]
    reply = model(messages, tools=["read_file"])   # 1 find
    messages.append(reply)
    messages += carry_out(reply)       # opens the files asked for

    messages.append(STEP_2)
    reply = model(messages, tools=["edit_file"])   # 2 change
    carry_out(reply)                   # puts the change into a file

    return run_tests()                 # 3 test: no model at all
