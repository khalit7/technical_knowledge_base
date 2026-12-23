from pymongo import MongoClient

chats = MongoClient('127.0.0.1', 27017).lesson16.chats    # empty before the first run
chats.insert_one({'_id': 1, 'title': 'Cooking rice', 'messages': [
    {'id': 1, 'sender': 'user', 'body': 'How do I cook rice?'},
    {'id': 2, 'sender': 'assistant', 'body': 'Rinse it, add two cups of water, simmer for 15 minutes.'},
    {'id': 4, 'sender': 'assistant', 'body': 'Use twice as much water as rice and keep the lid on.'}]})

# a new message is added to the list inside the document
chats.update_one({'_id': 1}, {'$push': {'messages':
    {'id': 6, 'sender': 'user', 'body': 'And brown rice?'}}})

# open the chat: its last 2 messages
chat = chats.find_one({'_id': 1}, {'messages': {'$slice': -2}})
for m in chat['messages']:
    print(m['id'], m['sender'], m['body'])
