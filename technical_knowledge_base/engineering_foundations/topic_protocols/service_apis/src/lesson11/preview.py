import httpx, re

page = '<a href="http://chat.test/old/delete_chat?id=2">delete it</a>'
for address in re.findall(r'href="([^"]+)"', page):  # every link in it
    r = httpx.get(address)  # fetch it, to show a preview
    print(r.status_code, r.text)
