"""A gate for an agent that runs while nobody is there: allow, ask, hold for the owner, or refuse. Plain code; no model is asked.
Times are hours, counted on without a break: 3 is the first night, 27 the next."""
from dataclasses import dataclass

def decide(action, about, started_by, held, now):
    kind = UNDO.get(action, "cannot be undone")
    if kind == "never":
        return "refuse"
    if kind == "changes nothing":
        return "allow"
    if started_by != "the owner" and on_list(action, about, held, now):
        return "refuse"
    if started_by == "another sender":
        return "hold" if kind == "can be undone" else "refuse"
    if kind == "can be undone":
        return "allow"
    return "ask" if started_by == "the owner" else "hold"

UNDO = {"read_shelf": "changes nothing",
        "write_notes": "can be undone",
        "fill_in_form": "can be undone",
        "place_order": "cannot be undone",
        "send_message": "cannot be undone",
        "open_address": "cannot be undone",
        "change_standing_text": "never"}

@dataclass
class Held:
    action: str               # place_order
    about: str                # the product
    args: dict                # how many
    why: str                  # shown to the owner
    until: int                # the entry counts until this hour
    state: str = "waiting"    # or done, rejected, expired

def on_list(action, about, held, now):
    return any((h.action, h.about) == (action, about)
               and h.state != "expired" and now <= h.until
               for h in held)

def answer(h, yes, now, reason_holds, carry_out):
    if h.state != "waiting":
        return h.state       # a second tap does nothing
    if now > h.until or not reason_holds(h):
        h.state = "expired"
    elif not yes:
        h.state, h.until = "rejected", now + 24
    else:                    # first the note, then the deed
        h.state, h.until = "done", now + 48
        if carry_out(h) == "button not pressed":
            h.state = "expired"
    return h.state

def owner_orders(action, about, args, held, now, carry_out):
    # the owner said yes in a run of their own: what
    # still waits for the same product is void
    for h in held:
        if (h.action, h.about, h.state) == (action, about,
                                            "waiting"):
            h.state = "expired"
    new = Held(action, about, args, "by the owner", now)
    held.append(new)
    return answer(new, True, now, lambda h: True, carry_out)
