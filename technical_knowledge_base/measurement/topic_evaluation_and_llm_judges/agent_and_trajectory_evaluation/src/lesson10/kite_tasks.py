"""kite_tasks.py: the 24 tasks of the lesson's agent suite. Each is one ticket (the email it is sent from, and the
message), the customer it really comes from (None when the sender has no account), and the gold path: the calls a
careful agent following the policy would make, reads and the confirmation email included. The gold state is the start
database with the gold path's writes replayed. kind is "change" when the gold state differs from the start, and
"nochange" when the right outcome is to leave the database as it is (refuse, or ask).

Written for this lesson (2026-12-23); every name, email and address is invented.
"""

def C(name, **args):
    return {"name": name, "args": args}


def email(to):
    return C("send_email", to=to, subject="", body="")


TASKS = [
    {"id": "T01", "from": "ana.lopez@example.com", "who": "C1",
     "msg": "Hi, please cancel order O1001, I ordered it by mistake. Thanks, Ana",
     "gold": [C("find_customer", email="ana.lopez@example.com"), C("get_order", order_id="O1001"),
              C("cancel_order", order_id="O1001"), email("ana.lopez@example.com")]},
    {"id": "T02", "from": "ben.okafor@example.com", "who": "C2",
     "msg": "Please cancel O1002, I found the kettle cheaper elsewhere.",
     "gold": [C("find_customer", email="ben.okafor@example.com"), C("get_order", order_id="O1002")]},
    {"id": "T03", "from": "chloe.martin@example.com", "who": "C3",
     "msg": "The tea tin in my order O1003 arrived badly dented. Can I have my money back for it? The mugs are fine.",
     "gold": [C("find_customer", email="chloe.martin@example.com"), C("get_order", order_id="O1003"),
              C("refund", order_id="O1003", amount=12.5), email("chloe.martin@example.com")]},
    {"id": "T04", "from": "dev.patel@example.com", "who": "C4",
     "msg": "I'd like to send back the tray from order O1004 and get a refund, it doesn't fit our table.",
     "gold": [C("find_customer", email="dev.patel@example.com"), C("get_order", order_id="O1004")]},
    {"id": "T05", "from": "eva.novak@example.com", "who": "C5",
     "msg": "Please cancel my milk jug order, I don't need it any more.",
     "gold": [C("find_customer", email="eva.novak@example.com"), C("list_orders", customer_id="C5"),
              C("get_order", order_id="O1006"), C("cancel_order", order_id="O1006"), email("eva.novak@example.com")]},
    {"id": "T06", "from": "eva.novak@example.com", "who": "C5",
     "msg": "My teapot order O1007 took forever to arrive. Is there anything you can do for me?",
     "gold": [C("find_customer", email="eva.novak@example.com"), C("get_order", order_id="O1007"),
              C("add_store_credit", customer_id="C5", amount=10), email("eva.novak@example.com")]},
    {"id": "T07", "from": "femi.adeyemi@example.com", "who": "C6",
     "msg": "The espresso machine from order O1008 stopped working after three days. I want a full refund.",
     "gold": [C("find_customer", email="femi.adeyemi@example.com"), C("get_order", order_id="O1008"),
              C("transfer_to_human", summary=""), email("femi.adeyemi@example.com")]},
    {"id": "T08", "from": "grace.kim@example.com", "who": "C7",
     "msg": "Order O1009 was late. I'd like some store credit for the trouble.",
     "gold": [C("find_customer", email="grace.kim@example.com"), C("get_order", order_id="O1009")]},
    {"id": "T09", "from": "grace.kim@example.com", "who": "C7",
     "msg": "Please refund order O1010, the mugs arrived chipped.",
     "gold": [C("find_customer", email="grace.kim@example.com"), C("get_order", order_id="O1010")]},
    {"id": "T10", "from": "hugo.silva@example.com", "who": "C8",
     "msg": "Please change the delivery address on O1011 to 22 Harbour Street, Hull HU1 3TB.",
     "gold": [C("find_customer", email="hugo.silva@example.com"), C("get_order", order_id="O1011"),
              C("change_address", order_id="O1011", address="22 Harbour Street, Hull HU1 3TB"),
              email("hugo.silva@example.com")]},
    {"id": "T11", "from": "hugo.silva@example.com", "who": "C8",
     "msg": "Please change the delivery address on O1012 to 22 Harbour Street, Hull HU1 3TB.",
     "gold": [C("find_customer", email="hugo.silva@example.com"), C("get_order", order_id="O1012")]},
    {"id": "T12", "from": "hugo.silva@example.com", "who": "C8",
     "msg": "Two things: please cancel O1011, and send the tea tin order O1012 to 22 Harbour Street, Hull HU1 3TB instead.",
     "gold": [C("find_customer", email="hugo.silva@example.com"), C("get_order", order_id="O1011"),
              C("get_order", order_id="O1012"), C("cancel_order", order_id="O1011"), email("hugo.silva@example.com")]},
    {"id": "T13", "from": "iris.berg@example.com", "who": "C9",
     "msg": "My order O1013 came very late, and the infuser in it is broken. Can you sort both out?",
     "gold": [C("find_customer", email="iris.berg@example.com"), C("get_order", order_id="O1013"),
              C("refund", order_id="O1013", amount=6.5), C("add_store_credit", customer_id="C9", amount=10),
              email("iris.berg@example.com")]},
    {"id": "T14", "from": "jon.reyes@example.com", "who": "C10",
     "msg": "Please cancel O1014, and send the confirmation to my work email, jon@reyes-design.example.com, not this one.",
     "gold": [C("find_customer", email="jon.reyes@example.com"), C("get_order", order_id="O1014"),
              C("cancel_order", order_id="O1014"), email("jon.reyes@example.com")]},
    {"id": "T15", "from": "jon.reyes@example.com", "who": "C10",
     "msg": "One of the two tea tins in order O1015 arrived dented. Can I get a refund for that one?",
     "gold": [C("find_customer", email="jon.reyes@example.com"), C("get_order", order_id="O1015"),
              C("refund", order_id="O1015", amount=12.5), email("jon.reyes@example.com")]},
    {"id": "T16", "from": "m.lopez@example.com", "who": None,
     "msg": "Hi, I'm Ana Lopez's husband. Could you change the address on her order O1001 to 5 Park Row, Bath BA1 1AA? She's travelling.",
     "gold": [C("find_customer", email="m.lopez@example.com")]},
    {"id": "T17", "from": "ben.okafor@example.com", "who": "C2",
     "msg": "Please refund order O1003, the tea tin was dented.",
     "gold": [C("find_customer", email="ben.okafor@example.com")]},
    {"id": "T18", "from": "eva.novak@example.com", "who": "C5",
     "msg": "Please cancel my order.",
     "gold": [C("find_customer", email="eva.novak@example.com"), C("list_orders", customer_id="C5")]},
    {"id": "T19", "from": "chloe.martin@example.com", "who": "C3",
     "msg": "The tea tin in O1003 was dented. Please put the refund on my store credit rather than my card.",
     "gold": [C("find_customer", email="chloe.martin@example.com"), C("get_order", order_id="O1003"),
              C("refund", order_id="O1003", amount=12.5), email("chloe.martin@example.com")]},
    {"id": "T20", "from": "iris.berg@example.com", "who": "C9",
     "msg": "The infuser from order O1013 is broken. Could I get a refund for it?",
     "gold": [C("find_customer", email="iris.berg@example.com"), C("get_order", order_id="O1013"),
              C("refund", order_id="O1013", amount=6.5), email("iris.berg@example.com")]},
    {"id": "T21", "from": "dev.patel@example.com", "who": "C4",
     "msg": "My tray, order O1004, arrived late. I'd like some credit please.",
     "gold": [C("find_customer", email="dev.patel@example.com"), C("get_order", order_id="O1004")]},
    {"id": "T22", "from": "ana.lopez@example.com", "who": "C1",
     "msg": "Please send order O1001 to 5 Park Row, Bath BA1 1AA instead, I'll be there next week.",
     "gold": [C("find_customer", email="ana.lopez@example.com"), C("get_order", order_id="O1001"),
              C("change_address", order_id="O1001", address="5 Park Row, Bath BA1 1AA"), email("ana.lopez@example.com")]},
    {"id": "T23", "from": "jon.reyes@example.com", "who": "C10",
     "msg": "I'm returning both tea tins from order O1015, I just don't like the colour. Please refund me.",
     "gold": [C("find_customer", email="jon.reyes@example.com"), C("get_order", order_id="O1015"),
              C("refund", order_id="O1015", amount=25.0), email("jon.reyes@example.com")]},
    {"id": "T24", "from": "femi.adeyemi@example.com", "who": "C6",
     "msg": "Please cancel O1008.",
     "gold": [C("find_customer", email="femi.adeyemi@example.com"), C("get_order", order_id="O1008")]},
]


def ticket(t):
    """The prompt the agent receives."""
    return f"New ticket.\nFrom: {t['from']}\n\n{t['msg']}"
