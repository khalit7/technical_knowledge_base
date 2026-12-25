"""Opening hours, written as 'Mon-Fri 08:00-18:00; Sat 09:00-13:00'."""
from datetime import datetime, time, timedelta

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def parse_hours(text):
    """{day number: [(opens, closes), ...]}, Monday is 0. 'Fri-Mon' wraps around."""
    hours = {}
    for part in text.split(";"):
        days, _, span = part.strip().partition(" ")
        first, _, last = days.partition("-")
        start, end = DAYS.index(first), DAYS.index(last or first)
        opens, closes = (time.fromisoformat(t) for t in span.strip().split("-"))
        for i in range((end - start) % 7 + 1):
            hours.setdefault((start + i) % 7, []).append((opens, closes))
    for spans in hours.values():
        spans.sort()
    return hours


def is_open(hours, when):
    """Open from the first minute, closed at the closing minute."""
    return any(opens <= when.time() < closes for opens, closes in hours.get(when.weekday(), []))


def next_opening(hours, when):
    """The next moment the shop opens after `when`, or None if it never does."""
    for ahead in range(8):
        day = when.date() + timedelta(days=ahead)
        for opens, _ in hours.get(day.weekday(), []):
            moment = datetime.combine(day, opens)
            if moment > when:
                return moment
    return None
