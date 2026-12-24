# loop.py
import json
from openai import OpenAI
from library import search  # the best 3 passages, as text

client = OpenAI(base_url="http://localhost:8014/v1", api_key="none")

RULES = """Answer the question. You can search a library of Wikipedia \
paragraphs, at most 5 times. One search is often not enough: a result may name \
the person or thing that you have to search for next. Before each search, say \
in one sentence what you still need to find out.
End your last message with the answer inside <answer> and </answer>: only a \
name, a date, a number, a short phrase, or yes or no."""

TOOLS = [{"type": "function", "function": {
    "name": "search",
    "description": "Search a library of Wikipedia paragraphs. "
                   "Returns the 3 best matching paragraphs.",
    "parameters": {
        "type": "object", "required": ["query"],
        "properties": {"query": {
            "type": "string",
            "description": "what to look for, in a few words"}}}}}]
# paste RULES and TOOLS, the two texts of section 2, here
FUNCTIONS = {"search": search}

def ask(question, limit=5):
    messages = [{"role": "user",
                 "content": f"{RULES}\n\nQuestion: {question}"}]
    for step in range(limit + 1):
        # the model reads all messages and writes one turn
        reply = client.chat.completions.create(
            model="wren", messages=messages, tools=TOOLS,
            # one call in each turn
            temperature=0, parallel_tool_calls=False,
            max_tokens=400,
            # at the limit: no more calls allowed
            tool_choice="auto" if step < limit else "none",
        ).choices[0].message
        # keep the turn, without its empty fields
        messages.append(reply.model_dump(exclude_none=True))
        if not reply.tool_calls:  # no call: this is the answer
            break
        call = reply.tool_calls[0]
        try:  # run the search with the input that the model wrote
            result = FUNCTIONS[call.function.name](
                **json.loads(call.function.arguments))
        except Exception as error:
            result = f"Error: {error}"
        if step == limit - 1:
            result += "\n\nThat was the last search. Answer now."
        # the passages become a part of the text;
        # tool_call_id: which call this result belongs to
        messages.append({"role": "tool", "tool_call_id": call.id,
                         "content": result})
    return messages

if __name__ == "__main__":
    for message in ask("Who was born first, Ada Lovelace or Alan Turing?"):
        print(message)
