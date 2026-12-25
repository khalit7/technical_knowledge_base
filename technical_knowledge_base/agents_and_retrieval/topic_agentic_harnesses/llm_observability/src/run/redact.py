import re

PATTERNS = {"email": r"[\w.+-]+@[\w-]+\.[\w.]+", "phone": r"\+\d[\d ]{8,}\d", "card": r"\bKM\d{5}\b",
            "key": r"\bsk-[\w-]{12,}", "password": r"(?<=:)[^:@/\s]+(?=@)", "home": r"/home/[^/\s]+"}

def mask(value):                              # rule 2: replace what looks like personal data
    if isinstance(value, dict):
        return {k: mask(v) for k, v in value.items()}
    if not isinstance(value, str):
        return value
    for kind, pattern in PATTERNS.items():
        value = re.sub(pattern, f"<{kind}>", value)
    return value

def without_the_prompt(s):                    # rule 1: leave out the fields that hold the conversation's ends
    return {k: v for k, v in s.items() if k not in ("task", "last")}

KNOWN = {"invoke_agent finch", "chat small", "execute_tool read_file", "execute_tool edit_file", "execute_tool run_command"}
ALLOWED = {"run", "id", "parent", "name", "start", "end", "tokens_in", "tokens_cached", "tokens_out"}

def allowed_only(s):                          # rule 3: keep what is on the list, and nothing else
    kept = {k: v for k, v in s.items() if k in ALLOWED}
    if kept["name"] not in KNOWN:
        kept["name"] = "other"                # the model chooses the name of the tool, so it could write anything there
    if "result" in s:
        kept["result_length"] = len(s["result"])
    if "path" in s.get("args", {}):
        kept["path"] = s["args"]["path"]      # we want to know which file was read
    return kept
