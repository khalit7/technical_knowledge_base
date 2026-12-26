def request_for(provider, question):
    """address, headers and body for one question"""
    if provider == "openai":
        return ("https://api.openai.com/v1/responses",
                {"Authorization": "Bearer YOUR-API-KEY"},
                {"model": "gpt-6.3-astra", "input": question})
    if provider == "anthropic":
        return ("https://api.anthropic.com/v1/messages",
                {"x-api-key": "YOUR-API-KEY",
                 "anthropic-version": "2026-10-21"},
                {"model": "claude-opus-5-6", "max_tokens": 1024,
                 "messages": [{"role": "user", "content": question}]})
    if provider == "google":
        return ("https://generativelanguage.googleapis.com/v1beta/interactions",
                {"x-goog-api-key": "YOUR-API-KEY",
                 "Api-Revision": "2026-05-20"},
                {"model": "gemini-helium", "input": question})
    raise ValueError(provider)

def text_of(provider, answer):
    """the words of the answer, wherever this provider puts them"""
    if provider == "openai":
        parts = [p for item in answer["output"]
                 if item["type"] == "message" for p in item["content"]]
    elif provider == "anthropic":
        parts = answer["content"]
    elif provider == "google":
        parts = [p for step in answer["steps"]
                 if step["type"] == "model_output" for p in step["content"]]
    else:
        raise ValueError(provider)
    words = [p["text"] for p in parts if p["type"] in ("text", "output_text")]
    return "".join(words)

# three answers in the form of each provider's documentation, shortened
ANSWERS = {
    "openai": {"output": [
        {"type": "reasoning", "content": []},
        {"type": "message",
         "content": [{"type": "output_text", "text": "Blue."}]}]},
    "anthropic": {"content": [{"type": "text", "text": "Blue."}]},
    "google": {"steps": [
        {"type": "model_output",
         "content": [{"type": "text", "text": "Blue."}]}]},
}
for provider, answer in ANSWERS.items():
    address, headers, body = request_for(provider, "What colour is the sky?")
    path = address.split("/", 3)[3]
    print(provider, "|", path, "|", *body, "|", text_of(provider, answer))
