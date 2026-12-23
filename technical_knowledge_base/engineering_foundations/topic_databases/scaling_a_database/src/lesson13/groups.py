server_of_group = [g % 4 for g in range(48)]     # the list: 12 groups each

def server_of(user_id):
    return servers[server_of_group[user_id % 48]]
