from pyiceberg.exceptions import CommitFailedException

def message(i, chat, tokens):    # a table with one message
    return pa.table({'id': [i], 'chat_id': [chat], 'tokens': [tokens],
                     'sent_at': [at(4, 9, i)]}, schema=messages.schema)

one = catalog.load_table('chat.messages')   # both start from
two = catalog.load_table('chat.messages')   # the same snapshot
one.append(message(9, 1, 7))
try:
    two.append(message(10, 2, 9))
except CommitFailedException:
    print('writer 2 was refused')
print('in the table:', count(catalog.load_table('chat.messages')))

two.refresh()                               # follow the pointer again
two.append(message(10, 2, 9))
print('in the table:', count(catalog.load_table('chat.messages')))
print('on the disk:', on_disk())
