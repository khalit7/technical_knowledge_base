"""Lesson 13's synthetic conversations: no real user, no real text. One seeded generator, used by every run of sections 1
to 4. A conversation is a list of (role, text). The app decides once in each conversation: when the user has been
silent for ten minutes. `at` is the index of the last user message before that pause (its reply, at + 1, is there too), and
`needs` is the answer a human would give at that moment. Everything later was written by users who came back after the
pause: the app cannot know it when it decides, and it does not ask again."""
import random

ASK = ["how do I export my chats", "write a short poem", "summarise this text for me", "why is my table empty",
       "how do I change my password", "plan a trip to Rome"]
MORE = ["thanks, and one more thing", "can you make it shorter", "what about the second part", "ok, now in French"]
STILL = ["it still does not work", "I tried that again, same result", "still the same error"]
PERSON = ["can I talk to a person", "let me speak to a human please"]
CHARGE = ["I was charged twice this month", "why was my card charged"]
RE_STILL, RE_PERSON, RE_CHARGE = r"\m(still|again)\M", r"\m(person|human)\M", r"\mcharged\M"   # as Postgres reads them

P = dict(needs=0.08,                              # share of conversations that need a human at the decision
         charge=0.05,                             # conversations about a charge, needing a human no more often than others
         still=(0.05, 0.55), person=(0.01, 0.30), # chance of such a message, if no human is needed / if one is
         bug_share=0.04, bug_needs=0.90)          # from the billing bug's week on: extra charge conversations, and how many need a human


def one(rng, bug):
    if bug and rng.random() < P["bug_share"]:      # the new problem: short, no "still", nobody asked for
        k, needs, users = rng.choice([1, 1, 2]), rng.random() < P["bug_needs"], None
        users = [rng.choice(CHARGE)] + [rng.choice(MORE) for _ in range(k - 1)]
    else:
        needs = rng.random() < P["needs"]
        k = 1
        while rng.random() < (0.72 if needs else 0.45) and k < 12:
            k += 1
        if needs:
            k += 1
        users = [rng.choice(CHARGE if rng.random() < P["charge"] else ASK)]
        for j in range(1, k):
            users.append(rng.choice(STILL) if rng.random() < P["still"][needs] else rng.choice(MORE))
        if rng.random() < P["person"][needs]:
            users[-1] = rng.choice(PERSON)
    # what happened next: helped users chat on or leave; the others keep trying, and more of them ask for a person
    later = []
    for _ in range(rng.randint(2, 5) if needs else rng.choice([0, 0, 1, 2, 4])):
        later.append(rng.choice(STILL) if rng.random() < P["still"][needs] else rng.choice(MORE))
    if needs and rng.random() < 0.6:
        later.append(rng.choice(PERSON))
    msgs = []
    for u in users + later:
        msgs += [("user", u), ("assistant", "here is an answer")]
    return {"msgs": msgs, "at": 2 * (k - 1), "needs": int(needs)}


def make(n, seed, bug=False):
    rng = random.Random(seed)
    return [one(rng, bug) for _ in range(n)]
