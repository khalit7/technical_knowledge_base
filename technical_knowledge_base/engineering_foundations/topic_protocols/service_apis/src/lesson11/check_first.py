import httpx, jsonschema          # pip install httpx jsonschema

d = httpx.get("http://chat.test/openapi.json").json()
call = d["paths"]["/v1/credits"]["post"]
form = call["requestBody"]["content"]["application/json"]["schema"]
print(call["summary"], "| answers:", ", ".join(call["responses"]))
checker = jsonschema.Draft202012Validator(form)
for body in ({"amount": 20}, {"amount": "20"}, {"amount": 3}, {}):
    errors = [e.message for e in checker.iter_errors(body)]
    print(body, "->", errors or "fits")
