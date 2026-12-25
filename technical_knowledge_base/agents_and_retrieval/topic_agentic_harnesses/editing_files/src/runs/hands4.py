"""Lesson 4's extra hands. Runs inside finch's sandbox only. Reads one JSON on stdin.
{"name": "apply_patch", "args": {"patch": ...}}  applies a unified diff and prints the result.
{"name": "state"}  prints {file: {"sha", "text" (.py only), "error": line and message if a .py file does not parse}}."""
import ast, hashlib, json, os, re, sys

HEAD = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


class Refused(Exception): pass


def read_patch(patch):
    """[(path or None for a new file, new path, [(start, old count, new count, body lines)])]"""
    lines, files, i = patch.split("\n"), [], 0
    while i < len(lines):
        if lines[i].startswith("--- ") and i + 1 < len(lines) and lines[i + 1].startswith("+++ "):
            names = [l[4:].split("\t")[0].strip() for l in lines[i:i + 2]]
            names = [None if n == "/dev/null" else re.sub(r"^[ab]/", "", n) for n in names]
            files.append((names[0], names[1], [])); i += 2; continue
        m = HEAD.match(lines[i])
        if m and files:
            body, i = [], i + 1
            while i < len(lines) and not lines[i].startswith("@@") and not (lines[i].startswith("--- ") and i + 1 < len(lines) and lines[i + 1].startswith("+++ ")) and not lines[i].startswith("diff --git"):
                body.append(lines[i]); i += 1
            files[-1][2].append((int(m[1]), int(m[2] or 1), int(m[4] or 1), body)); continue
        if lines[i].startswith("@@"): raise Refused(f"this header cannot be read: {lines[i]!r}. It must look like @@ -12,7 +12,8 @@")
        i += 1
    if not files: raise Refused("no lines '--- a/file' and '+++ b/file' were found")
    if not all(h for _, _, h in files): raise Refused("a file has no part that begins with @@")
    return files


def apply_patch(patch):
    done, notes = {}, []
    for old_name, name, hunks in read_patch(patch):
        path = old_name or name
        text = "" if old_name is None else open(path, encoding="utf-8").read()
        lines, moved = text.split("\n"), 0
        for n, (start, a, b, body) in enumerate(hunks, 1):
            for l in body:
                if l and l[0] not in " +-\\": raise Refused(f"part {n} of {path}: the line {l!r} begins with none of space, - and +")
            while body and body[-1] == "" and sum(not l or l[0] in " -" for l in body) > a: body.pop()     # an empty line at the end is a line that stays only if the header counts it
            old = [l[1:] for l in body if not l or l[0] in " -"]; new = [l[1:] for l in body if not l or l[0] in " +"]
            if (len(old), len(new)) != (a, b): raise Refused(f"part {n} of {path}: its header says {a} old and {b} new lines, but it has {len(old)} and {len(new)}")
            if old_name is None: lines = new + [""]; continue
            at = start - 1 + moved if a else start + moved
            places = [i for i in range(len(lines) - len(old) + 1) if lines[i:i + len(old)] == old]
            if not places: raise Refused(f"part {n} of {path}: its old lines are not in the file")
            place = at if not old else min(places, key=lambda i: abs(i - at))
            notes.append({"wrong_start": place - at, "places": len(places) if old else 1})
            lines[place:place + len(old)] = new; moved += len(new) - len(old)
        done[name or path] = "\n".join(lines)
    for path, text in done.items():
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True); open(path, "w", encoding="utf-8").write(text)
    return f"Changed {', '.join(done)}.", notes


def state():
    out = {}
    for r, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
        for f in files:
            p = os.path.join(r, f)
            if os.path.islink(p) or os.path.getsize(p) > 2_000_000: continue
            data = open(p, "rb").read(); e = {"sha": hashlib.sha256(data).hexdigest()[:16]}
            if f.endswith(".py") and len(data) < 60_000:
                e["text"] = data.decode("utf-8", "replace")
                try: ast.parse(e["text"])
                except (SyntaxError, ValueError) as err: e["error"] = f"line {getattr(err, 'lineno', '?')}: {type(err).__name__}: {getattr(err, 'msg', err)}"
            out[os.path.relpath(p, ".")] = e
    return out


if __name__ == "__main__":
    call = json.load(sys.stdin)
    if call["name"] == "state": print(json.dumps(state()), end="")
    else:
        try: result, notes = apply_patch(**call["args"])
        except Refused as err: result, notes = f"Error: {err}. Nothing was changed.", None
        except Exception as err: result, notes = f"Error: {type(err).__name__}: {err}. Nothing was changed.", None
        print(json.dumps({"result": result, "notes": notes}), end="")
