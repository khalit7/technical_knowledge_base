import httpx

r = httpx.post("http://chat.test/v1/credits", json={"amount": 20})
left = r.json()["credits"]
print(left, "credits left, enough for", left // 2, "questions")
